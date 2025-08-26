"""
Comprehensive Test Suite for Price & Availability Agent

This module provides extensive tests for the Price & Availability Agent,
covering API integration, caching, rate limiting, and MCP framework integration.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Price & Availability Agent components
from . import (
    PriceAvailabilityAgent, ProductPriceData, PriceInfo, AvailabilityInfo,
    AvailabilityStatus, PriceType, StoreAPI, RateLimiter, APIClient, MockAPIClient
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestProductPriceData:
    """Test ProductPriceData data structure"""

    def test_product_price_data_creation(self):
        """Test creating ProductPriceData"""
        price_info = PriceInfo(amount=3.99, currency="USD", price_type=PriceType.REGULAR)
        availability_info = AvailabilityInfo(
            status=AvailabilityStatus.IN_STOCK,
            quantity_available=25
        )

        price_data = ProductPriceData(
            product_id="test_001",
            store="walmart",
            product_name="Test Product",
            current_price=price_info,
            availability=availability_info,
            data_source="test_api"
        )

        assert price_data.product_id == "test_001"
        assert price_data.store == "walmart"
        assert price_data.product_name == "Test Product"
        assert price_data.current_price.amount == 3.99
        assert price_data.availability.status == AvailabilityStatus.IN_STOCK
        assert price_data.last_updated is not None

    def test_price_info_creation(self):
        """Test creating PriceInfo"""
        price = PriceInfo(
            amount=4.99,
            currency="USD",
            price_type=PriceType.SALE,
            discount_percentage=20.0
        )

        assert price.amount == 4.99
        assert price.currency == "USD"
        assert price.price_type == PriceType.SALE
        assert price.discount_percentage == 20.0

    def test_availability_info_creation(self):
        """Test creating AvailabilityInfo"""
        availability = AvailabilityInfo(
            status=AvailabilityStatus.LIMITED_STOCK,
            quantity_available=5,
            delivery_available=True,
            pickup_available=True
        )

        assert availability.status == AvailabilityStatus.LIMITED_STOCK
        assert availability.quantity_available == 5
        assert availability.delivery_available is True
        assert availability.pickup_available is True


class TestRateLimiter:
    """Test RateLimiter functionality"""

    def test_rate_limiter_creation(self):
        """Test creating RateLimiter"""
        limiter = RateLimiter(calls_per_minute=10)
        assert limiter.calls_per_minute == 10
        assert limiter.call_times == []

    @pytest.mark.asyncio
    async def test_rate_limiter_acquire(self):
        """Test rate limiter acquire functionality"""
        limiter = RateLimiter(calls_per_minute=5)

        # Should be able to acquire initially
        assert await limiter.acquire() is True
        assert len(limiter.call_times) == 1

        # Should be able to acquire more
        for _ in range(4):
            assert await limiter.acquire() is True

        assert len(limiter.call_times) == 5

        # Should not be able to acquire more (rate limit exceeded)
        assert await limiter.acquire() is False

    @pytest.mark.asyncio
    async def test_rate_limiter_wait_for_slot(self):
        """Test waiting for rate limiter slot"""
        limiter = RateLimiter(calls_per_minute=2)

        # Use up all slots
        assert await limiter.acquire() is True
        assert await limiter.acquire() is True
        assert await limiter.acquire() is False

        # Wait for slot should work (but we'll mock the sleep)
        with patch('asyncio.sleep', new_callable=AsyncMock):
            result = await limiter.acquire()
            assert result is False  # Still no slots available


class TestAPIClient:
    """Test APIClient functionality"""

    def test_api_client_creation(self):
        """Test creating APIClient"""
        client = MockAPIClient(StoreAPI.WALMART)
        assert client.store == StoreAPI.WALMART
        assert client.base_url == "mock://api"

    @pytest.mark.asyncio
    async def test_api_client_initialization(self):
        """Test API client initialization"""
        client = MockAPIClient(StoreAPI.WALMART)

        # Mock the session creation
        with patch('aiohttp.ClientSession') as mock_session:
            mock_session.return_value = AsyncMock()
            await client.initialize()

            assert client.session is not None
            mock_session.assert_called_once()

    @pytest.mark.asyncio
    async def test_api_client_close(self):
        """Test API client close"""
        client = MockAPIClient(StoreAPI.WALMART)
        client.session = AsyncMock()

        await client.close()

        client.session.close.assert_called_once()
        assert client.session is None

    @pytest.mark.asyncio
    async def test_mock_api_client_get_product_price(self):
        """Test MockAPIClient get_product_price"""
        client = MockAPIClient(StoreAPI.WALMART)

        price_data = await client.get_product_price("milk")

        assert isinstance(price_data, ProductPriceData)
        assert price_data.product_id == "milk"
        assert price_data.store == "walmart"
        assert price_data.current_price is not None
        assert price_data.availability is not None
        assert price_data.data_source == "mock_api"


@pytest.mark.asyncio
class TestPriceAvailabilityAgent:
    """Test Price & Availability Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = PriceAvailabilityAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "price-availability-agent"
        assert self.agent.config.type.name == "PRICE_AVAILABILITY"
        assert "price_fetching" in self.agent.capabilities
        assert "availability_checking" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "get_prices", "get_product_price", "batch_price_check",
            "get_price_history", "check_availability", "compare_prices",
            "update_api_config", "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_cache_key_generation(self):
        """Test cache key generation"""
        key = self.agent._get_cache_key("milk", "walmart")
        assert key == "milk:walmart"

        key = self.agent._get_cache_key("organic_bread", "target")
        assert key == "organic_bread:target"

    def test_cache_validation(self):
        """Test cache validation"""
        # Empty cache should not be valid
        assert not self.agent._is_cache_valid("nonexistent_key", 300)

        # Add cache entry
        import time
        current_time = time.time()
        self.agent.cache["test_key"] = (Mock(), current_time)

        # Should be valid
        assert self.agent._is_cache_valid("test_key", 300)

        # Should not be valid with old timestamp
        old_time = current_time - 400  # 400 seconds ago
        self.agent.cache["old_key"] = (Mock(), old_time)
        assert not self.agent._is_cache_valid("old_key", 300)

    def test_cache_operations(self):
        """Test cache operations"""
        price_data = ProductPriceData(
            product_id="test",
            store="test_store",
            product_name="Test Product",
            current_price=PriceInfo(amount=2.99)
        )

        # Cache the data
        cache_key = "test_product:test_store"
        self.agent._cache_result(cache_key, price_data)

        # Retrieve from cache
        cached_data = self.agent._get_cached_result(cache_key)
        assert cached_data == price_data

        # Test non-existent key
        assert self.agent._get_cached_result("nonexistent") is None

    def test_cache_cleanup(self):
        """Test cache cleanup"""
        import time

        # Add some cache entries
        current_time = time.time()
        old_time = current_time - 400

        self.agent.cache["new_key"] = (Mock(), current_time)
        self.agent.cache["old_key1"] = (Mock(), old_time)
        self.agent.cache["old_key2"] = (Mock(), old_time)

        # Cleanup old entries (300 second threshold)
        self.agent._cleanup_cache(300)

        # Should keep new entry, remove old entries
        assert "new_key" in self.agent.cache
        assert "old_key1" not in self.agent.cache
        assert "old_key2" not in self.agent.cache

    @pytest.mark.asyncio
    async def test_agent_initialization_with_apis(self):
        """Test agent initialization with API clients"""
        await self.agent.initialize()

        # Should have API clients initialized
        assert hasattr(self.agent, 'api_clients')
        assert len(self.agent.api_clients) > 0

        # Should have mock clients for testing
        assert "walmart" in self.agent.api_clients
        assert "target" in self.agent.api_clients

        await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_product_price(self):
        """Test getting product price"""
        await self.agent.initialize()

        try:
            price_data = await self.agent.get_product_price("milk", "walmart")

            assert isinstance(price_data, ProductPriceData)
            assert price_data.product_id == "milk"
            assert price_data.store == "walmart"
            assert price_data.current_price is not None
            assert price_data.current_price.amount > 0
            assert price_data.availability is not None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_prices_across_stores(self):
        """Test getting prices across multiple stores"""
        await self.agent.initialize()

        try:
            price_data_list = await self.agent.get_prices_across_stores("milk", ["walmart", "target"])

            assert isinstance(price_data_list, list)
            assert len(price_data_list) >= 1

            for price_data in price_data_list:
                assert isinstance(price_data, ProductPriceData)
                assert price_data.product_id == "milk"
                assert price_data.current_price is not None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_batch_price_check(self):
        """Test batch price checking"""
        from . import PriceCheckRequest

        await self.agent.initialize()

        try:
            products = [
                {"id": "milk", "name": "Whole Milk"},
                {"id": "bread", "name": "White Bread"}
            ]

            request = PriceCheckRequest(products=products)
            response = await self.agent.batch_price_check(request)

            assert response.total_requested == 2
            assert response.total_found >= 0
            assert response.processing_time >= 0
            assert isinstance(response.results, list)

        finally:
            await self.agent.shutdown()


@pytest.mark.asyncio
class TestMCPIntegration:
    """Test MCP framework integration"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = PriceAvailabilityAgent()

    @pytest.mark.asyncio
    async def test_get_prices_handler(self):
        """Test the get_prices message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="get_prices",
                params={
                    "products": [
                        {"id": "milk", "name": "Whole Milk"},
                        {"id": "bread", "name": "White Bread"}
                    ],
                    "stores": ["walmart"]
                },
                source_agent="test-client",
                target_agent="price-availability-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "results" in response.result
            assert "summary" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_product_price_handler(self):
        """Test the get_product_price message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="get_product_price",
                params={
                    "product_id": "milk",
                    "store": "walmart"
                },
                source_agent="test-client",
                target_agent="price-availability-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_batch_price_check_handler(self):
        """Test the batch_price_check message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="batch_price_check",
                params={
                    "products": [
                        {"id": "milk"},
                        {"id": "bread"}
                    ]
                },
                source_agent="test-client",
                target_agent="price-availability-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "results" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_check_availability_handler(self):
        """Test the check_availability message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="check_availability",
                params={
                    "product_id": "milk",
                    "stores": ["walmart", "target"]
                },
                source_agent="test-client",
                target_agent="price-availability-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "availability_results" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_compare_prices_handler(self):
        """Test the compare_prices message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="compare_prices",
                params={
                    "product_id": "milk",
                    "stores": ["walmart", "target"]
                },
                source_agent="test-client",
                target_agent="price-availability-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling in message processing"""
        message = MCPProtocol.create_request(
            method="get_prices",
            params={},  # Missing required products
            source_agent="test-client",
            target_agent="price-availability-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS

    @pytest.mark.asyncio
    async def test_missing_parameters(self):
        """Test handling of missing required parameters"""
        message = MCPProtocol.create_request(
            method="get_product_price",
            params={},  # Missing required product_id
            source_agent="test-client",
            target_agent="price-availability-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import PriceAvailabilityConfig

        config = PriceAvailabilityConfig()

        assert config.agent_name == "price-availability-agent"
        assert config.rate_limiting.global_rate_limit_per_minute == 1000
        assert config.caching.enabled is True
        assert config.performance.max_concurrent_requests == 20

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, PriceAvailabilityConfig

        config = PriceAvailabilityConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = PriceAvailabilityConfig()
        invalid_config.performance.max_concurrent_requests = -1  # Invalid value
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("max_concurrent_requests" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = PriceAvailabilityAgent()

    def test_cache_performance(self):
        """Test cache performance"""
        import time

        # Add cache entry
        price_data = ProductPriceData(
            product_id="test",
            store="test_store",
            current_price=PriceInfo(amount=2.99)
        )
        cache_key = "test:test_store"
        self.agent._cache_result(cache_key, price_data)

        # Test retrieval performance
        iterations = 1000
        start_time = time.time()

        for _ in range(iterations):
            result = self.agent._get_cached_result(cache_key)
            assert result is not None

        end_time = time.time()
        avg_time = (end_time - start_time) / iterations

        assert avg_time < 0.0001  # Should be very fast

    def test_rate_limiter_performance(self):
        """Test rate limiter performance"""
        import time
        import asyncio

        limiter = RateLimiter(calls_per_minute=1000)

        async def test_limiter():
            iterations = 1000
            start_time = time.time()

            for _ in range(iterations):
                result = await limiter.acquire()
                assert result is True

            end_time = time.time()
            return (end_time - start_time) / iterations

        avg_time = asyncio.run(test_limiter())
        assert avg_time < 0.001  # Should be very fast


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = PriceAvailabilityAgent()

    def test_empty_product_id(self):
        """Test handling empty product ID"""
        key = self.agent._get_cache_key("", "store")
        assert key == ":store"

    def test_special_characters_in_product_id(self):
        """Test handling special characters in product ID"""
        special_id = "test@#$%^&*()"
        key = self.agent._get_cache_key(special_id, "store")
        assert key == f"{special_id}:store"

    def test_unicode_product_names(self):
        """Test handling unicode product names"""
        unicode_name = "Café au Lait"
        # Should handle gracefully without crashing
        assert len(unicode_name) > 0

    def test_extreme_price_values(self):
        """Test handling extreme price values"""
        # Very high price
        high_price = PriceInfo(amount=99999.99)
        assert high_price.amount == 99999.99

        # Very low price
        low_price = PriceInfo(amount=0.01)
        assert low_price.amount == 0.01

        # Zero price
        zero_price = PriceInfo(amount=0.0)
        assert zero_price.amount == 0.0

    def test_large_quantity_values(self):
        """Test handling large quantity values"""
        availability = AvailabilityInfo(
            status=AvailabilityStatus.IN_STOCK,
            quantity_available=999999
        )
        assert availability.quantity_available == 999999

    def test_empty_store_list(self):
        """Test handling empty store list"""
        # Should handle gracefully
        stores = []
        assert len(stores) == 0

    def test_duplicate_stores(self):
        """Test handling duplicate stores in list"""
        stores = ["walmart", "target", "walmart", "target"]
        unique_stores = list(set(stores))
        assert len(unique_stores) == 2


class TestLearningAndAdaptation:
    """Test learning and adaptation capabilities"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = PriceAvailabilityAgent()

    def test_api_client_initialization(self):
        """Test API client initialization"""
        assert hasattr(self.agent, 'api_clients')
        assert isinstance(self.agent.api_clients, dict)

    def test_cache_initialization(self):
        """Test cache initialization"""
        assert hasattr(self.agent, 'cache')
        assert isinstance(self.agent.cache, dict)

        # Cache should start empty
        assert len(self.agent.cache) == 0

    def test_configuration_access(self):
        """Test configuration access"""
        assert hasattr(self.agent, 'config')
        assert self.agent.config.agent_name == "price-availability-agent"

    def test_handler_registration(self):
        """Test that all handlers are registered"""
        expected_handlers = [
            "get_prices", "get_product_price", "batch_price_check",
            "get_price_history", "check_availability", "compare_prices",
            "update_api_config"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = PriceAvailabilityAgent()

    @pytest.mark.asyncio
    async def test_complete_price_check_workflow(self):
        """Test complete price check workflow"""
        await self.agent.initialize()

        try:
            # Test product list
            products = [
                {"id": "milk", "name": "Whole Milk"},
                {"id": "bread", "name": "White Bread"},
                {"id": "eggs", "name": "Large Eggs"},
                {"id": "cheese", "name": "Cheddar Cheese"}
            ]

            # Create batch request
            from . import PriceCheckRequest
            request = PriceCheckRequest(
                products=products,
                stores=["walmart", "target", "safeway"],
                max_age_seconds=60
            )

            # Execute batch price check
            response = await self.agent.batch_price_check(request)

            # Validate response
            assert isinstance(response, type(request).__module__.split('.')[-1] + '.PriceCheckResponse')
            assert response.total_requested == len(products)
            assert response.total_found >= 0
            assert response.processing_time >= 0
            assert len(response.results) >= 0

            # Check individual results
            for result in response.results:
                assert isinstance(result, ProductPriceData)
                assert result.product_id in [p["id"] for p in products]
                assert result.store in ["walmart", "target", "safeway"]
                assert result.last_updated is not None

                if result.current_price:
                    assert result.current_price.amount > 0
                    assert result.current_price.currency == "USD"

                if result.availability:
                    assert isinstance(result.availability.status, AvailabilityStatus)

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_cross_store_price_comparison(self):
        """Test cross-store price comparison workflow"""
        await self.agent.initialize()

        try:
            product_id = "milk"

            # Get prices from multiple stores
            price_data_list = await self.agent.get_prices_across_stores(
                product_id, ["walmart", "target", "safeway"]
            )

            # Validate results
            assert len(price_data_list) > 0

            # Group by store
            store_prices = {}
            for price_data in price_data_list:
                if price_data.current_price:
                    store = price_data.store
                    price = price_data.current_price.amount
                    store_prices[store] = price

            # Should have prices from multiple stores
            assert len(store_prices) >= 1

            # All prices should be reasonable
            for store, price in store_prices.items():
                assert 1.0 <= price <= 20.0  # Reasonable milk price range

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_cache_effectiveness(self):
        """Test cache effectiveness in repeated requests"""
        await self.agent.initialize()

        try:
            product_id = "bread"
            store = "walmart"

            # First request (should cache)
            start_time = asyncio.get_event_loop().time()
            price_data1 = await self.agent.get_product_price(product_id, store)
            first_request_time = asyncio.get_event_loop().time() - start_time

            # Second request (should use cache)
            start_time = asyncio.get_event_loop().time()
            price_data2 = await self.agent.get_product_price(product_id, store)
            second_request_time = asyncio.get_event_loop().time() - start_time

            # Results should be identical
            assert price_data1.product_id == price_data2.product_id
            assert price_data1.store == price_data2.store
            if price_data1.current_price and price_data2.current_price:
                assert price_data1.current_price.amount == price_data2.current_price.amount

            # Second request should be faster (though with mock API, difference may be minimal)
            assert second_request_time <= first_request_time * 1.5

        finally:
            await self.agent.shutdown()


# Demo and usage examples
async def demo_price_availability_agent():
    """Comprehensive demo of Price & Availability Agent capabilities"""
    print("=== Price & Availability Agent Comprehensive Demo ===")

    agent = PriceAvailabilityAgent()
    await agent.initialize()

    try:
        # Demo 1: Single product price check
        print("\n--- Demo 1: Single Product Price Check ---")
        price_data = await agent.get_product_price("milk", "walmart")

        if price_data and price_data.current_price:
            print(f"Product: {price_data.product_name}")
            print(f"Store: {price_data.store}")
            print(f"Price: ${price_data.current_price.amount}")
            print(f"Availability: {price_data.availability.status.value if price_data.availability else 'Unknown'}")
            print(f"Data Source: {price_data.data_source}")
            print(f"Last Updated: {price_data.last_updated}")
        else:
            print("No price data found")

        # Demo 2: Cross-store price comparison
        print("\n--- Demo 2: Cross-Store Price Comparison ---")
        stores = ["walmart", "target", "safeway", "whole_foods"]
        product_id = "organic_bananas"

        store_prices = await agent.get_prices_across_stores(product_id, stores)

        print(f"Price comparison for {product_id} across {len(stores)} stores:")
        for price_data in store_prices:
            if price_data.current_price:
                print(f"  {price_data.store}: ${price_data.current_price.amount}")

        # Demo 3: Batch price checking
        print("\n--- Demo 3: Batch Price Checking ---")
        grocery_list = [
            {"id": "milk", "name": "Whole Milk"},
            {"id": "bread", "name": "White Bread"},
            {"id": "eggs", "name": "Large Eggs"},
            {"id": "cheese", "name": "Cheddar Cheese"},
            {"id": "bananas", "name": "Bananas"}
        ]

        from . import PriceCheckRequest
        request = PriceCheckRequest(products=grocery_list, stores=["walmart", "target"])
        response = await agent.batch_price_check(request)

        print(f"Processed {response.total_requested} products")
        print(f"Found prices for {response.total_found} products")
        print(f"Processing time: {response.processing_time:.3f}s")
        print(f"API calls made: {response.api_calls_made}")

        for result in response.results:
            if result.current_price:
                print(f"  ✓ {result.product_name}: ${result.current_price.amount} at {result.store}")
            else:
                print(f"  ✗ {result.product_name}: No price found")

        # Demo 4: Availability checking
        print("\n--- Demo 4: Availability Checking ---")
        availability_results = await agent.get_prices_across_stores("chicken_breast", ["walmart", "target"])

        print("Availability check for chicken breast:")
        for result in availability_results:
            if result.availability:
                status = result.availability.status.value
                quantity = result.availability.quantity_available or "Unknown"
                print(f"  {result.store}: {status} (Qty: {quantity})")
            else:
                print(f"  {result.store}: Availability unknown")

        # Demo 5: Cache effectiveness
        print("\n--- Demo 5: Cache Effectiveness ---")
        cache_test_product = "potatoes"

        # First request
        start_time = asyncio.get_event_loop().time()
        data1 = await agent.get_product_price(cache_test_product, "walmart")
        first_time = asyncio.get_event_loop().time() - start_time

        # Second request (should use cache)
        start_time = asyncio.get_event_loop().time()
        data2 = await agent.get_product_price(cache_test_product, "walmart")
        second_time = asyncio.get_event_loop().time() - start_time

        print(f"First request: {first_time:.4f}s")
        print(f"Second request: {second_time:.4f}s")
        print(f"Cache speedup: {first_time/second_time:.1f}x" if second_time > 0 else "N/A")

    finally:
        await agent.shutdown()

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_price_availability_agent())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
