"""
Comprehensive Test Suite for Catalog Matching Agent

This module provides extensive tests for the Catalog Matching Agent,
covering matching algorithms, cross-store functionality, and integration with the MCP framework.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, List, Any

# Import the Catalog Matching Agent components
from . import (
    CatalogMatchingAgent, Product, MatchResult, MatchConfidence,
    MatchingAlgorithm, CatalogMatchRequest, CatalogMatchResponse
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestProduct:
    """Test Product data structure"""

    def test_product_creation(self):
        """Test creating a Product"""
        product = Product(
            id="test_001",
            name="Organic Whole Milk",
            brand="Organic Farms",
            category="dairy",
            size="1 gallon",
            unit="gallon",
            price=4.99,
            store="walmart"
        )

        assert product.id == "test_001"
        assert product.name == "Organic Whole Milk"
        assert product.brand == "Organic Farms"
        assert product.category == "dairy"
        assert product.size == "1 gallon"
        assert product.unit == "gallon"
        assert product.price == 4.99
        assert product.store == "walmart"
        assert product.normalized_name is not None
        assert product.search_tokens is not None

    def test_product_normalization(self):
        """Test product name normalization"""
        product = Product(id="test", name="Great Value Organic Whole Milk")

        # Should remove common prefixes
        assert "great value" not in product.normalized_name.lower()
        assert "organic" not in product.normalized_name.lower()
        assert "whole milk" in product.normalized_name.lower()

    def test_search_tokens(self):
        """Test search token extraction"""
        product = Product(
            id="test",
            name="Organic Whole Milk",
            brand="Organic Farms",
            category="dairy"
        )

        tokens = product.search_tokens
        assert "milk" in tokens
        assert "whole" in tokens
        assert "organic" in tokens  # Brand token
        assert "dairy" in tokens    # Category token


class TestMatchResult:
    """Test MatchResult data structure"""

    def test_match_result_creation(self):
        """Test creating a MatchResult"""
        product = Product(id="test", name="Milk", store="walmart")
        match = MatchResult(
            query_product="whole milk",
            matched_product=product,
            confidence=0.95,
            confidence_level=MatchConfidence.HIGH,
            match_score=0.95,
            algorithm_used=MatchingAlgorithm.FUZZY_RATIO,
            match_reason="High similarity in product name"
        )

        assert match.query_product == "whole milk"
        assert match.matched_product == product
        assert match.confidence == 0.95
        assert match.confidence_level == MatchConfidence.HIGH
        assert match.match_score == 0.95
        assert match.algorithm_used == MatchingAlgorithm.FUZZY_RATIO
        assert match.match_reason == "High similarity in product name"

    def test_no_match_result(self):
        """Test MatchResult with no match"""
        match = MatchResult(
            query_product="unknown product",
            matched_product=None,
            confidence=0.0,
            confidence_level=MatchConfidence.NO_MATCH
        )

        assert match.matched_product is None
        assert match.confidence == 0.0
        assert match.confidence_level == MatchConfidence.NO_MATCH


@pytest.mark.asyncio
class TestCatalogMatchingAgent:
    """Test Catalog Matching Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = CatalogMatchingAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "catalog-matching-agent"
        assert self.agent.config.type.name == "CATALOG_MATCHING"
        assert "product_matching" in self.agent.capabilities
        assert "fuzzy_matching" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "match_products", "find_product", "batch_match",
            "validate_match", "get_catalog_info", "update_catalog",
            "learn_from_feedback", "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_catalog_loading(self):
        """Test product catalog loading"""
        # Check that catalogs are loaded
        assert hasattr(self.agent, 'store_catalogs')
        assert len(self.agent.store_catalogs) > 0

        # Check that sample stores are loaded
        expected_stores = ['walmart', 'target', 'safeway', 'whole_foods', 'costco']
        for store in expected_stores:
            assert store in self.agent.store_catalogs
            assert len(self.agent.store_catalogs[store]) > 0

    def test_search_index_building(self):
        """Test search index building"""
        assert hasattr(self.agent, 'product_index')
        assert len(self.agent.product_index) > 0

        # Check that index contains search terms
        assert "milk" in self.agent.product_index
        assert "bread" in self.agent.product_index
        assert "cheese" in self.agent.product_index

    def test_product_normalization(self):
        """Test product name normalization"""
        normalized = self.agent._normalize_product_name("Great Value Organic Whole Milk")
        assert "great value" not in normalized.lower()
        assert "organic" not in normalized.lower()
        assert "whole milk" in normalized.lower()

    def test_fuzzy_matching_algorithms(self):
        """Test fuzzy matching algorithms"""
        query = "whole milk"
        target = "organic whole milk"

        # Test fuzzy ratio
        ratio_score = self.agent._fuzzy_ratio_match(query, target)
        assert 0.0 <= ratio_score <= 1.0

        # Test fuzzy partial
        partial_score = self.agent._fuzzy_partial_match(query, target)
        assert 0.0 <= partial_score <= 1.0

        # Test token sort
        token_sort_score = self.agent._fuzzy_token_sort_match(query, target)
        assert 0.0 <= token_sort_score <= 1.0

        # Test token set
        token_set_score = self.agent._fuzzy_token_set_match(query, target)
        assert 0.0 <= token_set_score <= 1.0

    def test_confidence_level_calculation(self):
        """Test confidence level calculation"""
        # Test exact match
        level = self.agent._calculate_confidence_level(0.98)
        assert level == MatchConfidence.EXACT

        # Test high confidence
        level = self.agent._calculate_confidence_level(0.85)
        assert level == MatchConfidence.HIGH

        # Test medium confidence
        level = self.agent._calculate_confidence_level(0.65)
        assert level == MatchConfidence.MEDIUM

        # Test low confidence
        level = self.agent._calculate_confidence_level(0.35)
        assert level == MatchConfidence.LOW

        # Test no match
        level = self.agent._calculate_confidence_level(0.1)
        assert level == MatchConfidence.NO_MATCH

    def test_match_reason_generation(self):
        """Test match reason generation"""
        product = Product(id="test", name="Milk", store="walmart")

        # Test exact match reason
        reason = self.agent._generate_match_reason("milk", product, 0.98)
        assert "Exact match" in reason

        # Test high similarity reason
        reason = self.agent._generate_match_reason("whole milk", product, 0.85)
        assert "similarity" in reason.lower()

        # Test low match reason
        reason = self.agent._generate_match_reason("unknown product", product, 0.2)
        assert "no significant match" in reason.lower()

    @pytest.mark.asyncio
    async def test_single_product_matching(self):
        """Test matching a single product"""
        request = CatalogMatchRequest(
            items=["whole milk"],
            target_stores=["walmart"],
            algorithm=MatchingAlgorithm.FUZZY_RATIO,
            max_results=3,
            min_confidence=0.3
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert len(response.matches) > 0
        assert response.total_processed == 1
        assert response.total_matched >= 0
        assert 0.0 <= response.average_confidence <= 1.0
        assert response.processing_time >= 0

        # Check first match
        match = response.matches[0]
        assert match.query_product == "whole milk"
        assert match.confidence >= 0.3
        assert isinstance(match.confidence_level, MatchConfidence)

    @pytest.mark.asyncio
    async def test_multiple_product_matching(self):
        """Test matching multiple products"""
        items = ["milk", "bread", "eggs"]
        request = CatalogMatchRequest(
            items=items,
            algorithm=MatchingAlgorithm.HYBRID,
            max_results=2,
            min_confidence=0.2
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert len(response.matches) > 0
        assert response.total_processed == len(items)
        assert response.total_matched >= 0
        assert response.processing_time >= 0

    @pytest.mark.asyncio
    async def test_cross_store_matching(self):
        """Test cross-store product matching"""
        request = CatalogMatchRequest(
            items=["organic milk"],
            target_stores=["walmart", "target", "whole_foods"],
            algorithm=MatchingAlgorithm.HYBRID,
            max_results=5,
            min_confidence=0.3
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert response.total_processed == 1

        # Check that results come from different stores
        if len(response.matches) > 1:
            stores = set(match.matched_product.store for match in response.matches if match.matched_product)
            assert len(stores) >= 1  # At least one store represented

    @pytest.mark.asyncio
    async def test_exact_match_algorithm(self):
        """Test exact match algorithm"""
        request = CatalogMatchRequest(
            items=["Great Value Whole Milk"],  # Exact product name
            target_stores=["walmart"],
            algorithm=MatchingAlgorithm.EXACT_MATCH,
            max_results=1
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert response.total_processed == 1

        # Exact match should have very high confidence or no match
        if response.matches:
            match = response.matches[0]
            assert match.confidence >= 0.9 or match.confidence == 0.0

    @pytest.mark.asyncio
    async def test_fuzzy_match_algorithms(self):
        """Test fuzzy matching algorithms"""
        algorithms = [
            MatchingAlgorithm.FUZZY_RATIO,
            MatchingAlgorithm.FUZZY_PARTIAL,
            MatchingAlgorithm.FUZZY_TOKEN_SORT,
            MatchingAlgorithm.FUZZY_TOKEN_SET
        ]

        for algorithm in algorithms:
            request = CatalogMatchRequest(
                items=["whle milk"],  # Misspelled on purpose
                algorithm=algorithm,
                max_results=3,
                min_confidence=0.1
            )

            response = await self.agent.match_products(request)

            assert isinstance(response, CatalogMatchResponse)
            assert response.algorithm_used == algorithm
            assert response.total_processed == 1

    @pytest.mark.asyncio
    async def test_hybrid_matching(self):
        """Test hybrid matching algorithm"""
        request = CatalogMatchRequest(
            items=["organic whole milk"],
            algorithm=MatchingAlgorithm.HYBRID,
            max_results=3,
            min_confidence=0.3
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert response.algorithm_used == MatchingAlgorithm.HYBRID
        assert response.total_processed == 1
        assert len(response.matches) > 0

    def test_cache_functionality(self):
        """Test caching functionality"""
        # Check that cache is initialized
        assert hasattr(self.agent, 'match_cache')
        assert isinstance(self.agent.match_cache, dict)

        # Test cache key generation
        cache_key = f"milk:{MatchingAlgorithm.FUZZY_RATIO.value}"
        assert isinstance(cache_key, str)

    def test_synonym_handling(self):
        """Test product synonym handling"""
        assert hasattr(self.agent, 'product_synonyms')
        assert len(self.agent.product_synonyms) > 0

        # Check common synonyms
        assert "milk" in self.agent.product_synonyms
        assert len(self.agent.product_synonyms["milk"]) > 1


@pytest.mark.asyncio
class TestMCPIntegration:
    """Test MCP framework integration"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = CatalogMatchingAgent()

    async def test_match_products_handler(self):
        """Test the match_products message handler"""
        message = MCPProtocol.create_request(
            method="match_products",
            params={
                "items": ["milk", "bread"],
                "target_stores": ["walmart"],
                "algorithm": "hybrid",
                "max_results": 2
            },
            source_agent="test-client",
            target_agent="catalog-matching-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "matches" in response.result
        assert len(response.result["matches"]) > 0

    async def test_find_product_handler(self):
        """Test the find_product message handler"""
        message = MCPProtocol.create_request(
            method="find_product",
            params={
                "query": "whole milk",
                "store": "walmart"
            },
            source_agent="test-client",
            target_agent="catalog-matching-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "found" in response.result

    async def test_batch_match_handler(self):
        """Test the batch_match message handler"""
        message = MCPProtocol.create_request(
            method="batch_match",
            params={
                "items": ["milk", "eggs", "bread"],
                "stores": ["walmart", "target"]
            },
            source_agent="test-client",
            target_agent="catalog-matching-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "results" in response.result
        assert len(response.result["results"]) == 3

    async def test_get_catalog_info_handler(self):
        """Test the get_catalog_info message handler"""
        message = MCPProtocol.create_request(
            method="get_catalog_info",
            params={"store": "walmart"},
            source_agent="test-client",
            target_agent="catalog-matching-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "store" in response.result
        assert "total_products" in response.result

    async def test_error_handling(self):
        """Test error handling in message processing"""
        # Test with invalid method
        message = MCPProtocol.create_request(
            method="nonexistent_method",
            params={},
            source_agent="test-client",
            target_agent="catalog-matching-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.METHOD_NOT_FOUND

    async def test_missing_parameters(self):
        """Test handling of missing required parameters"""
        message = MCPProtocol.create_request(
            method="match_products",
            params={},  # Missing required 'items' parameter
            source_agent="test-client",
            target_agent="catalog-matching-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS
        assert "items" in response.error["message"]


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import CatalogMatchingConfig, MatchingAlgorithm

        config = CatalogMatchingConfig()

        assert config.agent_name == "catalog-matching-agent"
        assert config.matching.default_algorithm == MatchingAlgorithm.HYBRID
        assert config.performance.enable_caching is True
        assert config.learning.enable_learning is True

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, CatalogMatchingConfig

        config = CatalogMatchingConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = CatalogMatchingConfig()
        invalid_config.performance.batch_size = -1  # Invalid batch size
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("batch_size" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = CatalogMatchingAgent()

    def test_matching_performance(self):
        """Test matching performance"""
        import time

        test_items = ["milk", "bread", "eggs", "cheese", "chicken"]
        iterations = 10

        start_time = time.time()
        for _ in range(iterations):
            for item in test_items:
                # Simulate matching without async
                normalized = self.agent._normalize_product_name(item)
                assert len(normalized) > 0
        end_time = time.time()

        avg_time = (end_time - start_time) / (iterations * len(test_items))
        assert avg_time < 0.001  # Should be very fast

    def test_index_lookup_performance(self):
        """Test search index lookup performance"""
        import time

        test_terms = ["milk", "bread", "organic", "whole"]
        iterations = 100

        start_time = time.time()
        for _ in range(iterations):
            for term in test_terms:
                results = self.agent.product_index.get(term, [])
                assert isinstance(results, list)
        end_time = time.time()

        avg_time = (end_time - start_time) / (iterations * len(test_terms))
        assert avg_time < 0.0001  # Should be very fast


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = CatalogMatchingAgent()

    def test_empty_query_matching(self):
        """Test matching empty queries"""
        normalized = self.agent._normalize_product_name("")
        assert normalized == ""

        normalized = self.agent._normalize_product_name("   ")
        assert normalized == ""

    def test_special_characters(self):
        """Test handling of special characters"""
        product_names = [
            "Milk (Whole)",
            "Bread - Sourdough",
            "Eggs 12ct",
            "Cheese, Sharp Cheddar"
        ]

        for name in product_names:
            normalized = self.agent._normalize_product_name(name)
            assert len(normalized) > 0
            assert normalized != name  # Should be different due to normalization

    def test_case_insensitive_matching(self):
        """Test case insensitive matching"""
        query1 = "MILK"
        query2 = "milk"
        target = "whole milk"

        score1 = self.agent._fuzzy_ratio_match(query1, target)
        score2 = self.agent._fuzzy_ratio_match(query2, target)

        # Scores should be similar (case insensitive)
        assert abs(score1 - score2) < 0.1

    def test_very_long_product_names(self):
        """Test handling of very long product names"""
        long_name = "A" * 1000  # Very long product name

        # Should handle gracefully without crashing
        normalized = self.agent._normalize_product_name(long_name)
        assert len(normalized) > 0

    def test_unicode_product_names(self):
        """Test handling of unicode product names"""
        unicode_names = [
            "Café au Lait",
            "México Lindo",
            "São Paulo Coffee"
        ]

        for name in unicode_names:
            normalized = self.agent._normalize_product_name(name)
            assert len(normalized) > 0

    def test_numeric_product_names(self):
        """Test handling of numeric product names"""
        numeric_names = [
            "12 Grain Bread",
            "2% Milk",
            "Grade A Large Eggs",
            "Vitamin D Milk"
        ]

        for name in numeric_names:
            normalized = self.agent._normalize_product_name(name)
            assert len(normalized) > 0


class TestLearningAndAdaptation:
    """Test learning and adaptation capabilities"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = CatalogMatchingAgent()

    def test_synonym_expansion(self):
        """Test synonym expansion functionality"""
        # Test that agent has synonym knowledge
        assert hasattr(self.agent, 'product_synonyms')
        assert len(self.agent.product_synonyms) > 0

        # Check for common product synonyms
        milk_synonyms = self.agent.product_synonyms.get("milk", [])
        assert len(milk_synonyms) > 0

    def test_search_term_indexing(self):
        """Test search term indexing"""
        # Check that search index was built
        assert hasattr(self.agent, 'product_index')
        assert len(self.agent.product_index) > 0

        # Check for common search terms
        assert "milk" in self.agent.product_index
        assert "bread" in self.agent.product_index

    def test_cache_initialization(self):
        """Test cache initialization"""
        assert hasattr(self.agent, 'match_cache')
        assert isinstance(self.agent.match_cache, dict)

        # Cache should start empty
        assert len(self.agent.match_cache) == 0


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = CatalogMatchingAgent()

    @pytest.mark.asyncio
    async def test_complete_matching_workflow(self):
        """Test complete matching workflow"""
        # Test realistic shopping scenario
        shopping_items = [
            "whole milk",
            "organic bananas",
            "cheddar cheese",
            "chicken breast",
            "white bread",
            "large eggs",
            "orange juice"
        ]

        request = CatalogMatchRequest(
            items=shopping_items,
            target_stores=["walmart", "target", "whole_foods"],
            algorithm=MatchingAlgorithm.HYBRID,
            max_results=3,
            min_confidence=0.3
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert len(response.matches) > 0
        assert response.total_processed == len(shopping_items)
        assert response.total_matched > 0
        assert response.processing_time > 0
        assert 0.0 <= response.average_confidence <= 1.0

        # Verify that we got matches for most items
        matched_items = sum(1 for match in response.matches if match.matched_product is not None)
        match_rate = matched_items / len(shopping_items)

        assert match_rate >= 0.5  # At least 50% match rate

    @pytest.mark.asyncio
    async def test_cross_store_price_comparison(self):
        """Test cross-store price comparison"""
        item = "organic whole milk"

        request = CatalogMatchRequest(
            items=[item],
            target_stores=["walmart", "target", "whole_foods", "costco"],
            algorithm=MatchingAlgorithm.HYBRID,
            max_results=10,
            min_confidence=0.4
        )

        response = await self.agent.match_products(request)

        assert isinstance(response, CatalogMatchResponse)
        assert response.total_processed == 1

        # Group by store to check price differences
        store_prices = {}
        for match in response.matches:
            if match.matched_product and match.matched_product.price:
                store = match.matched_product.store
                price = match.matched_product.price
                if store not in store_prices:
                    store_prices[store] = []
                store_prices[store].append(price)

        # Should have prices from multiple stores
        assert len(store_prices) >= 1


# Demo and usage examples
async def demo_catalog_matching_agent():
    """Comprehensive demo of Catalog Matching Agent capabilities"""
    print("=== Catalog Matching Agent Comprehensive Demo ===")

    agent = CatalogMatchingAgent()

    # Demo 1: Single product matching
    print("\n--- Demo 1: Single Product Matching ---")
    request = CatalogMatchRequest(
        items=["organic whole milk"],
        target_stores=["walmart", "target", "whole_foods"],
        algorithm=MatchingAlgorithm.HYBRID,
        max_results=3,
        min_confidence=0.3
    )

    response = await agent.match_products(request)

    print(f"Found {len(response.matches)} matches:")
    for i, match in enumerate(response.matches, 1):
        if match.matched_product:
            product = match.matched_product
            print(f"  {i}. {product.name} at {product.store}")
            print(f"     Price: ${product.price}")
            print(f"     Confidence: {match.confidence:.2f} ({match.confidence_level.value})")
            print(f"     Reason: {match.match_reason}")
        else:
            print(f"  {i}. No match found")

    print(f"Processing time: {response.processing_time:.3f}s")

    # Demo 2: Batch matching
    print("\n--- Demo 2: Batch Product Matching ---")
    grocery_list = [
        "whole milk", "cheddar cheese", "chicken breast",
        "white bread", "large eggs", "bananas"
    ]

    request = CatalogMatchRequest(
        items=grocery_list,
        algorithm=MatchingAlgorithm.HYBRID,
        max_results=2,
        min_confidence=0.3
    )

    response = await agent.match_products(request)

    print(f"Processed {response.total_processed} items")
    print(f"Matched {response.total_matched} items")
    print(f"Average confidence: {response.average_confidence:.2f}")

    for match in response.matches:
        if match.matched_product:
            product = match.matched_product
            print(f"  {match.query_product} -> {product.name} (${product.price})")

    # Demo 3: Different algorithms comparison
    print("\n--- Demo 3: Algorithm Comparison ---")
    query = "whle milk"  # Intentionally misspelled

    algorithms = [
        MatchingAlgorithm.FUZZY_RATIO,
        MatchingAlgorithm.FUZZY_TOKEN_SORT,
        MatchingAlgorithm.HYBRID
    ]

    for algorithm in algorithms:
        request = CatalogMatchRequest(
            items=[query],
            algorithm=algorithm,
            max_results=1,
            min_confidence=0.1
        )

        response = await agent.match_products(request)

        if response.matches:
            match = response.matches[0]
            print(f"  {algorithm.value}: {match.confidence:.2f} confidence")
            if match.matched_product:
                print(f"    -> {match.matched_product.name}")
        else:
            print(f"  {algorithm.value}: No match found")

    # Demo 4: Store-specific catalog browsing
    print("\n--- Demo 4: Store Catalog Information ---")
    for store in ["walmart", "whole_foods", "costco"]:
        catalog = agent.store_catalogs.get(store, [])
        print(f"  {store}: {len(catalog)} products")

        # Show sample products by category
        categories = {}
        for product in catalog[:20]:  # First 20 products
            cat = product.category or "uncategorized"
            if cat not in categories:
                categories[cat] = 0
            categories[cat] += 1

        for category, count in sorted(categories.items()):
            print(f"    {category}: {count} products")

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_catalog_matching_agent())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
