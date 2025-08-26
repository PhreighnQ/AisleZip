"""
Comprehensive Test Suite for Store Integration Agent

This module provides extensive tests for the Store Integration Agent,
covering authentication, cart management, order processing, payment handling,
and MCP framework integration.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Store Integration Agent components
from . import (
    StoreIntegrationAgent, ShoppingCart, CartItem, UserSession,
    PaymentInfo, DeliveryInfo, Order, OrderStatus, PaymentMethod,
    DeliveryMethod, MockStoreAPIClient, WalmartAPIClient
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestDataStructures:
    """Test core data structures"""

    def test_cart_item_creation(self):
        """Test creating CartItem"""
        item = CartItem(
            product_id="milk_001",
            product_name="Whole Milk",
            quantity=2.0,
            unit_price=3.99,
            store_id="walmart"
        )

        assert item.product_id == "milk_001"
        assert item.product_name == "Whole Milk"
        assert item.quantity == 2.0
        assert item.unit_price == 3.99
        assert item.store_id == "walmart"
        assert item.get_subtotal() == 7.98
        assert item.added_at is not None

    def test_shopping_cart_creation(self):
        """Test creating ShoppingCart"""
        cart = ShoppingCart("walmart", "user123")

        assert cart.cart_id is not None
        assert cart.store_id == "walmart"
        assert cart.user_id == "user123"
        assert len(cart.items) == 0
        assert cart.get_subtotal() == 0.0
        assert cart.get_total() == 0.0

    def test_shopping_cart_operations(self):
        """Test ShoppingCart operations"""
        cart = ShoppingCart("walmart", "user123")

        # Add item
        item = cart.add_item("milk", "Whole Milk", 1, 3.99)
        assert len(cart.items) == 1
        assert cart.get_subtotal() == 3.99

        # Add same item again (should increase quantity)
        cart.add_item("milk", "Whole Milk", 1, 3.99)
        assert len(cart.items) == 1
        assert cart.items[0].quantity == 2
        assert cart.get_subtotal() == 7.98

        # Update quantity
        success = cart.update_quantity(item.cart_item_id, 3)
        assert success is True
        assert cart.items[0].quantity == 3
        assert cart.get_subtotal() == 11.97

        # Remove item
        success = cart.remove_item(item.cart_item_id)
        assert success is True
        assert len(cart.items) == 0
        assert cart.get_subtotal() == 0.0

    def test_user_session_creation(self):
        """Test creating UserSession"""
        session = UserSession(
            session_id="session_123",
            user_id="user123",
            store_id="walmart",
            access_token="token_abc",
            expires_at=datetime.utcnow() + timedelta(hours=1)
        )

        assert session.session_id == "session_123"
        assert session.user_id == "user123"
        assert session.store_id == "walmart"
        assert session.access_token == "token_abc"
        assert not session.is_expired()

        # Test expired session
        expired_session = UserSession(
            session_id="session_exp",
            user_id="user123",
            store_id="walmart",
            expires_at=datetime.utcnow() - timedelta(hours=1)
        )
        assert expired_session.is_expired()

    def test_payment_info_creation(self):
        """Test creating PaymentInfo"""
        payment = PaymentInfo(
            payment_method=PaymentMethod.CREDIT_CARD,
            card_last_four="1234",
            card_brand="Visa",
            billing_address={"street": "123 Main St", "city": "Anytown", "zip": "12345"}
        )

        assert payment.payment_method == PaymentMethod.CREDIT_CARD
        assert payment.card_last_four == "1234"
        assert payment.card_brand == "Visa"
        assert payment.billing_address["city"] == "Anytown"

    def test_delivery_info_creation(self):
        """Test creating DeliveryInfo"""
        delivery = DeliveryInfo(
            delivery_method=DeliveryMethod.DELIVERY,
            delivery_address={"street": "123 Main St", "city": "Anytown", "zip": "12345"},
            scheduled_time="2024-01-15T14:00:00Z",
            contact_name="John Doe",
            contact_phone="555-0123",
            special_instructions="Ring doorbell twice"
        )

        assert delivery.delivery_method == DeliveryMethod.DELIVERY
        assert delivery.delivery_address["street"] == "123 Main St"
        assert delivery.scheduled_time == "2024-01-15T14:00:00Z"
        assert delivery.contact_name == "John Doe"
        assert delivery.contact_phone == "555-0123"
        assert delivery.special_instructions == "Ring doorbell twice"

    def test_order_creation(self):
        """Test creating Order"""
        cart = ShoppingCart("walmart", "user123")
        payment = PaymentInfo(payment_method=PaymentMethod.CREDIT_CARD)
        delivery = DeliveryInfo(delivery_method=DeliveryMethod.DELIVERY)

        order = Order(
            order_id="order_123",
            user_id="user123",
            store_id="walmart",
            cart=cart,
            payment_info=payment,
            delivery_info=delivery,
            order_total=25.99
        )

        assert order.order_id == "order_123"
        assert order.user_id == "user123"
        assert order.store_id == "walmart"
        assert order.order_status == OrderStatus.PENDING
        assert order.order_total == 25.99
        assert order.created_at is not None


class TestStoreAPIClient:
    """Test Store API Client functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.mock_client = MockStoreAPIClient("test_store")

    @pytest.mark.asyncio
    async def test_mock_client_authenticate(self):
        """Test mock client authentication"""
        session = await self.mock_client.authenticate("user123", "password")

        assert session is not None
        assert session.user_id == "user123"
        assert session.store_id == "test_store"
        assert session.access_token is not None
        assert not session.is_expired()

    @pytest.mark.asyncio
    async def test_mock_client_cart_operations(self):
        """Test mock client cart operations"""
        # Authenticate first
        session = await self.mock_client.authenticate("user123", "password")
        assert session is not None

        # Get cart
        cart = await self.mock_client.get_cart(session)
        assert cart is not None
        assert cart.store_id == "test_store"
        assert cart.user_id == "user123"
        assert len(cart.items) == 0

        # Add to cart
        success = await self.mock_client.add_to_cart(session, "product_001", 2.0)
        assert success is True

        # Get cart again to verify item was added
        cart = await self.mock_client.get_cart(session)
        assert len(cart.items) == 1
        assert cart.items[0].product_id == "product_001"
        assert cart.items[0].quantity == 2.0

    @pytest.mark.asyncio
    async def test_mock_client_checkout(self):
        """Test mock client checkout"""
        # Authenticate
        session = await self.mock_client.authenticate("user123", "password")
        assert session is not None

        # Add item to cart
        await self.mock_client.add_to_cart(session, "product_001", 1.0)

        # Get cart
        cart = await self.mock_client.get_cart(session)
        assert len(cart.items) == 1

        # Create payment and delivery info
        payment = PaymentInfo(payment_method=PaymentMethod.CREDIT_CARD)
        delivery = DeliveryInfo(delivery_method=DeliveryMethod.DELIVERY)

        # Checkout
        order = await self.mock_client.checkout(session, cart, payment, delivery)

        assert order is not None
        assert order.user_id == "user123"
        assert order.store_id == "test_store"
        assert order.order_status == OrderStatus.PENDING
        assert order.order_total == cart.get_total()


@pytest.mark.asyncio
class TestStoreIntegrationAgent:
    """Test Store Integration Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = StoreIntegrationAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "store-integration-agent"
        assert self.agent.config.type.name == "STORE_INTEGRATION"
        assert "cart_management" in self.agent.capabilities
        assert "order_placement" in self.agent.capabilities
        assert "payment_processing" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "authenticate_user", "get_cart", "add_to_cart", "update_cart_item",
            "remove_from_cart", "clear_cart", "checkout", "get_order_status",
            "cancel_order", "get_order_history", "get_receipt", "modify_order",
            "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    @pytest.mark.asyncio
    async def test_agent_initialization_with_clients(self):
        """Test agent initialization with store clients"""
        await self.agent.initialize()

        try:
            # Should have store clients initialized
            assert hasattr(self.agent, 'store_clients')
            assert isinstance(self.agent.store_clients, dict)

            # Should have mock clients for testing
            expected_stores = ["walmart", "target", "safeway", "whole_foods", "costco"]
            for store_id in expected_stores:
                assert store_id in self.agent.store_clients
                assert isinstance(self.agent.store_clients[store_id], MockStoreAPIClient)

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_session_management(self):
        """Test session management"""
        await self.agent.initialize()

        try:
            user_id = "test_user"
            store_id = "walmart"

            # Test session creation and retrieval
            session = UserSession(
                session_id="test_session",
                user_id=user_id,
                store_id=store_id,
                access_token="test_token"
            )

            self.agent._set_user_session(user_id, store_id, session)

            # Retrieve session
            retrieved = self.agent._get_user_session(user_id, store_id)
            assert retrieved is not None
            assert retrieved.session_id == "test_session"
            assert retrieved.access_token == "test_token"

            # Test session validation
            valid_session = self.agent._validate_session(user_id, store_id)
            assert valid_session is not None

            # Test non-existent session
            invalid_session = self.agent._get_user_session("nonexistent", store_id)
            assert invalid_session is None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_cart_management(self):
        """Test cart management"""
        await self.agent.initialize()

        try:
            user_id = "test_user"
            store_id = "walmart"

            # Test cart creation and retrieval
            cart = self.agent._get_user_cart(user_id, store_id)
            assert cart is not None
            assert cart.store_id == store_id
            assert cart.user_id == user_id
            assert len(cart.items) == 0

            # Test cart operations
            cart.add_item("milk", "Whole Milk", 1, 3.99)
            assert len(cart.items) == 1
            assert cart.get_subtotal() == 3.99

            # Get cart again (should be same instance)
            same_cart = self.agent._get_user_cart(user_id, store_id)
            assert same_cart is cart
            assert len(same_cart.items) == 1

        finally:
            await self.agent.shutdown()


@pytest.mark.asyncio
class TestMCPIntegration:
    """Test MCP framework integration"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = StoreIntegrationAgent()

    @pytest.mark.asyncio
    async def test_authenticate_user_handler(self):
        """Test the authenticate_user message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart",
                    "username": "test_user",
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "authenticated" in response.result
            assert response.result["authenticated"] is True
            assert "session_id" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_add_to_cart_handler(self):
        """Test the add_to_cart message handler"""
        await self.agent.initialize()

        try:
            # First authenticate user
            auth_message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart",
                    "username": "test_user",
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            auth_response = await self.agent.handle_message(auth_message)
            assert auth_response.result["authenticated"] is True

            # Now add to cart
            cart_message = MCPProtocol.create_request(
                method="add_to_cart",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart",
                    "product_id": "product_001",
                    "product_name": "Test Product",
                    "quantity": 2.0,
                    "unit_price": 5.99
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            cart_response = await self.agent.handle_message(cart_message)

            assert cart_response is not None
            assert cart_response.type == MessageType.RESPONSE
            assert cart_response.result is not None
            assert "success" in cart_response.result
            assert cart_response.result["success"] is True
            assert "cart_summary" in cart_response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_cart_handler(self):
        """Test the get_cart message handler"""
        await self.agent.initialize()

        try:
            # First authenticate user
            auth_message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart",
                    "username": "test_user",
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            await self.agent.handle_message(auth_message)

            # Add an item first
            cart_message = MCPProtocol.create_request(
                method="add_to_cart",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart",
                    "product_id": "product_001",
                    "product_name": "Test Product",
                    "quantity": 1.0,
                    "unit_price": 5.99
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            await self.agent.handle_message(cart_message)

            # Now get cart
            get_cart_message = MCPProtocol.create_request(
                method="get_cart",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            cart_response = await self.agent.handle_message(get_cart_message)

            assert cart_response is not None
            assert cart_response.type == MessageType.RESPONSE
            assert cart_response.result is not None
            assert "cart" in cart_response.result
            assert len(cart_response.result["cart"]["items"]) == 1

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_checkout_handler(self):
        """Test the checkout message handler"""
        await self.agent.initialize()

        try:
            user_id = "test_user"
            store_id = "walmart"

            # Authenticate user
            auth_message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "username": user_id,
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            auth_response = await self.agent.handle_message(auth_message)
            assert auth_response.result["authenticated"] is True

            # Add items to cart
            cart_message = MCPProtocol.create_request(
                method="add_to_cart",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "product_id": "product_001",
                    "product_name": "Test Product",
                    "quantity": 2.0,
                    "unit_price": 5.99
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            await self.agent.handle_message(cart_message)

            # Checkout
            checkout_message = MCPProtocol.create_request(
                method="checkout",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "payment_method": "credit_card",
                    "delivery_method": "delivery",
                    "delivery_address": {
                        "street": "123 Test St",
                        "city": "Test City",
                        "state": "TS",
                        "zip": "12345"
                    },
                    "contact_name": "Test User",
                    "contact_phone": "555-0123"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            checkout_response = await self.agent.handle_message(checkout_message)

            assert checkout_response is not None
            assert checkout_response.type == MessageType.RESPONSE
            assert checkout_response.result is not None
            assert "success" in checkout_response.result
            assert checkout_response.result["success"] is True
            assert "order" in checkout_response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling in message processing"""
        message = MCPProtocol.create_request(
            method="add_to_cart",
            params={},  # Missing required parameters
            source_agent="test-client",
            target_agent="store-integration-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS

    @pytest.mark.asyncio
    async def test_unknown_store(self):
        """Test handling unknown store"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": "test_user",
                    "store_id": "unknown_store",
                    "username": "test_user",
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.ERROR
            assert response.error["code"] == ErrorCode.INVALID_PARAMS

        finally:
            await self.agent.shutdown()


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import StoreIntegrationConfig

        config = StoreIntegrationConfig()

        assert config.agent_name == "store-integration-agent"
        assert len(config.supported_stores) > 0
        assert config.max_concurrent_users > 0
        assert config.max_concurrent_orders > 0
        assert len(config.features) > 0

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, StoreIntegrationConfig

        config = StoreIntegrationConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = StoreIntegrationConfig()
        invalid_config.max_concurrent_users = -1  # Invalid value
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("max_concurrent_users" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = StoreIntegrationAgent()

    def test_cart_operations_performance(self):
        """Test cart operations performance"""
        import time

        user_id = "perf_test_user"
        store_id = "walmart"
        iterations = 100

        start_time = time.time()

        for i in range(iterations):
            cart = self.agent._get_user_cart(f"{user_id}_{i}", store_id)
            cart.add_item(f"product_{i}", f"Product {i}", 1, 5.99)

        end_time = time.time()
        avg_time = (end_time - start_time) / iterations

        assert avg_time < 0.001  # Should be very fast

    def test_session_management_performance(self):
        """Test session management performance"""
        import time

        iterations = 1000

        start_time = time.time()

        for i in range(iterations):
            session = UserSession(
                session_id=f"session_{i}",
                user_id=f"user_{i}",
                store_id="walmart"
            )
            self.agent._set_user_session(f"user_{i}", "walmart", session)
            retrieved = self.agent._get_user_session(f"user_{i}", "walmart")
            assert retrieved is not None

        end_time = time.time()
        avg_time = (end_time - start_time) / (iterations * 3)  # 3 operations per iteration

        assert avg_time < 0.00001  # Should be very fast


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = StoreIntegrationAgent()

    def test_empty_cart_operations(self):
        """Test operations on empty cart"""
        cart = ShoppingCart("walmart", "user123")

        assert len(cart.items) == 0
        assert cart.get_subtotal() == 0.0
        assert cart.get_total() == 0.0

        # Try to remove non-existent item
        success = cart.remove_item("nonexistent")
        assert success is False

        # Try to update non-existent item
        success = cart.update_quantity("nonexistent", 5)
        assert success is False

    def test_zero_quantity_items(self):
        """Test handling zero quantity items"""
        cart = ShoppingCart("walmart", "user123")

        # Add item with zero quantity
        item = cart.add_item("milk", "Whole Milk", 0, 3.99)
        assert item.quantity == 0
        assert item.get_subtotal() == 0.0

        # Update to zero quantity
        success = cart.update_quantity(item.cart_item_id, 0)
        assert success is True
        assert item.quantity == 0

    def test_negative_quantities(self):
        """Test handling negative quantities"""
        cart = ShoppingCart("walmart", "user123")

        # Try to add negative quantity
        item = cart.add_item("milk", "Whole Milk", -1, 3.99)
        assert item.quantity == -1  # Should allow negative for now

        # Update to negative quantity
        success = cart.update_quantity(item.cart_item_id, -5)
        assert success is True
        assert item.quantity == -5

    def test_large_cart_operations(self):
        """Test operations with large cart"""
        cart = ShoppingCart("walmart", "user123")

        # Add many items
        for i in range(100):
            cart.add_item(f"product_{i}", f"Product {i}", 1, 5.99)

        assert len(cart.items) == 100
        assert cart.get_subtotal() == 599.0  # 100 * 5.99

    def test_session_expiry(self):
        """Test session expiry handling"""
        # Create expired session
        expired_session = UserSession(
            session_id="expired",
            user_id="user123",
            store_id="walmart",
            expires_at=datetime.utcnow() - timedelta(hours=1)
        )

        assert expired_session.is_expired()

        # Test validation of expired session
        self.agent._set_user_session("user123", "walmart", expired_session)
        valid_session = self.agent._validate_session("user123", "walmart")
        assert valid_session is None  # Should return None for expired session

    def test_unicode_product_names(self):
        """Test handling unicode product names"""
        cart = ShoppingCart("walmart", "user123")

        unicode_products = [
            ("café_lait", "Café au Lait", 4.99),
            ("mexico_lindo", "México Lindo", 3.99),
            ("sao_paulo", "São Paulo Coffee", 5.99),
            ("中文产品", "Chinese Product", 2.99),
            ("العربية", "Arabic Product", 3.49)
        ]

        for product_id, name, price in unicode_products:
            item = cart.add_item(product_id, name, 1, price)
            assert item.product_name == name
            assert len(item.product_name) > 0

    def test_extreme_prices(self):
        """Test handling extreme prices"""
        cart = ShoppingCart("walmart", "user123")

        # Very cheap item
        cheap_item = cart.add_item("cheap", "Very Cheap", 1, 0.01)
        assert cheap_item.get_subtotal() == 0.01

        # Very expensive item
        expensive_item = cart.add_item("expensive", "Very Expensive", 1, 99999.99)
        assert expensive_item.get_subtotal() == 99999.99

        # Free item
        free_item = cart.add_item("free", "Free Item", 1, 0.00)
        assert free_item.get_subtotal() == 0.00

    def test_long_strings(self):
        """Test handling long strings"""
        cart = ShoppingCart("walmart", "user123")

        # Very long product name
        long_name = "A" * 1000
        item = cart.add_item("long", long_name, 1, 5.99)
        assert item.product_name == long_name

        # Very long special instructions
        long_instructions = "B" * 2000
        item.special_instructions = long_instructions
        assert item.special_instructions == long_instructions

    def test_multiple_stores_same_user(self):
        """Test handling multiple stores for same user"""
        user_id = "multi_store_user"

        # Create carts for different stores
        walmart_cart = self.agent._get_user_cart(user_id, "walmart")
        target_cart = self.agent._get_user_cart(user_id, "target")
        safeway_cart = self.agent._get_user_cart(user_id, "safeway")

        assert walmart_cart.store_id == "walmart"
        assert target_cart.store_id == "target"
        assert safeway_cart.store_id == "safeway"
        assert walmart_cart.user_id == user_id
        assert target_cart.user_id == user_id
        assert safeway_cart.user_id == user_id

        # Add different items to each cart
        walmart_cart.add_item("walmart_item", "Walmart Product", 1, 3.99)
        target_cart.add_item("target_item", "Target Product", 1, 4.99)
        safeway_cart.add_item("safeway_item", "Safeway Product", 1, 2.99)

        assert len(walmart_cart.items) == 1
        assert len(target_cart.items) == 1
        assert len(safeway_cart.items) == 1

    def test_concurrent_cart_operations(self):
        """Test concurrent cart operations"""
        import threading

        cart = ShoppingCart("walmart", "user123")
        results = []

        def add_items():
            for i in range(10):
                item = cart.add_item(f"product_{i}", f"Product {i}", 1, 5.99)
                results.append(item.product_id)

        # Create multiple threads
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=add_items)
            threads.append(thread)

        # Start all threads
        for thread in threads:
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Should have 50 items (5 threads * 10 items each)
        assert len(cart.items) == 50


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = StoreIntegrationAgent()

    @pytest.mark.asyncio
    async def test_complete_shopping_workflow(self):
        """Test complete shopping workflow"""
        await self.agent.initialize()

        try:
            user_id = "e2e_user"
            store_id = "walmart"

            # Step 1: Authenticate
            auth_message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "username": user_id,
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            auth_response = await self.agent.handle_message(auth_message)
            assert auth_response.result["authenticated"] is True

            # Step 2: Add multiple items to cart
            products = [
                ("milk", "Whole Milk", 3.99),
                ("bread", "White Bread", 2.49),
                ("eggs", "Dozen Eggs", 4.99),
                ("cheese", "Cheddar Cheese", 5.99)
            ]

            for product_id, name, price in products:
                add_message = MCPProtocol.create_request(
                    method="add_to_cart",
                    params={
                        "user_id": user_id,
                        "store_id": store_id,
                        "product_id": product_id,
                        "product_name": name,
                        "quantity": 1.0,
                        "unit_price": price
                    },
                    source_agent="test-client",
                    target_agent="store-integration-agent"
                )

                add_response = await self.agent.handle_message(add_message)
                assert add_response.result["success"] is True

            # Step 3: Get cart to verify items
            get_cart_message = MCPProtocol.create_request(
                method="get_cart",
                params={
                    "user_id": user_id,
                    "store_id": store_id
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            cart_response = await self.agent.handle_message(get_cart_message)
            cart_data = cart_response.result["cart"]
            assert len(cart_data["items"]) == 4
            assert cart_data["item_count"] == 4
            assert cart_data["subtotal"] == 17.46  # 3.99 + 2.49 + 4.99 + 5.99

            # Step 4: Checkout
            checkout_message = MCPProtocol.create_request(
                method="checkout",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "payment_method": "credit_card",
                    "delivery_method": "pickup",
                    "pickup_location": "Store Counter",
                    "scheduled_time": "2024-01-15T15:00:00Z",
                    "contact_name": "E2E Test User",
                    "contact_phone": "555-0199"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            checkout_response = await self.agent.handle_message(checkout_message)
            assert checkout_response.result["success"] is True

            order_id = checkout_response.result["order"]["order_id"]

            # Step 5: Check order status
            status_message = MCPProtocol.create_request(
                method="get_order_status",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "order_id": order_id
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            status_response = await self.agent.handle_message(status_message)
            assert status_response.result["status"] == "confirmed"

            # Step 6: Get receipt
            receipt_message = MCPProtocol.create_request(
                method="get_receipt",
                params={
                    "user_id": user_id,
                    "store_id": store_id,
                    "order_id": order_id
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            receipt_response = await self.agent.handle_message(receipt_message)
            assert receipt_response.result["receipt"]["order_total"] > 0

            print("Complete shopping workflow test passed!")

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_multi_store_cart_management(self):
        """Test managing carts across multiple stores"""
        await self.agent.initialize()

        try:
            user_id = "multi_store_user"

            # Authenticate with multiple stores
            stores = ["walmart", "target", "safeway"]

            for store_id in stores:
                auth_message = MCPProtocol.create_request(
                    method="authenticate_user",
                    params={
                        "user_id": user_id,
                        "store_id": store_id,
                        "username": f"{user_id}_{store_id}",
                        "password": "test_password"
                    },
                    source_agent="test-client",
                    target_agent="store-integration-agent"
                )

                auth_response = await self.agent.handle_message(auth_message)
                assert auth_response.result["authenticated"] is True

                # Add different items to each store
                add_message = MCPProtocol.create_request(
                    method="add_to_cart",
                    params={
                        "user_id": user_id,
                        "store_id": store_id,
                        "product_id": f"{store_id}_item",
                        "product_name": f"{store_id.title()} Item",
                        "quantity": 1.0,
                        "unit_price": 5.99
                    },
                    source_agent="test-client",
                    target_agent="store-integration-agent"
                )

                add_response = await self.agent.handle_message(add_message)
                assert add_response.result["success"] is True

            # Verify each store has its own cart
            for store_id in stores:
                get_cart_message = MCPProtocol.create_request(
                    method="get_cart",
                    params={
                        "user_id": user_id,
                        "store_id": store_id
                    },
                    source_agent="test-client",
                    target_agent="store-integration-agent"
                )

                cart_response = await self.agent.handle_message(get_cart_message)
                cart_data = cart_response.result["cart"]
                assert len(cart_data["items"]) == 1
                assert cart_data["items"][0]["product_id"] == f"{store_id}_item"

            print("Multi-store cart management test passed!")

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_recovery_and_retry(self):
        """Test error recovery and retry mechanisms"""
        await self.agent.initialize()

        try:
            # Test with invalid parameters
            invalid_message = MCPProtocol.create_request(
                method="add_to_cart",
                params={
                    "user_id": "test_user",
                    "store_id": "walmart",
                    "product_id": "",  # Invalid empty product_id
                    "product_name": "",  # Invalid empty product_name
                    "quantity": 0,  # Invalid zero quantity
                    "unit_price": -1  # Invalid negative price
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            invalid_response = await self.agent.handle_message(invalid_message)
            assert invalid_response.type == MessageType.ERROR
            assert invalid_response.error["code"] == ErrorCode.INVALID_PARAMS

            # Test with unknown store
            unknown_store_message = MCPProtocol.create_request(
                method="authenticate_user",
                params={
                    "user_id": "test_user",
                    "store_id": "unknown_store",
                    "username": "test_user",
                    "password": "test_password"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            unknown_response = await self.agent.handle_message(unknown_store_message)
            assert unknown_response.type == MessageType.ERROR
            assert "not supported" in unknown_response.error["message"]

            # Test with unauthenticated user
            unauth_message = MCPProtocol.create_request(
                method="get_cart",
                params={
                    "user_id": "unauthenticated_user",
                    "store_id": "walmart"
                },
                source_agent="test-client",
                target_agent="store-integration-agent"
            )

            unauth_response = await self.agent.handle_message(unauth_message)
            assert unauth_response.result["error"] == "User not authenticated"

            print("Error recovery and retry test passed!")

        finally:
            await self.agent.shutdown()


# Demo and usage examples
async def demo_store_integration_agent():
    """Comprehensive demo of Store Integration Agent capabilities"""
    print("=== Store Integration Agent Comprehensive Demo ===")

    agent = StoreIntegrationAgent()
    await agent.initialize()

    try:
        user_id = "demo_user"
        store_id = "walmart"

        # Demo 1: User Authentication
        print("\n--- Demo 1: User Authentication ---")
        auth_result = await agent.authenticate_user_handler({
            "method": "authenticate_user",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "username": user_id,
                "password": "demo_password"
            }
        })

        print(f"Authentication result: {auth_result}")

        if auth_result.get("result", {}).get("authenticated"):
            session_id = auth_result["result"]["session_id"]

            # Demo 2: Cart Management
            print("\n--- Demo 2: Cart Management ---")

            # Add multiple items
            products = [
                ("milk", "Whole Milk", 3.99, 2.0),
                ("bread", "White Bread", 2.49, 1.0),
                ("eggs", "Dozen Eggs", 4.99, 1.0),
                ("cheese", "Cheddar Cheese", 5.99, 1.0)
            ]

            for product_id, name, price, quantity in products:
                add_result = await agent.add_to_cart_handler({
                    "method": "add_to_cart",
                    "params": {
                        "user_id": user_id,
                        "store_id": store_id,
                        "product_id": product_id,
                        "product_name": name,
                        "quantity": quantity,
                        "unit_price": price
                    }
                })

                if add_result.get("result", {}).get("success"):
                    cart_summary = add_result["result"]["cart_summary"]
                    print(f"Added {name}: ${price:.2f} x {quantity} = ${price * quantity:.2f}")
                    print(f"Cart: {cart_summary['item_count']} items, ${cart_summary['subtotal']:.2f} total")

            # Get final cart
            cart_result = await agent.get_cart_handler({
                "method": "get_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id
                }
            })

            cart_data = cart_result.get("result", {}).get("cart", {})
            print(f"\nFinal cart: {cart_data.get('item_count', 0)} items")
            print(f"Subtotal: ${cart_data.get('subtotal', 0):.2f}")
            print(f"Total: ${cart_data.get('total', 0):.2f}")

            for item in cart_data.get("items", []):
                print(f"  • {item['product_name']}: {item['quantity']} x ${item['unit_price']:.2f}")

            # Demo 3: Checkout Process
            print("\n--- Demo 3: Checkout Process ---")

            checkout_result = await agent.checkout_handler({
                "method": "checkout",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "payment_method": "credit_card",
                    "delivery_method": "pickup",
                    "pickup_location": "Store Counter",
                    "scheduled_time": "2024-01-15T15:00:00Z",
                    "contact_name": "Demo User",
                    "contact_phone": "555-0199",
                    "special_instructions": "Please double bag the groceries"
                }
            })

            if checkout_result.get("result", {}).get("success"):
                order_data = checkout_result["result"]["order"]
                order_id = order_data["order_id"]

                print("Checkout successful!")
                print(f"Order ID: {order_id}")
                print(f"Order Total: ${order_data['order_total']:.2f}")
                print(f"Estimated Delivery: {order_data.get('estimated_delivery_time', 'N/A')}")

                # Demo 4: Order Tracking
                print("\n--- Demo 4: Order Tracking ---")

                status_result = await agent.get_order_status_handler({
                    "method": "get_order_status",
                    "params": {
                        "user_id": user_id,
                        "store_id": store_id,
                        "order_id": order_id
                    }
                })

                print(f"Order Status: {status_result.get('result', {}).get('status', 'unknown')}")

                # Demo 5: Receipt Retrieval
                print("\n--- Demo 5: Receipt Retrieval ---")

                receipt_result = await agent.get_receipt_handler({
                    "method": "get_receipt",
                    "params": {
                        "user_id": user_id,
                        "store_id": store_id,
                        "order_id": order_id
                    }
                })

                receipt_data = receipt_result.get("result", {}).get("receipt", {})
                if receipt_data:
                    print(f"Receipt for Order {order_id}:")
                    print(f"  Store: {receipt_data['store_id']}")
                    print(f"  Total: ${receipt_data['order_total']:.2f}")
                    print(f"  Status: {receipt_data['order_status']}")
                    print(f"  Created: {receipt_data['created_at']}")

                    # Show cart items
                    cart_items = receipt_data.get("cart", {}).get("items", [])
                    if cart_items:
                        print("  Items:")
                        for item in cart_items:
                            subtotal = item['quantity'] * item['unit_price']
                            print(f"    • {item['product_name']}: {item['quantity']} x ${item['unit_price']:.2f} = ${subtotal:.2f}")
                else:
                    print("Receipt not available")

    finally:
        await agent.shutdown()

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_store_integration_agent())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
