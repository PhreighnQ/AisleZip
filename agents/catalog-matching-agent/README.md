# Catalog Matching Agent for GroceryOptima

The Catalog Matching Agent is an intelligent product matching service that performs advanced fuzzy matching and cross-store product catalog integration. It uses multiple algorithms to find equivalent products across different retailers, enabling accurate price comparison, availability checking, and shopping optimization.

## 🚀 Features

- **Multi-Algorithm Matching**: Fuzzy ratio, token sort, semantic embedding, and hybrid approaches
- **Cross-Store Integration**: Unified product catalog across Walmart, Target, Safeway, Whole Foods, Costco
- **Intelligent Fuzzy Matching**: Handles misspellings, synonyms, and variations
- **Confidence Scoring**: Provides match confidence levels and reasoning
- **Product Normalization**: Standardizes product names, sizes, and attributes
- **Real-Time Performance**: Sub-second matching for most queries
- **Batch Processing**: Efficient handling of multiple product searches
- **Learning & Adaptation**: Improves accuracy through user feedback
- **Caching**: Intelligent caching for performance optimization

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Matching Algorithms](#matching-algorithms)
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
- Optional: spaCy for semantic matching

### Installation

```bash
# Navigate to the Catalog Matching Agent directory
cd agents/catalog-matching-agent

# Install dependencies
pip install -r ../mcp-framework/requirements.txt

# Optional: Install spaCy for advanced semantic matching
pip install spacy
python -m spacy download en_core_web_sm
```

## 🚀 Quick Start

### Basic Usage

```python
from agents.catalog_matching_agent import CatalogMatchingAgent, CatalogMatchRequest

# Create the agent
agent = CatalogMatchingAgent()

# Match a single product
request = CatalogMatchRequest(
    items=["organic whole milk"],
    target_stores=["walmart", "target", "whole_foods"],
    max_results=3,
    min_confidence=0.3
)

response = await agent.match_products(request)

# Display results
for match in response.matches:
    if match.matched_product:
        product = match.matched_product
        print(f"{product.name} at {product.store}: ${product.price}")
        print(f"Confidence: {match.confidence:.2f} ({match.confidence_level})")
```

### MCP Integration

```python
from agents.mcp_framework import create_redis_agent

# Create agent with Redis transport
agent, transport = create_redis_agent("catalog-matching", capabilities=["matching", "catalog"])

# Start the agent
await agent.start(transport)

# Agent is now ready to receive MCP messages
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Query Input   │ -> │  Normalization   │ -> │  Algorithm      │
│                 │    │                  │    │  Selection      │
│ • Product Name  │    │ • Remove Prefix  │    │ • Fuzzy Match   │
│ • Store Filters │    │ • Clean Text     │    │ • Semantic      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Catalog Search │    │   Score & Rank   │    │  Confidence     │
│                 │    │                  │    │  Assessment     │
│ • Index Lookup  │    │ • Algorithm      │    │ • Thresholds    │
│ • Store Filter  │    │  Weights         │    │ • Reasoning     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │   Result Format    │
                    │                    │
                    │ • Matched Product  │
                    │ • Confidence Score │
                    │ • Alternative      │
                    │ • Reasoning        │
                    └────────────────────┘
```

### Data Flow

1. **Input Reception**: Receive product queries from various sources
2. **Normalization**: Clean and standardize product names
3. **Algorithm Selection**: Choose appropriate matching algorithm
4. **Catalog Search**: Search across store catalogs using indexes
5. **Scoring & Ranking**: Apply matching algorithms and rank results
6. **Confidence Assessment**: Evaluate match quality and assign confidence
7. **Result Formatting**: Structure results with alternatives and reasoning

## 🎯 Matching Algorithms

### Available Algorithms

#### 1. Fuzzy Ratio (`fuzzy_ratio`)
- **Description**: Simple Levenshtein distance-based matching
- **Best For**: Exact typos and minor spelling errors
- **Example**: "milck" → "milk" (high confidence)

#### 2. Fuzzy Partial (`fuzzy_partial`)
- **Description**: Partial string matching for abbreviations
- **Best For**: Shortened names and partial matches
- **Example**: "org milk" → "organic milk" (medium confidence)

#### 3. Fuzzy Token Sort (`fuzzy_token_sort`)
- **Description**: Token-based matching with reordering
- **Best For**: Misordered words and synonyms
- **Example**: "milk organic whole" → "organic whole milk" (high confidence)

#### 4. Fuzzy Token Set (`fuzzy_token_set`)
- **Description**: Set intersection matching for keywords
- **Best For**: Extra words and noise filtering
- **Example**: "fresh organic whole milk gallon" → "organic whole milk" (high confidence)

#### 5. Hybrid (`hybrid`)
- **Description**: Weighted combination of multiple algorithms
- **Best For**: Complex matching scenarios with high accuracy
- **Example**: Best overall performance across all use cases

#### 6. Exact Match (`exact_match`)
- **Description**: Exact string matching only
- **Best For**: Known product names and validation
- **Example**: "Great Value Whole Milk" → exact match only

### Algorithm Selection

```python
from agents.catalog_matching_agent import MatchingAlgorithm

# Choose algorithm based on use case
algorithms = {
    "typos_and_errors": MatchingAlgorithm.FUZZY_RATIO,
    "partial_names": MatchingAlgorithm.FUZZY_PARTIAL,
    "reordered_words": MatchingAlgorithm.FUZZY_TOKEN_SORT,
    "extra_noise": MatchingAlgorithm.FUZZY_TOKEN_SET,
    "best_accuracy": MatchingAlgorithm.HYBRID,
    "validation": MatchingAlgorithm.EXACT_MATCH
}
```

## 🔧 API Reference

### Core Classes

#### CatalogMatchRequest
```python
@dataclass
class CatalogMatchRequest:
    items: List[str]                          # Product names to match
    target_stores: List[str] = []            # Stores to search (empty = all)
    algorithm: MatchingAlgorithm = HYBRID    # Matching algorithm
    min_confidence: float = 0.3              # Minimum confidence threshold
    max_results: int = 5                     # Maximum results per item
    include_alternatives: bool = True        # Include alternative matches
    normalize_products: bool = True          # Normalize product names
    use_cache: bool = True                   # Use caching
```

#### CatalogMatchResponse
```python
@dataclass
class CatalogMatchResponse:
    matches: List[MatchResult] = []          # Matching results
    total_processed: int = 0                 # Items processed
    total_matched: int = 0                   # Items with matches
    average_confidence: float = 0.0          # Average confidence score
    processing_time: float = 0.0             # Processing time in seconds
    algorithm_used: MatchingAlgorithm = HYBRID
    cache_hit_rate: float = 0.0              # Cache performance
    metadata: Dict[str, Any] = {}            # Additional data
```

#### MatchResult
```python
@dataclass
class MatchResult:
    query_product: str                       # Original query
    matched_product: Optional[Product] = None
    confidence: float = 0.0                  # Confidence score (0.0-1.0)
    confidence_level: MatchConfidence = NO_MATCH
    match_score: float = 0.0                 # Raw algorithm score
    algorithm_used: MatchingAlgorithm = FUZZY_RATIO
    match_reason: str = ""                   # Human-readable explanation
    alternative_matches: List = []           # Alternative matches
    metadata: Dict[str, Any] = {}            # Additional data
```

### MCP Message Handlers

#### `match_products`
Find matches for multiple products across stores.

```json
{
  "method": "match_products",
  "params": {
    "items": ["organic milk", "whole wheat bread"],
    "target_stores": ["walmart", "target"],
    "algorithm": "hybrid",
    "max_results": 3,
    "min_confidence": 0.3
  }
}
```

#### `find_product`
Find a single product match.

```json
{
  "method": "find_product",
  "params": {
    "query": "cheddar cheese",
    "store": "walmart"
  }
}
```

#### `batch_match`
Process multiple products efficiently.

```json
{
  "method": "batch_match",
  "params": {
    "items": ["milk", "eggs", "bread"],
    "stores": ["walmart", "target"]
  }
}
```

#### `get_catalog_info`
Get information about store catalogs.

```json
{
  "method": "get_catalog_info",
  "params": {
    "store": "walmart",
    "category": "dairy"
  }
}
```

## ⚙️ Configuration

### Environment Variables

```bash
# Matching Configuration
export CATALOG_MATCHING_DEFAULT_ALGORITHM="hybrid"
export CATALOG_MATCHING_FUZZY_MIN_TOKEN=3
export CATALOG_MATCHING_FUZZY_MAX_CANDIDATES=100

# Performance Configuration
export CATALOG_MATCHING_CACHING="true"
export CATALOG_MATCHING_CACHE_TTL=3600
export CATALOG_MATCHING_BATCH_SIZE=50
export CATALOG_MATCHING_MAX_CONCURRENT=10

# Learning Configuration
export CATALOG_MATCHING_LEARNING="true"
export CATALOG_MATCHING_USER_FEEDBACK="true"

# Logging Configuration
export CATALOG_MATCHING_LOG_LEVEL="INFO"
export CATALOG_MATCHING_METRICS="true"
```

### Configuration File

```python
from agents.catalog_matching_agent.config import CatalogMatchingConfig

config = CatalogMatchingConfig(
    matching=MatchingConfig(
        default_algorithm=MatchingAlgorithm.HYBRID,
        confidence_thresholds={
            MatchConfidence.EXACT: 0.95,
            MatchConfidence.HIGH: 0.80,
            MatchConfidence.MEDIUM: 0.60,
            MatchConfidence.LOW: 0.30
        }
    ),
    performance=PerformanceConfig(
        enable_caching=True,
        batch_size=100,
        cache_ttl=7200
    )
)
```

## 📊 Performance

### Benchmarks

- **Single Product Match**: < 10ms (cached), < 50ms (uncached)
- **Batch Matching (10 items)**: < 100ms
- **Cross-Store Search**: < 200ms for 5 stores
- **Index Building**: ~2 seconds for 10,000 products
- **Memory Usage**: ~100MB with full catalogs loaded

### Optimization Features

- **Intelligent Caching**: LRU cache with TTL for frequent queries
- **Search Indexing**: Inverted index for fast product lookup
- **Batch Processing**: Vectorized operations for multiple queries
- **Algorithm Selection**: Automatic algorithm selection based on query type
- **Connection Pooling**: Reused connections for external services

## 💡 Examples

### Basic Product Matching

```python
agent = CatalogMatchingAgent()

# Find organic milk across all stores
request = CatalogMatchRequest(
    items=["organic whole milk"],
    target_stores=["walmart", "target", "whole_foods", "costco"],
    algorithm=MatchingAlgorithm.HYBRID,
    max_results=5,
    min_confidence=0.4
)

response = await agent.match_products(request)

for match in response.matches:
    if match.matched_product:
        product = match.matched_product
        print(f"Found: {product.name}")
        print(f"Store: {product.store}, Price: ${product.price}")
        print(f"Confidence: {match.confidence:.2f}")
        print(f"Reason: {match.match_reason}")
```

### Fuzzy Matching Examples

```python
# Handle common misspellings
misspellings = ["milck", "bred", "chesse", "chiken"]

for misspelling in misspellings:
    request = CatalogMatchRequest(
        items=[misspelling],
        algorithm=MatchingAlgorithm.FUZZY_RATIO,
        max_results=1,
        min_confidence=0.3
    )

    response = await agent.match_products(request)
    if response.matches and response.matches[0].matched_product:
        print(f"{misspelling} -> {response.matches[0].matched_product.name}")
```

### Cross-Store Price Comparison

```python
# Compare prices across stores
product = "organic bananas"

request = CatalogMatchRequest(
    items=[product],
    target_stores=["walmart", "target", "whole_foods", "safeway"],
    algorithm=MatchingAlgorithm.HYBRID,
    max_results=10,
    min_confidence=0.5
)

response = await agent.match_products(request)

# Group by store and find best prices
store_prices = {}
for match in response.matches:
    if match.matched_product and match.matched_product.price:
        store = match.matched_product.store
        price = match.matched_product.price
        store_prices[store] = price

# Find best deal
best_store = min(store_prices, key=store_prices.get)
print(f"Best price: ${store_prices[best_store]} at {best_store}")
```

### Batch Processing

```python
# Process shopping list
shopping_list = [
    "whole milk", "cheddar cheese", "chicken breast",
    "white bread", "large eggs", "bananas", "orange juice"
]

request = CatalogMatchRequest(
    items=shopping_list,
    algorithm=MatchingAlgorithm.HYBRID,
    max_results=2,  # Best 2 matches per item
    min_confidence=0.4
)

response = await agent.match_products(request)

print(f"Processed {response.total_processed} items")
print(f"Matched {response.total_matched} items")
print(f"Average confidence: {response.average_confidence:.2f}")

for match in response.matches:
    if match.matched_product:
        product = match.matched_product
        print(f"✓ {match.query_product} -> {product.name} (${product.price})")
    else:
        print(f"✗ {match.query_product} -> No match found")
```

### Catalog Exploration

```python
# Explore available catalogs
catalog_info = await agent.get_catalog_info("walmart")
print(f"Walmart catalog: {catalog_info['total_products']} products")

# Get products by category
dairy_products = await agent.get_catalog_info("walmart", "dairy")
print(f"Dairy products: {dairy_products['total_products']}")

# Show sample products
for product in dairy_products['sample_products'][:5]:
    print(f"- {product['name']}: ${product['price']}")
```

## 🎯 Best Practices

### Query Optimization

1. **Use Specific Terms**: "organic whole milk" instead of "milk"
2. **Include Brand**: "Great Value whole milk" for exact matches
3. **Specify Size**: "1 gallon whole milk" for precise matching
4. **Avoid Noise**: Remove unnecessary words like "buy", "get", "need"

### Algorithm Selection

```python
# Choose algorithm based on scenario
scenarios = {
    "exact_product_name": MatchingAlgorithm.EXACT_MATCH,
    "user_typo": MatchingAlgorithm.FUZZY_RATIO,
    "partial_name": MatchingAlgorithm.FUZZY_PARTIAL,
    "reordered_words": MatchingAlgorithm.FUZZY_TOKEN_SORT,
    "extra_words": MatchingAlgorithm.FUZZY_TOKEN_SET,
    "best_overall": MatchingAlgorithm.HYBRID
}
```

### Confidence Thresholds

```python
# Set appropriate confidence levels
confidence_levels = {
    "strict_matching": 0.8,    # High precision, lower recall
    "balanced": 0.6,           # Good balance
    "loose_matching": 0.3,     # High recall, lower precision
    "very_loose": 0.1          # Maximum recall
}
```

### Error Handling

```python
try:
    response = await agent.match_products(request)

    if response.total_matched == 0:
        print("No products found - try different spelling or stores")

    for match in response.matches:
        if match.confidence < 0.5:
            print(f"Low confidence match for {match.query_product}")
            if match.alternative_matches:
                print(f"Suggestions: {[alt.name for alt in match.alternative_matches]}")

except Exception as e:
    print(f"Matching failed: {e}")
    # Fallback to simpler algorithm or manual matching
```

### Performance Optimization

```python
# Use caching for repeated queries
request = CatalogMatchRequest(
    items=["milk", "bread", "eggs"],
    use_cache=True  # Enable caching
)

# Batch similar queries together
if len(queries) > 1:
    response = await agent.batch_match(queries)
else:
    response = await agent.find_product(queries[0])

# Use appropriate result limits
request = CatalogMatchRequest(
    items=large_list,
    max_results=3,  # Limit to top 3 matches per item
    min_confidence=0.5  # Higher threshold for better performance
)
```

## 🔍 Troubleshooting

### Common Issues

**No Matches Found**
```python
# Check query quality
if response.total_matched == 0:
    # Try different algorithm
    request.algorithm = MatchingAlgorithm.FUZZY_RATIO
    request.min_confidence = 0.1

    response = await agent.match_products(request)
```

**Low Confidence Scores**
```python
# Check if product exists in catalogs
catalog_info = await agent.get_catalog_info("")
print(f"Available stores: {catalog_info['available_stores']}")

# Try more specific query
specific_query = f"{brand} {product_name} {size}"
```

**Performance Issues**
```python
# Monitor processing time
if response.processing_time > 1.0:
    print(f"Slow matching: {response.processing_time}s")

    # Reduce result count or increase confidence threshold
    request.max_results = 1
    request.min_confidence = 0.7
```

**Memory Issues**
```python
# Check cache size
if len(agent.match_cache) > 10000:
    agent.match_cache.clear()  # Clear cache if too large

# Use batch processing for large lists
if len(items) > 100:
    # Split into smaller batches
    batch_size = 50
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        response = await agent.match_products(batch)
```

### Debugging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
agent.logger.setLevel(logging.DEBUG)

# Check catalog loading
print(f"Stores loaded: {list(agent.store_catalogs.keys())}")
for store, products in agent.store_catalogs.items():
    print(f"{store}: {len(products)} products")

# Test normalization
test_product = "Great Value Organic Whole Milk"
normalized = agent._normalize_product_name(test_product)
print(f"Original: {test_product}")
print(f"Normalized: {normalized}")

# Check algorithm performance
query = "organic milk"
for algorithm in MatchingAlgorithm:
    try:
        request = CatalogMatchRequest(items=[query], algorithm=algorithm)
        response = await agent.match_products(request)
        print(f"{algorithm.value}: {len(response.matches)} matches")
    except Exception as e:
        print(f"{algorithm.value}: Error - {e}")
```

### Testing

```bash
# Run unit tests
python -m pytest agents/catalog-matching-agent/test_catalog_matching.py -v

# Run performance tests
python -m pytest agents/catalog-matching-agent/test_catalog_matching.py::TestPerformance -v

# Run integration tests
python -m pytest agents/catalog-matching-agent/test_catalog_matching.py::TestEndToEnd -v
```

## 📈 Metrics and Monitoring

### Performance Metrics

The agent automatically tracks:

- **MatchSuccess**: Successful product matches
- **MatchFailure**: Failed product matches
- **ProcessingTime**: Average matching time
- **ConfidenceScore**: Distribution of confidence scores
- **AlgorithmUsage**: Usage of different matching algorithms
- **CacheHitRate**: Cache effectiveness

### CloudWatch Integration

```python
# Metrics are sent to CloudWatch automatically
aws cloudwatch get-metric-statistics \
  --namespace "GroceryOptima/CatalogMatching" \
  --metric-name "MatchSuccess" \
  --start-time "2024-01-01T00:00:00Z" \
  --end-time "2024-01-02T00:00:00Z" \
  --period 3600 \
  --statistics Sum
```

### Health Checks

```python
# Check agent health
status = await agent.get_status()
print(f"Agent healthy: {status['running']}")
print(f"Catalogs loaded: {status.get('catalogs_loaded', 0)}")
print(f"Search index size: {status.get('index_size', 0)}")
```

## 🔄 Integration Patterns

### With Other Agents

```python
# Coordinate with Price Availability Agent
price_request = await agent.send_request(
    target_agent="price-availability-agent",
    method="get_prices",
    params={"products": matched_products}
)

# Use with Routing & Cost Agent
routing_request = await agent.send_request(
    target_agent="routing-cost-agent",
    method="optimize_route",
    params={
        "items": matched_products,
        "stores": available_stores,
        "user_location": user_coords
    }
)
```

### Web API Integration

```python
# FastAPI endpoint
@app.post("/match-products")
async def match_products_endpoint(request: dict):
    items = request.get("items", [])
    stores = request.get("stores", [])

    match_request = CatalogMatchRequest(
        items=items,
        target_stores=stores,
        algorithm=MatchingAlgorithm.HYBRID
    )

    response = await agent.match_products(match_request)

    return {
        "matches": [
            {
                "query": match.query_product,
                "product": {
                    "name": match.matched_product.name,
                    "store": match.matched_product.store,
                    "price": match.matched_product.price
                } if match.matched_product else None,
                "confidence": match.confidence
            }
            for match in response.matches
        ],
        "processing_time": response.processing_time
    }
```

### Mobile App Integration

```javascript
// JavaScript client
async function findProduct(query, stores = []) {
    const response = await fetch('/api/match-products', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            items: [query],
            stores: stores
        })
    });

    const result = await response.json();
    return result.matches[0];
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

*Catalog Matching Agent v1.0.0 - Intelligent product matching across store catalogs for the modern shopper.*
