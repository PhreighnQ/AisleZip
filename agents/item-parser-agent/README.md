# Item Parser Agent for GroceryOptima

The Item Parser Agent is an advanced NLP-powered service that intelligently parses grocery lists from natural language text. It can handle various input formats, extract structured data with high confidence, and learn from user corrections to improve accuracy over time.

## 🚀 Features

- **Natural Language Processing**: Advanced text parsing with context understanding
- **Multi-Format Support**: Handles text, JSON, CSV, Markdown, and voice-to-text
- **Quantity Recognition**: Extracts quantities and units (cups, pounds, liters, etc.)
- **Item Categorization**: Automatically categorizes items (dairy, produce, meat, etc.)
- **Confidence Scoring**: Provides confidence levels for all parsing results
- **Fuzzy Matching**: Suggests corrections for misspelled or similar items
- **Learning Capability**: Improves accuracy through user feedback
- **Batch Processing**: Handles multiple lists efficiently
- **Real-time Performance**: Sub-second processing for most inputs

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Supported Formats](#supported-formats)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Performance](#performance)
- [Examples](#examples)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- MCP Framework (already installed)
- spaCy (optional, for advanced NLP)

### Installation

```bash
# Navigate to the Item Parser Agent directory
cd agents/item-parser-agent

# Install dependencies
pip install -r ../mcp-framework/requirements.txt

# Optional: Install spaCy for advanced NLP
pip install spacy
python -m spacy download en_core_web_sm
```

## 🚀 Quick Start

### Basic Usage

```python
from agents.item_parser_agent import ItemParserAgent

# Create the agent
agent = ItemParserAgent()

# Parse a simple grocery list
grocery_list = "I need 2 cups of milk, 3 bananas, and 1 loaf of bread"
parsed_list = await agent.parse_grocery_list(grocery_list, "text")

print(f"Parsed {len(parsed_list.items)} items:")
for item in parsed_list.items:
    print(f"- {item.name}: {item.quantity} {item.unit or 'units'}")
```

### MCP Integration

```python
from agents.mcp_framework import MCPTransport, create_redis_agent

# Create agent with Redis transport
agent, transport = create_redis_agent("item-parser", capabilities=["parsing", "nlp"])

# Start the agent
await agent.start(transport)

# Agent is now ready to receive MCP messages
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Text Input    │ -> │  Preprocessing   │ -> │  NLP Analysis   │
│                 │    │                  │    │                 │
│ • Raw Text      │    │ • Normalization  │    │ • Tokenization  │
│ • Format Type   │    │ • Cleaning       │    │ • Entity Recog  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Item Parser   │    │  Quantity/Unit   │    │  Categorizer    │
│                 │    │  Extraction      │    │                 │
│ • Regex Rules   │    │ • Number Words   │    │ • Keyword Match │
│ • Pattern Match │    │ • Unit Mapping   │    │ • Learning      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │  Confidence Score  │
                    │                    │
                    │ • Rule-Based       │
                    │ • Statistical      │
                    │ • User Feedback    │
                    └────────────────────┘
```

### Data Flow

1. **Input Reception**: Receive text from various sources
2. **Preprocessing**: Normalize and clean the text
3. **Tokenization**: Break text into processable units
4. **Entity Recognition**: Identify items, quantities, and units
5. **Parsing**: Apply rules and patterns to extract structured data
6. **Enhancement**: Add categories, alternatives, and metadata
7. **Validation**: Apply confidence scoring and validation rules
8. **Output**: Return structured ParsedGroceryList

## 📝 Supported Formats

### Plain Text
```
"I need 2 cups milk, 3 bananas, and a loaf of bread"
```

### Voice-to-Text
```
"uh I need um 2 liters of orange juice and some eggs"
```

### Markdown
```markdown
# Weekly Shopping List
- 2 cups milk
- 3 bananas
- 1 loaf bread
- 6 apples
```

### CSV
```csv
item,quantity,unit
milk,2,liters
bread,1,loaf
eggs,12,pieces
```

### JSON
```json
[
  {"name": "milk", "quantity": 2, "unit": "liters"},
  {"name": "bread", "quantity": 1, "unit": "loaf"},
  {"name": "eggs", "quantity": 12, "unit": "pieces"}
]
```

## 🔧 API Reference

### Core Methods

#### `parse_grocery_list(text, format_type, options)`

Parse a complete grocery list from text.

**Parameters:**
- `text` (str): The grocery list text
- `format_type` (str): Input format ("text", "json", "csv", "markdown", "voice-to-text")
- `options` (dict): Additional parsing options

**Returns:**
- `ParsedGroceryList`: Structured parsing results

#### `parse_single_item(text, context)`

Parse a single item from text.

**Parameters:**
- `text` (str): Item description text
- `context` (dict): Additional context information

**Returns:**
- `ParsedItem`: Structured item data

### MCP Message Handlers

#### `parse_grocery_list`
```json
{
  "method": "parse_grocery_list",
  "params": {
    "text": "2 cups milk, 3 bananas",
    "format": "text",
    "options": {
      "fuzzy_matching": true,
      "auto_categorize": true
    }
  }
}
```

#### `parse_single_item`
```json
{
  "method": "parse_single_item",
  "params": {
    "text": "2 liters organic milk",
    "context": {"store": "walmart"}
  }
}
```

#### `batch_parse`
```json
{
  "method": "batch_parse",
  "params": {
    "texts": ["2 cups milk", "3 bananas", "1 bread"],
    "format": "text"
  }
}
```

#### `validate_parsing`
```json
{
  "method": "validate_parsing",
  "params": {
    "parsed_list": {...},
    "corrections": [
      {"original": "milck", "corrected": "milk"}
    ]
  }
}
```

### Data Structures

#### ParsedItem
```python
@dataclass
class ParsedItem:
    name: str                    # Item name
    quantity: float = 1.0        # Quantity (default 1.0)
    unit: str = None            # Unit (cups, lbs, etc.)
    category: str = None        # Category (dairy, produce, etc.)
    confidence: float = 1.0     # Confidence score (0.0-1.0)
    original_text: str = ""     # Original text
    notes: str = None           # Additional notes
    alternatives: List[str] = [] # Alternative names
    metadata: Dict = {}         # Additional metadata
```

#### ParsedGroceryList
```python
@dataclass
class ParsedGroceryList:
    items: List[ParsedItem]     # List of parsed items
    original_text: str = ""     # Original input text
    parsing_method: str = ""    # Parsing method used
    overall_confidence: float = 1.0  # Overall confidence
    processing_time: float = 0.0     # Processing time in seconds
    timestamp: str = None       # Processing timestamp
    metadata: Dict = {}         # Additional metadata
```

## ⚙️ Configuration

### Environment Variables

```bash
# NLP Configuration
export ITEM_PARSER_NLP_MODEL="spacy"
export ITEM_PARSER_SPACY_MODEL="en_core_web_sm"
export ITEM_PARSER_USE_GPU="false"

# Parsing Configuration
export ITEM_PARSER_MIN_CONFIDENCE="0.3"
export ITEM_PARSER_MAX_ITEMS="100"
export ITEM_PARSER_FUZZY_MATCHING="true"
export ITEM_PARSER_AUTO_CATEGORIZE="true"
export ITEM_PARSER_LEARNING="true"

# Performance Configuration
export ITEM_PARSER_MAX_TIME="30.0"
export ITEM_PARSER_BATCH_SIZE="10"
export ITEM_PARSER_CACHE_TTL="3600"
export ITEM_PARSER_CACHING="true"

# External Services
export ITEM_PARSER_EXTERNAL_NLP="false"
export ITEM_PARSER_EXTERNAL_ENDPOINT=""
export ITEM_PARSER_EXTERNAL_API_KEY=""
```

### Configuration File

```python
from agents.item_parser_agent.config import ItemParserConfig

config = ItemParserConfig(
    nlp_model="spacy",
    min_item_confidence=0.3,
    enable_fuzzy_matching=True,
    enable_auto_categorization=True,
    max_processing_time=30.0
)
```

## 📊 Performance

### Benchmarks

- **Simple Lists** (1-5 items): < 50ms
- **Complex Lists** (10-20 items): < 200ms
- **Large Lists** (50+ items): < 500ms
- **Batch Processing**: Up to 100 lists/second
- **Memory Usage**: ~50MB base, ~10MB per active list

### Optimization Features

- **Caching**: Frequently parsed items cached for 1 hour
- **Batch Processing**: Multiple lists processed together
- **Lazy Loading**: Knowledge base loaded on-demand
- **Connection Pooling**: Reused database connections
- **Async Processing**: Non-blocking I/O operations

## 💡 Examples

### Basic Parsing

```python
agent = ItemParserAgent()

# Simple text parsing
result = await agent.parse_grocery_list(
    "2 cups milk, 3 bananas, 1 bread",
    "text"
)

for item in result.items:
    print(f"{item.name}: {item.quantity} {item.unit}")
    # Output: milk: 2.0 cups, bananas: 3.0 None, bread: 1.0 None
```

### Advanced Features

```python
# With options
result = await agent.parse_grocery_list(
    "I need some milck and bred",  # Misspelled words
    "text",
    options={
        "fuzzy_matching": True,
        "auto_categorize": True,
        "confidence_threshold": 0.5
    }
)

# Results include corrections and categories
for item in result.items:
    print(f"{item.name} ({item.category}) - confidence: {item.confidence}")
    if item.alternatives:
        print(f"  Alternatives: {item.alternatives}")
```

### Voice-to-Text Handling

```python
# Handle voice-to-text artifacts
voice_input = "uh I need um 2 liters of orange juice and some eggs please"
result = await agent.parse_grocery_list(voice_input, "voice-to-text")

# Agent handles "uh", "um" artifacts automatically
```

### Batch Processing

```python
# Parse multiple lists at once
lists = [
    "2 cups milk, 3 bananas",
    "1 chicken, 2 lbs potatoes",
    "6 apples, 1 yogurt"
]

results = await agent.batch_parse(lists, "text")
for i, result in enumerate(results):
    print(f"List {i+1}: {len(result.items)} items")
```

### Learning from Corrections

```python
# User provides correction
await agent.learn_from_correction(
    original_text="I need milck",
    corrected_item={
        "name": "milk",
        "quantity": 1,
        "unit": "gallon",
        "category": "dairy"
    },
    correction_type="spelling"
)

# Agent improves future parsing
```

## 🎯 Best Practices

### Input Preparation

1. **Clean Text**: Remove excessive punctuation and formatting
2. **Consistent Units**: Use standard unit names (cups, not c.)
3. **Clear Quantities**: Specify quantities clearly (2 vs. two)
4. **Item Separation**: Use commas or line breaks between items

### Error Handling

```python
try:
    result = await agent.parse_grocery_list(text, format_type)
    if result.overall_confidence < 0.5:
        print("Low confidence parsing - consider manual review")
except Exception as e:
    print(f"Parsing failed: {e}")
    # Fallback to manual processing
```

### Performance Optimization

```python
# Use batch processing for multiple lists
if len(lists) > 1:
    results = await agent.batch_parse(lists, "text")
else:
    result = await agent.parse_grocery_list(lists[0], "text")

# Cache frequently used items
agent.enable_caching = True
agent.cache_ttl = 3600  # 1 hour
```

### Confidence Scoring

```python
# Check confidence before using results
for item in result.items:
    if item.confidence < 0.7:
        print(f"Low confidence for {item.name}: {item.confidence}")
        if item.alternatives:
            print(f"Suggestions: {item.alternatives}")
```

## 🔍 Troubleshooting

### Common Issues

**Low Confidence Scores**
```python
# Check input quality
if result.overall_confidence < 0.5:
    # Try different format or preprocessing
    result = await agent.parse_grocery_list(clean_text, "text")
```

**Parsing Errors**
```python
try:
    result = await agent.parse_grocery_list(text, format_type)
except ValueError as e:
    print(f"Invalid input format: {e}")
    # Validate input before parsing
```

**Performance Issues**
```python
# Monitor processing time
if result.processing_time > 1.0:
    print(f"Slow parsing: {result.processing_time}s")
    # Consider optimizing input or using batch processing
```

**Memory Issues**
```python
# Limit large inputs
if len(text) > 10000:
    # Split into smaller chunks
    chunks = [text[i:i+5000] for i in range(0, len(text), 5000)]
    results = []
    for chunk in chunks:
        result = await agent.parse_grocery_list(chunk, "text")
        results.extend(result.items)
```

### Debugging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
agent.logger.setLevel(logging.DEBUG)

# Check preprocessing
clean_text = agent._preprocess_text(text, format_type)
print(f"Cleaned text: {clean_text}")

# Test individual components
quantity, unit = agent._extract_quantity_and_unit(text)
item_name = agent._extract_item_name(text, quantity, unit)
category = agent._categorize_item(item_name)
```

### Testing

```bash
# Run unit tests
python -m pytest agents/item-parser-agent/test_item_parser.py -v

# Run performance tests
python -m pytest agents/item-parser-agent/test_item_parser.py::TestPerformance -v

# Run integration tests
python -m pytest agents/item-parser-agent/test_item_parser.py::TestEndToEnd -v
```

## 📈 Metrics and Monitoring

### Performance Metrics

```python
# Get agent metrics
status = await agent.get_status()
print(f"Items parsed: {status.get('items_parsed', 0)}")
print(f"Average confidence: {status.get('avg_confidence', 0)}")
print(f"Processing time: {status.get('avg_processing_time', 0)}")
```

### CloudWatch Integration

The agent automatically sends metrics to CloudWatch:

- **ParsingSuccess**: Count of successful parsing operations
- **ParsingErrors**: Count of parsing errors
- **ProcessingTime**: Average processing time
- **ConfidenceScore**: Average confidence scores
- **ItemsPerList**: Average items per list

## 🔄 Integration Patterns

### With Other Agents

```python
# Coordinate with Catalog Matching Agent
catalog_result = await agent.send_request(
    target_agent="catalog-matching-agent",
    method="match_items",
    params={"items": parsed_list.items}
)

# Use with Price Availability Agent
price_result = await agent.send_request(
    target_agent="price-availability-agent",
    method="get_prices",
    params={"items": parsed_list.items, "store": "walmart"}
)
```

### Web Integration

```python
# REST API endpoint
@app.post("/parse-grocery-list")
async def parse_endpoint(request):
    data = await request.json()
    text = data.get("text", "")
    format_type = data.get("format", "text")

    result = await agent.parse_grocery_list(text, format_type)

    return {
        "items": [item.__dict__ for item in result.items],
        "confidence": result.overall_confidence,
        "processing_time": result.processing_time
    }
```

### Mobile App Integration

```javascript
// JavaScript client
async function parseGroceryList(text) {
    const response = await fetch('/api/parse-grocery-list', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            text: text,
            format: 'voice-to-text'
        })
    });

    const result = await response.json();
    return result;
}
```

## 🤝 Contributing

1. Follow the existing code style and patterns
2. Add comprehensive tests for new features
3. Update documentation for API changes
4. Ensure backward compatibility
5. Test performance impact of changes

## 📄 License

This component is part of the GroceryOptima system and follows the same license terms.

## 📞 Support

For support and questions:
- Check the troubleshooting guide
- Review the test examples
- Create an issue with detailed reproduction steps
- Contact the GroceryOptima development team

---

*Item Parser Agent v1.0.0 - Advanced NLP-powered grocery list parsing for the modern shopper.*
