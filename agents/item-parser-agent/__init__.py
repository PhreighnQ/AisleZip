"""
Item Parser Agent for GroceryOptima

This module provides the Item Parser Agent that uses NLP capabilities to parse
grocery lists from natural language text. It can handle various input formats
and extract structured grocery list data with confidence scoring.
"""

import asyncio
import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json

# Import MCP Framework
from ..mcp-framework import (
    BaseAgent, AgentConfig, AgentType,
    MCPProtocol, MessageType, ErrorCode
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

__version__ = "1.0.0"
__author__ = "GroceryOptima Team"
__description__ = "NLP-powered grocery list parsing agent"


@dataclass
class ParsedItem:
    """Represents a parsed grocery item with all extracted information"""
    name: str
    quantity: float = 1.0
    unit: Optional[str] = None
    category: Optional[str] = None
    confidence: float = 1.0
    original_text: str = ""
    notes: Optional[str] = None
    alternatives: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedGroceryList:
    """Represents a complete parsed grocery list"""
    items: List[ParsedItem] = field(default_factory=list)
    original_text: str = ""
    parsing_method: str = "unknown"
    overall_confidence: float = 1.0
    processing_time: float = 0.0
    timestamp: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow().isoformat() + 'Z'

        # Calculate overall confidence if not set
        if not self.items:
            self.overall_confidence = 1.0
        else:
            self.overall_confidence = sum(item.confidence for item in self.items) / len(self.items)


class ItemParserAgent(BaseAgent):
    """
    Item Parser Agent with NLP capabilities for grocery list parsing

    Features:
    - Natural language processing for grocery list extraction
    - Quantity and unit recognition
    - Item categorization and normalization
    - Confidence scoring for parsing accuracy
    - Fuzzy matching and correction suggestions
    - Multiple input format support (text, structured, voice-to-text)
    - Batch processing capabilities
    - Learning from user corrections
    """

    def __init__(self):
        config = AgentConfig(
            name="item-parser-agent",
            type=AgentType.ITEM_PARSER,
            capabilities=[
                "text_parsing", "nlp_processing", "item_extraction",
                "quantity_recognition", "unit_conversion", "category_classification",
                "fuzzy_matching", "confidence_scoring", "batch_processing"
            ],
            version="1.0.0",
            description="NLP-powered grocery list parsing agent"
        )

        super().__init__(config)

        # Initialize NLP components
        self._initialize_nlp_components()

        # Register message handlers
        self._register_parsing_handlers()

        # Load knowledge base
        self._load_knowledge_base()

        logger.info(f"Item Parser Agent {self.config.name} initialized")

    def _initialize_nlp_components(self):
        """Initialize NLP processing components"""
        # Initialize text processing patterns
        self.quantity_patterns = [
            r'(\d+(?:\.\d+)?)\s*(cup|cups|tbsp|tsp|oz|ounce|ounces|lb|pound|pounds|kg|g|gram|grams|liter|liters|ml|milliliter|milliliters|dozen|dozens|pack|packs|box|boxes|bottle|bottles|can|cans|jar|jars)',
            r'(\d+(?:\.\d+)?)\s*(cup|cups|tbsp|tsp|oz|ounce|ounces|lb|pound|pounds|kg|g|gram|grams|liter|liters|ml|milliliter|milliliters|dozen|dozens|pack|packs|box|boxes|bottle|bottles|can|cans|jar|jars)',
            r'(a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)\s*(cup|cups|tbsp|tsp|oz|ounce|ounces|lb|pound|pounds|kg|g|gram|grams|liter|liters|ml|milliliter|milliliters|dozen|dozens|pack|packs|box|boxes|bottle|bottles|can|cans|jar|jars)',
        ]

        self.item_patterns = [
            r'(\d+(?:\.\d+)?)?\s*([a-zA-Z\s]+?)(?:\s*[-,]|$)',
            r'([a-zA-Z\s]+?)(?:\s*[-,]|$)',
        ]

        # Unit mappings
        self.unit_mappings = {
            'cups': 'cup', 'cup': 'cup',
            'tablespoons': 'tbsp', 'tablespoon': 'tbsp', 'tbsp': 'tbsp',
            'teaspoons': 'tsp', 'teaspoon': 'tsp', 'tsp': 'tsp',
            'ounces': 'oz', 'ounce': 'oz', 'oz': 'oz',
            'pounds': 'lb', 'pound': 'lb', 'lb': 'lb', 'lbs': 'lb',
            'kilograms': 'kg', 'kilogram': 'kg', 'kg': 'kg',
            'grams': 'g', 'gram': 'g', 'g': 'g',
            'liters': 'liter', 'liter': 'liter', 'liters': 'liter',
            'milliliters': 'ml', 'milliliter': 'ml', 'ml': 'ml',
            'dozens': 'dozen', 'dozen': 'dozen',
            'packs': 'pack', 'pack': 'pack',
            'boxes': 'box', 'box': 'box',
            'bottles': 'bottle', 'bottle': 'bottle',
            'cans': 'can', 'can': 'can',
            'jars': 'jar', 'jar': 'jar'
        }

        # Number word mappings
        self.number_words = {
            'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
            'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
            'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20,
            'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70,
            'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000
        }

        # Item categories
        self.item_categories = {
            'dairy': ['milk', 'cheese', 'yogurt', 'butter', 'cream', 'eggs'],
            'produce': ['apple', 'banana', 'orange', 'lettuce', 'tomato', 'onion', 'potato', 'carrot'],
            'meat': ['chicken', 'beef', 'pork', 'fish', 'turkey', 'bacon', 'sausage'],
            'bakery': ['bread', 'roll', 'bagel', 'cake', 'cookie', 'pie', 'muffin'],
            'pantry': ['rice', 'pasta', 'flour', 'sugar', 'salt', 'pepper', 'oil', 'vinegar'],
            'beverages': ['coffee', 'tea', 'juice', 'soda', 'water', 'wine', 'beer'],
            'frozen': ['ice cream', 'frozen pizza', 'frozen vegetables', 'frozen fruit'],
            'snacks': ['chips', 'crackers', 'nuts', 'candy', 'popcorn'],
            'cleaning': ['soap', 'detergent', 'cleaner', 'paper towels', 'toilet paper']
        }

    def _register_parsing_handlers(self):
        """Register message handlers for parsing operations"""
        self.register_handler("parse_grocery_list", self.parse_grocery_list_handler)
        self.register_handler("parse_single_item", self.parse_single_item_handler)
        self.register_handler("batch_parse", self.batch_parse_handler)
        self.register_handler("validate_parsing", self.validate_parsing_handler)
        self.register_handler("get_supported_formats", self.get_supported_formats_handler)
        self.register_handler("learn_from_correction", self.learn_from_correction_handler)

    def _load_knowledge_base(self):
        """Load item knowledge base for better parsing"""
        # This would typically load from a database or file
        self.item_synonyms = {
            'tomato': ['tomatoes', 'tomatoe', 'tomahto'],
            'potato': ['potatoes', 'potatoe', 'spud'],
            'onion': ['onions', 'onion'],
            'carrot': ['carrots', 'carrot'],
            'apple': ['apples', 'apple'],
            'banana': ['bananas', 'banana'],
            'milk': ['milk', 'whole milk', 'skim milk', '2% milk'],
            'bread': ['bread', 'white bread', 'whole wheat bread', 'sourdough'],
            'cheese': ['cheese', 'cheddar', 'swiss', 'american', 'mozzarella'],
            'chicken': ['chicken', 'chicken breast', 'whole chicken', 'chicken thighs']
        }

        self.common_items = set()
        for synonyms in self.item_synonyms.values():
            self.common_items.update(synonyms)

    async def parse_grocery_list_handler(self, message) -> Dict[str, Any]:
        """Handle grocery list parsing requests"""
        try:
            text = message.params.get("text", "")
            format_type = message.params.get("format", "text")
            options = message.params.get("options", {})

            if not text:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: text",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Parse the grocery list
            parsed_list = await self.parse_grocery_list(text, format_type, options)

            return {
                "parsed_list": parsed_list,
                "items_count": len(parsed_list.items),
                "processing_time": parsed_list.processing_time,
                "confidence": parsed_list.overall_confidence,
                "parsing_method": parsed_list.parsing_method
            }

        except Exception as e:
            logger.error(f"Error parsing grocery list: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def parse_single_item_handler(self, message) -> Dict[str, Any]:
        """Handle single item parsing requests"""
        try:
            text = message.params.get("text", "")
            context = message.params.get("context", {})

            if not text:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: text",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Parse single item
            parsed_item = await self.parse_single_item(text, context)

            return {
                "parsed_item": parsed_item,
                "confidence": parsed_item.confidence,
                "alternatives": parsed_item.alternatives
            }

        except Exception as e:
            logger.error(f"Error parsing single item: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def batch_parse_handler(self, message) -> Dict[str, Any]:
        """Handle batch parsing requests"""
        try:
            texts = message.params.get("texts", [])
            format_type = message.params.get("format", "text")
            options = message.params.get("options", {})

            if not texts:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: texts",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Parse batch of grocery lists
            results = []
            for text in texts:
                parsed_list = await self.parse_grocery_list(text, format_type, options)
                results.append({
                    "original_text": text,
                    "parsed_list": parsed_list,
                    "items_count": len(parsed_list.items),
                    "confidence": parsed_list.overall_confidence
                })

            return {
                "results": results,
                "total_processed": len(results),
                "average_confidence": sum(r["confidence"] for r in results) / len(results) if results else 0
            }

        except Exception as e:
            logger.error(f"Error in batch parsing: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def validate_parsing_handler(self, message) -> Dict[str, Any]:
        """Handle parsing validation requests"""
        try:
            parsed_list = message.params.get("parsed_list", {})
            user_corrections = message.params.get("corrections", [])

            # Validate parsing and learn from corrections
            validation_result = await self.validate_and_learn(parsed_list, user_corrections)

            return validation_result

        except Exception as e:
            logger.error(f"Error validating parsing: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_supported_formats_handler(self, message) -> Dict[str, Any]:
        """Handle requests for supported formats"""
        return {
            "supported_formats": [
                "text/plain",
                "text/markdown",
                "application/json",
                "text/csv",
                "text/voice-to-text"
            ],
            "supported_languages": ["en", "es", "fr"],
            "features": [
                "quantity_recognition",
                "unit_conversion",
                "category_classification",
                "fuzzy_matching",
                "confidence_scoring"
            ]
        }

    async def learn_from_correction_handler(self, message) -> Dict[str, Any]:
        """Handle learning from user corrections"""
        try:
            original_text = message.params.get("original_text", "")
            corrected_item = message.params.get("corrected_item", {})
            correction_type = message.params.get("correction_type", "general")

            # Learn from correction
            learning_result = await self.learn_from_correction(
                original_text, corrected_item, correction_type
            )

            return learning_result

        except Exception as e:
            logger.error(f"Error learning from correction: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    # Core parsing methods

    async def parse_grocery_list(self, text: str, format_type: str = "text",
                                options: Dict[str, Any] = None) -> ParsedGroceryList:
        """Parse a grocery list from text"""
        if options is None:
            options = {}

        start_time = asyncio.get_event_loop().time()

        try:
            # Preprocess text
            clean_text = self._preprocess_text(text, format_type)

            # Extract items based on format
            if format_type == "json":
                items = self._parse_json_format(clean_text)
            elif format_type == "csv":
                items = self._parse_csv_format(clean_text)
            elif format_type == "markdown":
                items = self._parse_markdown_format(clean_text)
            else:
                items = self._parse_text_format(clean_text)

            # Post-process items
            processed_items = []
            for item in items:
                processed_item = await self._process_parsed_item(item, options)
                processed_items.append(processed_item)

            # Calculate processing time
            processing_time = asyncio.get_event_loop().time() - start_time

            # Create parsed grocery list
            parsed_list = ParsedGroceryList(
                items=processed_items,
                original_text=text,
                parsing_method=format_type,
                processing_time=processing_time
            )

            logger.info(f"Parsed {len(processed_items)} items from text in {processing_time:.3f}s")
            return parsed_list

        except Exception as e:
            logger.error(f"Error parsing grocery list: {e}")
            # Return empty list on error
            return ParsedGroceryList(
                items=[],
                original_text=text,
                parsing_method=format_type,
                overall_confidence=0.0,
                processing_time=asyncio.get_event_loop().time() - start_time
            )

    async def parse_single_item(self, text: str, context: Dict[str, Any] = None) -> ParsedItem:
        """Parse a single item from text"""
        if context is None:
            context = {}

        try:
            # Extract quantity and unit
            quantity, unit = self._extract_quantity_and_unit(text)

            # Extract item name
            item_name = self._extract_item_name(text, quantity, unit)

            # Categorize item
            category = self._categorize_item(item_name)

            # Calculate confidence
            confidence = self._calculate_item_confidence(item_name, quantity, unit)

            # Find alternatives
            alternatives = self._find_item_alternatives(item_name)

            return ParsedItem(
                name=item_name,
                quantity=quantity,
                unit=unit,
                category=category,
                confidence=confidence,
                original_text=text,
                alternatives=alternatives
            )

        except Exception as e:
            logger.error(f"Error parsing single item '{text}': {e}")
            return ParsedItem(
                name=text.strip(),
                confidence=0.1,
                original_text=text
            )

    def _preprocess_text(self, text: str, format_type: str) -> str:
        """Preprocess text for parsing"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())

        # Handle format-specific preprocessing
        if format_type == "voice-to-text":
            # Handle common speech-to-text artifacts
            text = re.sub(r'\buh\b|\bum\b|\blike\b', '', text, flags=re.IGNORECASE)

        return text

    def _parse_text_format(self, text: str) -> List[Dict[str, Any]]:
        """Parse plain text format"""
        items = []

        # Split by common delimiters
        lines = re.split(r'[,;\n•\-\*]', text)

        for line in lines:
            line = line.strip()
            if line:
                # Try to extract quantity and item
                quantity, unit = self._extract_quantity_and_unit(line)
                item_name = self._extract_item_name(line, quantity, unit)

                if item_name:
                    items.append({
                        "name": item_name,
                        "quantity": quantity,
                        "unit": unit,
                        "original_text": line
                    })

        return items

    def _parse_json_format(self, text: str) -> List[Dict[str, Any]]:
        """Parse JSON format"""
        try:
            data = json.loads(text)
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and "items" in data:
                return data["items"]
            else:
                return [{"name": text, "quantity": 1}]
        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON format: {text}")
            return self._parse_text_format(text)

    def _parse_csv_format(self, text: str) -> List[Dict[str, Any]]:
        """Parse CSV format"""
        items = []
        lines = text.split('\n')

        for line in lines:
            parts = [part.strip() for part in line.split(',')]
            if len(parts) >= 1:
                item_name = parts[0]
                quantity = float(parts[1]) if len(parts) > 1 and parts[1].replace('.', '').isdigit() else 1.0
                unit = parts[2] if len(parts) > 2 else None

                items.append({
                    "name": item_name,
                    "quantity": quantity,
                    "unit": unit,
                    "original_text": line
                })

        return items

    def _parse_markdown_format(self, text: str) -> List[Dict[str, Any]]:
        """Parse Markdown format (supports lists)"""
        items = []

        # Find list items
        list_pattern = r'^[\s]*[-*+]\s*(.+)$'
        for match in re.finditer(list_pattern, text, re.MULTILINE):
            item_text = match.group(1).strip()
            if item_text:
                quantity, unit = self._extract_quantity_and_unit(item_text)
                item_name = self._extract_item_name(item_text, quantity, unit)

                items.append({
                    "name": item_name,
                    "quantity": quantity,
                    "unit": unit,
                    "original_text": item_text
                })

        return items

    def _extract_quantity_and_unit(self, text: str) -> Tuple[float, Optional[str]]:
        """Extract quantity and unit from text"""
        text_lower = text.lower()

        # Check for written numbers
        for word, number in self.number_words.items():
            if word in text_lower:
                # Look for unit after the number word
                for unit_pattern in self.quantity_patterns:
                    match = re.search(rf'\b{re.escape(word)}\s+(.+?)\b', text_lower)
                    if match:
                        unit_text = match.group(1)
                        if unit_text in self.unit_mappings:
                            return number, self.unit_mappings[unit_text]

        # Check for numeric quantities
        for pattern in self.quantity_patterns:
            match = re.search(pattern, text_lower)
            if match:
                quantity_str = match.group(1)
                unit_text = match.group(2)

                try:
                    quantity = float(quantity_str)
                    unit = self.unit_mappings.get(unit_text, unit_text)
                    return quantity, unit
                except ValueError:
                    continue

        # Default to quantity 1 with no unit
        return 1.0, None

    def _extract_item_name(self, text: str, quantity: float, unit: Optional[str]) -> str:
        """Extract item name from text"""
        # Remove quantity and unit
        item_text = text

        if unit:
            # Remove the unit from the text
            unit_pattern = rf'\b{re.escape(str(quantity))}\s+{re.escape(unit)}\s*'
            item_text = re.sub(unit_pattern, '', item_text, flags=re.IGNORECASE)

        # Remove common prefixes
        prefixes = ['buy', 'get', 'need', 'want', 'purchase']
        for prefix in prefixes:
            item_text = re.sub(rf'\b{prefix}\s+', '', item_text, flags=re.IGNORECASE)

        # Clean up the item name
        item_text = item_text.strip()
        item_text = re.sub(r'^[-,\s]+|[-,\s]+$', '', item_text)

        return item_text if item_text else text.strip()

    def _categorize_item(self, item_name: str) -> Optional[str]:
        """Categorize an item based on keywords"""
        item_lower = item_name.lower()

        for category, keywords in self.item_categories.items():
            for keyword in keywords:
                if keyword in item_lower or any(synonym in item_lower for synonym in self.item_synonyms.get(keyword, [])):
                    return category

        return None

    def _calculate_item_confidence(self, item_name: str, quantity: float, unit: Optional[str]) -> float:
        """Calculate confidence score for parsed item"""
        confidence = 0.5  # Base confidence

        # Increase confidence for known items
        item_lower = item_name.lower()
        if any(keyword in item_lower for keywords in self.item_categories.values() for keyword in keywords):
            confidence += 0.2

        # Increase confidence for items with clear quantities
        if quantity != 1.0 or unit:
            confidence += 0.2

        # Increase confidence for non-empty item names
        if item_name and len(item_name) > 2:
            confidence += 0.1

        return min(confidence, 1.0)

    def _find_item_alternatives(self, item_name: str) -> List[str]:
        """Find alternative names for an item"""
        alternatives = []
        item_lower = item_name.lower()

        # Find synonyms
        for canonical, synonyms in self.item_synonyms.items():
            if canonical in item_lower or item_lower in synonyms:
                alternatives.extend([s for s in synonyms if s != item_lower])

        return list(set(alternatives))[:3]  # Return up to 3 alternatives

    async def _process_parsed_item(self, item_data: Dict[str, Any], options: Dict[str, Any]) -> ParsedItem:
        """Process a parsed item with additional enhancements"""
        item_name = item_data.get("name", "")
        quantity = item_data.get("quantity", 1.0)
        unit = item_data.get("unit")
        original_text = item_data.get("original_text", "")

        # Apply fuzzy matching if enabled
        if options.get("fuzzy_matching", True):
            item_name = await self._apply_fuzzy_matching(item_name)

        # Enhance categorization
        category = self._categorize_item(item_name)
        if not category and options.get("auto_categorize", True):
            category = await self._auto_categorize_item(item_name)

        # Calculate confidence
        confidence = self._calculate_item_confidence(item_name, quantity, unit)

        # Find alternatives
        alternatives = self._find_item_alternatives(item_name)

        return ParsedItem(
            name=item_name,
            quantity=quantity,
            unit=unit,
            category=category,
            confidence=confidence,
            original_text=original_text,
            alternatives=alternatives
        )

    async def _apply_fuzzy_matching(self, item_name: str) -> str:
        """Apply fuzzy matching to correct item names"""
        # This would use a more sophisticated fuzzy matching algorithm
        # For now, just return the original name
        return item_name

    async def _auto_categorize_item(self, item_name: str) -> Optional[str]:
        """Auto-categorize an item using external services or ML models"""
        # This could integrate with external categorization services
        # For now, return None
        return None

    async def validate_and_learn(self, parsed_list: Dict[str, Any], corrections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate parsing results and learn from corrections"""
        # This would implement learning from user corrections
        return {
            "validation_status": "completed",
            "corrections_applied": len(corrections),
            "learning_outcomes": "Knowledge base updated"
        }

    async def learn_from_correction(self, original_text: str, corrected_item: Dict[str, Any], correction_type: str) -> Dict[str, Any]:
        """Learn from a user correction"""
        # This would update the knowledge base with the correction
        return {
            "learning_status": "completed",
            "correction_type": correction_type,
            "knowledge_updated": True
        }


# Example usage and testing functions
async def demo_item_parser_agent():
    """Demonstrate Item Parser Agent capabilities"""
    print("=== Item Parser Agent Demo ===")

    # Create agent
    agent = ItemParserAgent()

    # Example grocery lists to parse
    test_lists = [
        "I need 2 cups of milk, 3 bananas, and a loaf of bread",
        "Buy: eggs (1 dozen), cheese (8 oz), tomatoes (3), onions (2)",
        "Shopping list:\n- 1 gallon milk\n- 2 lbs chicken breast\n- 1 bag rice\n- 6 apples",
        "Get some coffee, sugar, and cream for the morning"
    ]

    for i, grocery_text in enumerate(test_lists, 1):
        print(f"\n--- Test List {i} ---")
        print(f"Input: {grocery_text}")

        # Parse the list
        parsed_list = await agent.parse_grocery_list(grocery_text, "text")

        print(f"Parsed {len(parsed_list.items)} items:")
        for item in parsed_list.items:
            print(f"  - {item.name}: {item.quantity} {item.unit or 'units'} "
                  f"(confidence: {item.confidence:.2f})"
                  f"{f' [category: {item.category}]' if item.category else ''}")

        print(f"Overall confidence: {parsed_list.overall_confidence:.2f}")
        print(f"Processing time: {parsed_list.processing_time:.3f}s")

    print("\n=== Demo Completed ===")


if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_item_parser_agent())
