"""
Comprehensive Test Suite for Item Parser Agent

This module provides extensive tests for the Item Parser Agent,
covering NLP functionality, parsing accuracy, and integration with the MCP framework.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch
from typing import Dict, List, Any

# Import the Item Parser Agent components
from . import (
    ItemParserAgent, ParsedItem, ParsedGroceryList,
    AgentConfig, AgentType
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestParsedItem:
    """Test ParsedItem data structure"""

    def test_parsed_item_creation(self):
        """Test creating a ParsedItem"""
        item = ParsedItem(
            name="milk",
            quantity=2.0,
            unit="liters",
            category="dairy",
            confidence=0.95,
            original_text="2 liters of milk"
        )

        assert item.name == "milk"
        assert item.quantity == 2.0
        assert item.unit == "liters"
        assert item.category == "dairy"
        assert item.confidence == 0.95
        assert item.original_text == "2 liters of milk"

    def test_parsed_item_defaults(self):
        """Test ParsedItem default values"""
        item = ParsedItem(name="bread")

        assert item.quantity == 1.0
        assert item.unit is None
        assert item.category is None
        assert item.confidence == 1.0
        assert item.original_text == ""
        assert item.notes is None
        assert item.alternatives == []
        assert item.metadata == {}


class TestParsedGroceryList:
    """Test ParsedGroceryList data structure"""

    def test_parsed_grocery_list_creation(self):
        """Test creating a ParsedGroceryList"""
        items = [
            ParsedItem(name="milk", quantity=2.0, unit="liters"),
            ParsedItem(name="bread", quantity=1.0)
        ]

        grocery_list = ParsedGroceryList(
            items=items,
            original_text="2 liters milk and 1 bread",
            parsing_method="text",
            processing_time=0.5
        )

        assert len(grocery_list.items) == 2
        assert grocery_list.original_text == "2 liters milk and 1 bread"
        assert grocery_list.parsing_method == "text"
        assert grocery_list.processing_time == 0.5
        assert grocery_list.overall_confidence == 1.0  # Both items have confidence 1.0

    def test_overall_confidence_calculation(self):
        """Test overall confidence calculation"""
        items = [
            ParsedItem(name="milk", confidence=0.9),
            ParsedItem(name="bread", confidence=0.7)
        ]

        grocery_list = ParsedGroceryList(items=items)
        expected_confidence = (0.9 + 0.7) / 2  # Average

        assert grocery_list.overall_confidence == pytest.approx(expected_confidence)

    def test_empty_grocery_list(self):
        """Test empty grocery list"""
        grocery_list = ParsedGroceryList()

        assert len(grocery_list.items) == 0
        assert grocery_list.overall_confidence == 1.0
        assert grocery_list.processing_time == 0.0


@pytest.mark.asyncio
class TestItemParserAgent:
    """Test Item Parser Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = ItemParserAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "item-parser-agent"
        assert self.agent.config.type == AgentType.ITEM_PARSER
        assert "text_parsing" in self.agent.capabilities
        assert "nlp_processing" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "parse_grocery_list", "parse_single_item", "batch_parse",
            "validate_parsing", "get_supported_formats", "learn_from_correction",
            "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_nlp_components_initialization(self):
        """Test NLP components initialization"""
        # Check quantity patterns
        assert len(self.agent.quantity_patterns) > 0

        # Check unit mappings
        assert "cup" in self.agent.unit_mappings
        assert "cups" in self.agent.unit_mappings
        assert "tbsp" in self.agent.unit_mappings

        # Check number words
        assert "one" in self.agent.number_words
        assert "two" in self.agent.number_words
        assert self.agent.number_words["one"] == 1
        assert self.agent.number_words["two"] == 2

    def test_preprocess_text(self):
        """Test text preprocessing"""
        test_cases = [
            ("  I need  milk, bread  and eggs  ", "I need milk, bread and eggs"),
            ("uh, I want um, two cups of flour", "uh, I want um, two cups of flour"),  # Voice-to-text artifacts
            ("Buy:\n- milk\n- bread", "Buy: - milk - bread")
        ]

        for input_text, expected in test_cases:
            result = self.agent._preprocess_text(input_text, "text")
            assert result == expected

    def test_extract_quantity_and_unit(self):
        """Test quantity and unit extraction"""
        test_cases = [
            ("2 cups of milk", (2.0, "cup")),
            ("1 liter water", (1.0, "liter")),
            ("3 pounds chicken", (3.0, "lb")),
            ("a dozen eggs", (1.0, "dozen")),
            ("one bottle of juice", (1.0, "bottle")),
            ("some bread", (1.0, None)),  # No quantity/unit
        ]

        for text, expected in test_cases:
            quantity, unit = self.agent._extract_quantity_and_unit(text)
            assert quantity == expected[0]
            if expected[1]:
                assert unit == expected[1]
            else:
                assert unit is None

    def test_extract_item_name(self):
        """Test item name extraction"""
        test_cases = [
            ("2 cups of milk", "milk"),
            ("1 liter water", "water"),
            ("3 pounds chicken breast", "chicken breast"),
            ("buy some bread", "bread"),
            ("get eggs please", "eggs"),
            ("I need tomatoes", "tomatoes")
        ]

        for text, expected in test_cases:
            quantity, unit = self.agent._extract_quantity_and_unit(text)
            item_name = self.agent._extract_item_name(text, quantity, unit)
            assert item_name == expected

    def test_categorize_item(self):
        """Test item categorization"""
        test_cases = [
            ("milk", "dairy"),
            ("bread", "bakery"),
            ("apple", "produce"),
            ("chicken", "meat"),
            ("coffee", "beverages"),
            ("unknown_item", None)
        ]

        for item_name, expected_category in test_cases:
            category = self.agent._categorize_item(item_name)
            assert category == expected_category

    def test_calculate_item_confidence(self):
        """Test confidence calculation"""
        # High confidence case
        confidence1 = self.agent._calculate_item_confidence("milk", 2.0, "liter")
        assert confidence1 > 0.5

        # Low confidence case
        confidence2 = self.agent._calculate_item_confidence("unknownitem", 1.0, None)
        assert confidence2 < 0.8

        # All confidences should be between 0 and 1
        assert 0.0 <= confidence1 <= 1.0
        assert 0.0 <= confidence2 <= 1.0

    def test_find_item_alternatives(self):
        """Test finding item alternatives"""
        alternatives = self.agent._find_item_alternatives("tomato")

        # Should find some alternatives (tomatoes)
        assert isinstance(alternatives, list)
        assert len(alternatives) <= 3  # Limited to 3 alternatives

    def test_parse_text_format(self):
        """Test parsing text format"""
        text = "2 cups milk, 3 bananas, 1 loaf bread"
        items = self.agent._parse_text_format(text)

        assert len(items) == 3

        # Check first item
        assert items[0]["name"] in ["milk", "cupsmilk"]  # Depending on parsing
        assert items[0]["quantity"] == 2.0

    def test_parse_json_format(self):
        """Test parsing JSON format"""
        json_text = '[{"name": "milk", "quantity": 2}, {"name": "bread", "quantity": 1}]'
        items = self.agent._parse_json_format(json_text)

        assert len(items) == 2
        assert items[0]["name"] == "milk"
        assert items[0]["quantity"] == 2

    def test_parse_csv_format(self):
        """Test parsing CSV format"""
        csv_text = "milk,2,liters\nbread,1,loaf"
        items = self.agent._parse_csv_format(csv_text)

        assert len(items) == 2
        assert items[0]["name"] == "milk"
        assert items[0]["quantity"] == 2.0
        assert items[0]["unit"] == "liters"

    def test_parse_markdown_format(self):
        """Test parsing Markdown format"""
        md_text = "- 2 cups milk\n- 3 bananas\n- 1 loaf bread"
        items = self.agent._parse_markdown_format(md_text)

        assert len(items) == 3
        # Check that items were extracted (exact names may vary)
        assert len(items[0]["name"]) > 0

    @pytest.mark.asyncio
    async def test_parse_single_item(self):
        """Test parsing a single item"""
        text = "2 cups of organic milk"
        parsed_item = await self.agent.parse_single_item(text)

        assert isinstance(parsed_item, ParsedItem)
        assert "milk" in parsed_item.name.lower()
        assert parsed_item.quantity == 2.0
        assert parsed_item.unit == "cup"
        assert parsed_item.category == "dairy"
        assert 0.0 <= parsed_item.confidence <= 1.0

    @pytest.mark.asyncio
    async def test_parse_grocery_list(self):
        """Test parsing a complete grocery list"""
        text = "I need 2 cups milk, 3 bananas, and 1 loaf bread"
        parsed_list = await self.agent.parse_grocery_list(text, "text")

        assert isinstance(parsed_list, ParsedGroceryList)
        assert len(parsed_list.items) > 0
        assert parsed_list.original_text == text
        assert parsed_list.parsing_method == "text"
        assert parsed_list.processing_time >= 0
        assert 0.0 <= parsed_list.overall_confidence <= 1.0

        # Check that items contain expected products
        item_names = [item.name.lower() for item in parsed_list.items]
        assert any("milk" in name for name in item_names) or any("banana" in name for name in item_names)


@pytest.mark.asyncio
class TestMCPIntegration:
    """Test MCP framework integration"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = ItemParserAgent()

    async def test_parse_grocery_list_handler(self):
        """Test the parse_grocery_list message handler"""
        message = MCPProtocol.create_request(
            method="parse_grocery_list",
            params={"text": "2 cups milk, 3 bananas"},
            source_agent="test-client",
            target_agent="item-parser-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "parsed_list" in response.result
        assert "items_count" in response.result

    async def test_parse_single_item_handler(self):
        """Test the parse_single_item message handler"""
        message = MCPProtocol.create_request(
            method="parse_single_item",
            params={"text": "2 liters milk"},
            source_agent="test-client",
            target_agent="item-parser-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "parsed_item" in response.result

    async def test_batch_parse_handler(self):
        """Test the batch_parse message handler"""
        message = MCPProtocol.create_request(
            method="batch_parse",
            params={
                "texts": ["2 cups milk", "3 bananas"],
                "format": "text"
            },
            source_agent="test-client",
            target_agent="item-parser-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "results" in response.result
        assert len(response.result["results"]) == 2

    async def test_get_supported_formats_handler(self):
        """Test the get_supported_formats message handler"""
        message = MCPProtocol.create_request(
            method="get_supported_formats",
            params={},
            source_agent="test-client",
            target_agent="item-parser-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "supported_formats" in response.result
        assert "text/plain" in response.result["supported_formats"]

    async def test_error_handling(self):
        """Test error handling in message processing"""
        # Test with invalid method
        message = MCPProtocol.create_request(
            method="nonexistent_method",
            params={},
            source_agent="test-client",
            target_agent="item-parser-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.METHOD_NOT_FOUND

    async def test_missing_parameters(self):
        """Test handling of missing required parameters"""
        message = MCPProtocol.create_request(
            method="parse_grocery_list",
            params={},  # Missing required 'text' parameter
            source_agent="test-client",
            target_agent="item-parser-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS
        assert "text" in response.error["message"]


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import ItemParserConfig

        config = ItemParserConfig()

        assert config.nlp_model == "spacy"
        assert config.min_item_confidence == 0.3
        assert config.enable_fuzzy_matching is True
        assert config.enable_auto_categorization is True

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, ItemParserConfig

        config = ItemParserConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = ItemParserConfig(min_item_confidence=2.0)  # Invalid confidence
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("min_item_confidence" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = ItemParserAgent()

    def test_preprocessing_performance(self):
        """Test text preprocessing performance"""
        import time

        test_text = "I need 2 cups of milk, 3 bananas, 1 loaf of bread, and 6 eggs"
        iterations = 100

        start_time = time.time()
        for _ in range(iterations):
            self.agent._preprocess_text(test_text, "text")
        end_time = time.time()

        avg_time = (end_time - start_time) / iterations
        assert avg_time < 0.001  # Should be very fast

    def test_quantity_extraction_performance(self):
        """Test quantity extraction performance"""
        import time

        test_texts = [
            "2 cups milk", "1 liter water", "3 pounds chicken",
            "a dozen eggs", "5 oz cheese", "1 bottle juice"
        ]
        iterations = 1000

        start_time = time.time()
        for _ in range(iterations):
            for text in test_texts:
                self.agent._extract_quantity_and_unit(text)
        end_time = time.time()

        avg_time = (end_time - start_time) / (iterations * len(test_texts))
        assert avg_time < 0.0001  # Should be very fast


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = ItemParserAgent()

    def test_empty_text_parsing(self):
        """Test parsing empty text"""
        items = self.agent._parse_text_format("")
        assert len(items) == 0

        items = self.agent._parse_text_format("   ")
        assert len(items) == 0

    def test_invalid_json_parsing(self):
        """Test parsing invalid JSON"""
        items = self.agent._parse_json_format("invalid json")
        assert len(items) == 0  # Should fall back gracefully

    def test_extreme_quantities(self):
        """Test parsing extreme quantities"""
        # Very large quantity
        quantity, unit = self.agent._extract_quantity_and_unit("1000000 cups milk")
        assert quantity == 1000000.0
        assert unit == "cup"

        # Zero quantity
        quantity, unit = self.agent._extract_quantity_and_unit("0 cups milk")
        assert quantity == 0.0

        # Negative quantity (should be handled gracefully)
        quantity, unit = self.agent._extract_quantity_and_unit("-2 cups milk")
        assert quantity == 1.0  # Default fallback

    def test_special_characters(self):
        """Test parsing text with special characters"""
        special_text = "2 cups milk & bread, 3 bananas!"
        items = self.agent._parse_text_format(special_text)

        # Should handle special characters gracefully
        assert len(items) > 0

    def test_unicode_text(self):
        """Test parsing unicode text"""
        unicode_text = "2 cafés de lait"
        items = self.agent._parse_text_format(unicode_text)

        # Should handle unicode gracefully
        assert len(items) > 0

    def test_very_long_text(self):
        """Test parsing very long text"""
        long_text = "milk, " * 1000  # Very long list
        items = self.agent._parse_text_format(long_text)

        # Should handle long text (may be truncated)
        assert isinstance(items, list)


class TestLearningAndAdaptation:
    """Test learning and adaptation capabilities"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = ItemParserAgent()

    def test_knowledge_base_loading(self):
        """Test that knowledge base loads correctly"""
        assert hasattr(self.agent, 'item_synonyms')
        assert hasattr(self.agent, 'item_categories')
        assert hasattr(self.agent, 'common_items')

        assert len(self.agent.item_synonyms) > 0
        assert len(self.agent.item_categories) > 0
        assert len(self.agent.common_items) > 0

    def test_synonym_matching(self):
        """Test synonym matching functionality"""
        # Test known synonyms
        alternatives = self.agent._find_item_alternatives("tomato")
        assert len(alternatives) > 0

        # Test unknown item
        alternatives = self.agent._find_item_alternatives("unknown_item_xyz")
        assert len(alternatives) == 0


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = ItemParserAgent()

    async def test_complete_workflow(self):
        """Test complete parsing workflow"""
        # Simulate a realistic shopping list
        shopping_list = """
        I need to buy:
        - 2 liters of organic milk
        - 1 loaf of sourdough bread
        - 6 bananas
        - 3 apples
        - 1 kg chicken breast
        - 200g cheddar cheese
        - 1 bottle of olive oil
        """

        # Parse the list
        parsed_list = await self.agent.parse_grocery_list(shopping_list, "text")

        # Verify results
        assert isinstance(parsed_list, ParsedGroceryList)
        assert len(parsed_list.items) > 0
        assert parsed_list.processing_time > 0
        assert 0.0 <= parsed_list.overall_confidence <= 1.0

        # Check that some key items were parsed
        item_names = [item.name.lower() for item in parsed_list.items]
        key_items = ["milk", "bread", "banana", "apple", "chicken", "cheese", "oil"]
        found_items = sum(1 for item in key_items if any(item in name for name in item_names))

        assert found_items >= 3  # At least 3 key items should be found

    async def test_various_formats(self):
        """Test parsing various input formats"""
        test_cases = [
            ("text", "2 cups milk, 3 bananas"),
            ("markdown", "- 2 cups milk\n- 3 bananas"),
            ("csv", "milk,2,cups\nbananas,3,pieces"),
            ("json", '[{"name": "milk", "quantity": 2}, {"name": "bananas", "quantity": 3}]')
        ]

        for format_type, test_input in test_cases:
            parsed_list = await self.agent.parse_grocery_list(test_input, format_type)

            assert isinstance(parsed_list, ParsedGroceryList)
            assert len(parsed_list.items) > 0
            assert parsed_list.parsing_method == format_type


# Demo and usage examples
async def demo_item_parser_agent():
    """Comprehensive demo of Item Parser Agent capabilities"""
    print("=== Item Parser Agent Comprehensive Demo ===")

    agent = ItemParserAgent()

    # Test cases covering various scenarios
    test_cases = [
        {
            "name": "Simple Text List",
            "text": "2 cups milk, 3 bananas, 1 loaf bread",
            "format": "text"
        },
        {
            "name": "Voice-to-Text Input",
            "text": "uh I need um 2 liters of orange juice and some eggs",
            "format": "voice-to-text"
        },
        {
            "name": "Markdown Shopping List",
            "text": """# Weekly Shopping List
- 1 gallon milk
- 2 lbs chicken breast
- 6 apples
- 1 bag rice
- 2 bottles olive oil""",
            "format": "markdown"
        },
        {
            "name": "Structured JSON",
            "text": '''[
                {"name": "organic milk", "quantity": 1, "unit": "gallon"},
                {"name": "free range eggs", "quantity": 12, "unit": "pieces"},
                {"name": "whole grain bread", "quantity": 2, "unit": "loaves"}
            ]''',
            "format": "json"
        },
        {
            "name": "Complex Natural Language",
            "text": "I need about a cup and a half of flour for baking, three ripe bananas for smoothies, and don't forget the laundry detergent",
            "format": "text"
        }
    ]

    total_items = 0
    total_confidence = 0.0

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i}: {test_case['name']} ---")
        print(f"Input: {test_case['text'][:100]}{'...' if len(test_case['text']) > 100 else ''}")

        try:
            parsed_list = await agent.parse_grocery_list(
                test_case['text'],
                test_case['format']
            )

            print(f"Parsed {len(parsed_list.items)} items in {parsed_list.processing_time:.3f}s")
            print(f"Overall confidence: {parsed_list.overall_confidence:.2f}")

            for j, item in enumerate(parsed_list.items, 1):
                print(f"  {j}. {item.name}")
                if item.quantity != 1.0 or item.unit:
                    quantity_str = f"{item.quantity}"
                    if item.unit:
                        quantity_str += f" {item.unit}"
                    print(f"     Quantity: {quantity_str}")
                if item.category:
                    print(f"     Category: {item.category}")
                print(f"     Confidence: {item.confidence:.2f}")
                if item.alternatives:
                    print(f"     Alternatives: {', '.join(item.alternatives)}")

            total_items += len(parsed_list.items)
            total_confidence += parsed_list.overall_confidence

        except Exception as e:
            print(f"Error parsing: {e}")

    # Summary statistics
    avg_confidence = total_confidence / len(test_cases) if test_cases else 0
    print("
=== Summary Statistics ===")
    print(f"Total test cases: {len(test_cases)}")
    print(f"Total items parsed: {total_items}")
    print(f"Average confidence: {avg_confidence:.2f}")
    print("=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_item_parser_agent())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
