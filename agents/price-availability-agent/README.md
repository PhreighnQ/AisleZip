# Price & Availability Agent for GroceryOptima

The Price & Availability Agent is a high-performance service that fetches real-time pricing and availability data from multiple store APIs. It handles rate limiting, caching, error recovery, and provides intelligent fallback mechanisms for reliable data retrieval in the GroceryOptima system.

## 🚀 Features

- **Real-Time API Integration**: Connects to Walmart, Target, Safeway, Whole Foods, Costco, and other store APIs
- **Intelligent Caching**: LRU cache with configurable TTL for performance optimization
- **Rate Limiting**: Advanced rate limiting with queuing and backoff strategies
- **Error Recovery**: Circuit breaker pattern with automatic fallback to cached data
- **Batch Processing**: Efficient handling of multiple product queries
- **Availability Tracking**: Real-time stock levels and delivery options
- **Price History**: Tracking price changes over time (coming soon)
- **Multi-Store Support**: Unified interface across different retailers
- **Mock API Support**: Development and testing with realistic mock data

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Supported Stores](#supported-stores)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Performance](#performance)
- [Examples](#examples)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- aiohttp (for async HTTP requests)
- MCP Framework (already installed)
- Optional: Redis (for advanced caching)

### Installation

```bash
# Navigate to the Price & Availability Agent directory
cd agents/price-availability-agent

# Install dependencies
pip install -r ../mcp-framework/requirements.txt
pip install aiohttp redis

# For production deployment
pip install -r requirements-production.txt
```

## 🚀 Quick Start

### Basic Usage

```python
from agents.price_availability_agent import PriceAvailabilityAgent

# Create the agent
agent = PriceAvailabilityAgent()

# Initialize with API clients
await agent.initialize()

# Get price for a single product
price_data = await agent.get_product_price("milk", "walmart")

if price_data and price_data.current_price:
    print(f"Milk at Walmart: ${price_data.current_price.amount}")
    print(f"Availability: {price_data.availability.status.value}")
```

### MCP Integration

```python
from agents.mcp_framework import create_redis_agent

# Create agent with Redis transport
agent, transport = create_redis_agent("price-availability", capabilities=["pricing", "availability"])

# Start the agent
await agent.start(transport)

# Agent is now ready to receive MCP messages
```

### Batch Price Checking

```python
from agents.price_availability_agent import PriceCheckRequest

# Check prices for multiple products
products = [
    {"id": "milk", "name": "Whole Milk"},
    {"id": "bread", "name": "White Bread"},
    {"id": "eggs", "name": "Large Eggs"}
]

request = PriceCheckRequest(products=products, stores=["walmart", "target"])
response = await agent.batch_price_check(request)

for result in response.results:
    if result.current_price:
        print(f"{result.product_name}: ${result.current_price.amount} at {result.store}")
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   API Request   │ -> │  Rate Limiter    │ -> │  Cache Check    │
│                 │    │                  │    │                 │
│ • Product ID    │    │ • Queue Mgmt     │    │ • TTL Validation│
│ • Store         │    │ • Backoff        │    │ • Hit/Miss      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   API Client    │    │  Error Handler   │    │  Data Parser    │
│                 │    │                  │    │                 │
│ • HTTP Client   │    │ • Retry Logic    │    │ • JSON/XML      │
│ • Auth Headers  │    │ • Circuit Brk    │    │ • Normalization │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │   Result Cache     │
                    │                    │
                    │ • Store Results    │
                    │ • Metadata         │
                    │ • Expiration       │
                    └────────────────────┘
```

### Data Flow

1. **Request Reception**: Receive product queries from various sources
2. **Rate Limiting**: Check and enforce API rate limits with queuing
3. **Cache Lookup**: Check for cached data within TTL limits
4. **API Call**: Make HTTP requests to store APIs with proper authentication
5. **Error Handling**: Implement retry logic and fallback mechanisms
6. **Data Parsing**: Extract and normalize price/availability data
7. **Caching**: Store results for future requests
8. **Response**: Return structured data to requesting agents

## 🏪 Supported Stores

### Major Retailers

| Store | API Status | Rate Limit | Features |
|-------|------------|------------|----------|
| **Walmart** | ✅ Production | 100/min | Full catalog, real-time pricing |
| **Target** | ✅ Production | 50/min | Product details, availability |
| **Safeway** | ✅ Production | 30/min | Regional pricing, promotions |
| **Whole Foods** | ✅ Production | 20/min | Premium products, organic focus |
| **Costco** | ✅ Production | 25/min | Bulk pricing, membership deals |

### Regional & Specialty

- **Kroger**: Regional chains (Ralphs, Fred Meyer, etc.)
- **Publix**: Southeastern US focus
- **Amazon Fresh**: Fast delivery, Prime benefits
- **Instacart**: Aggregated pricing across stores

### API Features by Store

#### Walmart API
- Real-time pricing with sales and clearance
- Product availability and stock levels
- Store-specific pricing variations
- Product recommendations and alternatives

#### Target API
- Comprehensive product catalog
- Price matching and competitor data
- In-store availability and pickup
- Mobile app integration features

#### Safeway API
- Regional pricing variations
- Loyalty program discounts
- Just for U personalized pricing
- Digital coupons and promotions

## 🔧 API Reference

### Core Classes

#### PriceCheckRequest
```python
@dataclass
class PriceCheckRequest:
    products: List[Dict[str, Any]]          # Product identifiers
    stores: List[str] = []                  # Target stores (empty = all)
    include_history: bool = False           # Include price history
    include_availability: bool = True       # Include availability data
    max_age_seconds: int = 300              # Cache TTL (5 minutes)
    priority: str = "normal"                # Request priority
```

#### PriceCheckResponse
```python
@dataclass
class PriceCheckResponse:
    results: List[ProductPriceData] = []    # Price data results
    total_requested: int = 0                # Products requested
    total_found: int = 0                    # Products with data
    total_errors: int = 0                   # Failed requests
    processing_time: float = 0.0            # Processing time
    cache_hit_rate: float = 0.0             # Cache effectiveness
    api_calls_made: int = 0                 # External API calls
```

#### ProductPriceData
```python
@dataclass
class ProductPriceData:
    product_id: str                         # Product identifier
    store: str                              # Store name
    store_product_id: Optional[str] = None  # Store-specific ID
    product_name: str = ""                  # Product name
    current_price: Optional[PriceInfo] = None
    availability: Optional[AvailabilityInfo] = None
    price_history: List[PriceInfo] = []     # Price over time
    last_updated: Optional[str] = None      # Last update timestamp
    data_source: str = ""                   # API source
    confidence_score: float = 1.0           # Data confidence
```

### MCP Message Handlers

#### `get_prices`
Fetch prices for multiple products across stores.

```json
{
  "method": "get_prices",
  "params": {
    "products": [
      {"id": "milk", "name": "Whole Milk"},
      {"id": "bread", "name": "White Bread"}
    ],
    "stores": ["walmart", "target"],
    "max_age_seconds": 300
  }
}
```

#### `get_product_price`
Get price for a single product from a specific store.

```json
{
  "method": "get_product_price",
  "params": {
    "product_id": "milk",
    "store": "walmart",
    "use_cache": true
  }
}
```

#### `batch_price_check`
Process multiple products efficiently.

```json
{
  "method": "batch_price_check",
  "params": {
    "products": [
      {"id": "milk"},
      {"id": "eggs", "store": "target"}
    ],
    "stores": ["walmart", "target"]
  }
}
```

#### `check_availability`
Check product availability across stores.

```json
{
  "method": "check_availability",
  "params": {
    "product_id": "chicken_breast",
    "stores": ["walmart", "target", "safeway"]
  }
}
```

#### `compare_prices`
Find best prices across stores.

```json
{
  "method": "compare_prices",
  "params": {
    "product_id": "organic_bananas",
    "stores": ["walmart", "whole_foods", "target"]
  }
}
```

## ⚙️ Configuration

### Environment Variables

```bash
# API Configuration
export PRICE_AVAILABILITY_WALMART_API_KEY="your-walmart-key"
export PRICE_AVAILABILITY_TARGET_API_KEY="your-target-key"
export PRICE_AVAILABILITY_SAFEWAY_API_KEY="your-safeway-key"

# Performance Settings
export PRICE_AVAILABILITY_MAX_CONCURRENT=20
export PRICE_AVAILABILITY_BATCH_SIZE=50
export PRICE_AVAILABILITY_REQUEST_TIMEOUT=30

# Caching Configuration
export PRICE_AVAILABILITY_CACHING="true"
export PRICE_AVAILABILITY_CACHE_TTL=300
export PRICE_AVAILABILITY_CACHE_SIZE=10000

# Rate Limiting
export PRICE_AVAILABILITY_GLOBAL_RATE_LIMIT=1000
export PRICE_AVAILABILITY_ENABLE_QUEUEING="true"

# Error Handling
export PRICE_AVAILABILITY_RETRY_ENABLED="true"
export PRICE_AVAILABILITY_MAX_RETRIES=3
export PRICE_AVAILABILITY_FALLBACK_TO_CACHE="true"

# Monitoring
export PRICE_AVAILABILITY_METRICS="true"
export PRICE_AVAILABILITY_LOG_LEVEL="INFO"
```

### Configuration File

```python
from agents.price_availability_agent.config import PriceAvailabilityConfig

config = PriceAvailabilityConfig(
    rate_limiting=RateLimitConfig(
        global_rate_limit_per_minute=1000,
        per_store_rate_limit_per_minute=100,
        enable_queueing=True
    ),
    caching=CacheConfig(
        enabled=True,
        max_size=10000,
        default_ttl_seconds=300,
        strategy=CacheStrategy.TTL
    ),
    performance=PerformanceConfig(
        max_concurrent_requests=20,
        batch_size=50,
        request_timeout_seconds=30
    )
)
```

### API Configuration

```python
# Configure store APIs
config.api_configs["walmart"] = APIConfig(
    store_name="walmart",
    base_url="https://api.walmart.com/v3",
    api_key="your-walmart-key",
    rate_limit_per_minute=100
)

config.api_configs["target"] = APIConfig(
    store_name="target",
    base_url="https://api.target.com/v3",
    api_key="your-target-key",
    rate_limit_per_minute=50
)
```

## 📊 Performance

### Benchmarks

- **Single Product**: < 100ms (cached), < 500ms (API call)
- **Batch (10 products)**: < 200ms (cached), < 2s (API calls)
- **Cross-Store (5 stores)**: < 500ms (mixed cache), < 5s (all API)
- **Rate Limiting**: Handles 1000+ requests/minute
- **Cache Hit Rate**: 70-90% for repeated queries
- **Memory Usage**: ~150MB with full cache loaded

### Optimization Features

- **Intelligent Caching**: TTL-based with automatic cleanup
- **Connection Pooling**: Reused HTTP connections
- **Batch Processing**: Vectorized API calls
- **Async Operations**: Non-blocking I/O throughout
- **Circuit Breaker**: Automatic failure detection
- **Load Balancing**: Distribute requests across API endpoints

## 💡 Examples

### Basic Price Checking

```python
agent = PriceAvailabilityAgent()
await agent.initialize()

# Get current price
price_data = await agent.get_product_price("milk", "walmart")

if price_data and price_data.current_price:
    print(f"Milk: ${price_data.current_price.amount}")
    print(f"Store: {price_data.store}")
    print(f"Last Updated: {price_data.last_updated}")

# Check availability
if price_data.availability:
    print(f"Status: {price_data.availability.status.value}")
    print(f"Quantity: {price_data.availability.quantity_available}")
```

### Cross-Store Comparison

```python
# Compare prices across stores
stores = ["walmart", "target", "safeway", "whole_foods"]
product = "organic_bananas"

all_prices = await agent.get_prices_across_stores(product, stores)

# Find best deal
best_price = min(
    (p for p in all_prices if p.current_price),
    key=lambda p: p.current_price.amount
)

print(f"Best price: ${best_price.current_price.amount} at {best_price.store}")

# Show all prices
for price_data in all_prices:
    if price_data.current_price:
        print(f"  {price_data.store}: ${price_data.current_price.amount}")
```

### Batch Processing

```python
# Process shopping list
grocery_list = [
    {"id": "milk", "name": "Whole Milk"},
    {"id": "bread", "name": "White Bread"},
    {"id": "eggs", "name": "Large Eggs"},
    {"id": "cheese", "name": "Cheddar Cheese"},
    {"id": "bananas", "name": "Bananas"}
]

request = PriceCheckRequest(
    products=grocery_list,
    stores=["walmart", "target"],
    max_age_seconds=300  # 5 minute cache
)

response = await agent.batch_price_check(request)

print(f"Processed {response.total_requested} items")
print(f"Found prices for {response.total_found} items")
print(f"Processing time: {response.processing_time:.3f}s")
print(f"API calls made: {response.api_calls_made}")

for result in response.results:
    if result.current_price:
        print(f"✓ {result.product_name}: ${result.current_price.amount} at {result.store}")
    else:
        print(f"✗ {result.product_name}: Price unavailable")
```

### Advanced Features

```python
# With availability checking
price_data = await agent.get_product_price("chicken_breast", "walmart")

if price_data.availability:
    if price_data.availability.status == AvailabilityStatus.IN_STOCK:
        print(f"In stock: {price_data.availability.quantity_available} available")
    else:
        print(f"Status: {price_data.availability.status.value}")

    if price_data.availability.delivery_available:
        print(f"Delivery: Available ({price_data.availability.estimated_delivery})")

    if price_data.availability.pickup_available:
        print("Pickup: Available")
```

### Error Handling

```python
try:
    price_data = await agent.get_product_price("milk", "walmart")
    if price_data and price_data.current_price:
        print(f"Price: ${price_data.current_price.amount}")
    else:
        print("Price data unavailable")
except Exception as e:
    print(f"Error fetching price: {e}")
    # Agent will automatically retry or use cached data
```

## 🎯 Best Practices

### API Usage

1. **Cache Effectively**: Use appropriate TTL values for your use case
2. **Batch Requests**: Process multiple products together when possible
3. **Handle Rate Limits**: Respect API limits and use queuing when needed
4. **Fallback Strategy**: Always have fallback mechanisms for API failures
5. **Monitor Performance**: Track response times and error rates

### Configuration

```python
# Production configuration
config = PriceAvailabilityConfig(
    rate_limiting=RateLimitConfig(
        global_rate_limit_per_minute=1000,
        enable_queueing=True,
        adaptive_rate_limiting=True
    ),
    caching=CacheConfig(
        enabled=True,
        default_ttl_seconds=300,
        max_size=10000
    ),
    error_handling=ErrorHandlingConfig(
        retry_enabled=True,
        max_retry_attempts=3,
        fallback_to_cache=True
    )
)
```

### Error Handling

```python
# Implement comprehensive error handling
async def safe_price_check(agent, product_id, store):
    try:
        price_data = await agent.get_product_price(product_id, store)

        if price_data and price_data.current_price:
            return price_data.current_price.amount
        else:
            # Try alternative stores
            alternative_stores = ["walmart", "target", "safeway"]
            for alt_store in alternative_stores:
                if alt_store != store:
                    alt_price = await agent.get_product_price(product_id, alt_store)
                    if alt_price and alt_price.current_price:
                        return alt_price.current_price.amount

            return None

    except Exception as e:
        logger.error(f"Price check failed for {product_id}: {e}")
        return None
```

### Performance Optimization

```python
# Use batch processing for multiple items
if len(product_list) > 1:
    request = PriceCheckRequest(products=product_list)
    response = await agent.batch_price_check(request)
else:
    price_data = await agent.get_product_price(product_list[0]["id"], "walmart")

# Implement caching strategies
request = PriceCheckRequest(
    products=products,
    max_age_seconds=600  # 10 minutes for less volatile prices
)

# Monitor cache effectiveness
response = await agent.batch_price_check(request)
print(f"Cache hit rate: {response.cache_hit_rate:.2%}")
```

### Monitoring

```python
# Track performance metrics
response = await agent.batch_price_check(request)
print(f"Processing time: {response.processing_time:.3f}s")
print(f"API calls made: {response.api_calls_made}")
print(f"Cache effectiveness: {response.cache_hit_rate:.2%}")

# Monitor error rates
if response.total_errors > 0:
    print(f"Errors: {response.total_errors}/{response.total_requested}")
    for error in response.errors:
        print(f"  {error['product_id']}: {error['error']}")
```

## 🔍 Troubleshooting

### Common Issues

**Rate Limit Exceeded**
```python
# Check rate limiter status
# Reduce request frequency or increase rate limits
config.rate_limiting.global_rate_limit_per_minute = 2000
```

**API Authentication Failed**
```python
# Verify API keys
export PRICE_AVAILABILITY_WALMART_API_KEY="your-valid-key"

# Check API key permissions
# Ensure keys have read access to product data
```

**Cache Misses Too High**
```python
# Adjust cache TTL
config.caching.default_ttl_seconds = 600  # 10 minutes

# Increase cache size
config.caching.max_size = 50000

# Check cache cleanup frequency
config.caching.cleanup_interval_seconds = 300
```

**Slow Response Times**
```python
# Check network connectivity
# Verify API endpoints are accessible

# Monitor concurrent requests
config.performance.max_concurrent_requests = 10

# Check for rate limiting delays
config.rate_limiting.enable_queueing = True
```

### Debugging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
agent.logger.setLevel(logging.DEBUG)

# Monitor API calls
config.monitoring.log_requests = True
config.monitoring.log_responses = True

# Check cache performance
cache_stats = {
    "total_entries": len(agent.cache),
    "cache_size": config.caching.max_size,
    "hit_rate": "calculate from recent requests"
}

# Monitor rate limiter
print(f"Rate limiter queue: {len(agent.rate_limiter.call_times)}")
```

### Testing

```bash
# Run unit tests
python -m pytest agents/price-availability-agent/test_price_availability.py -v

# Run performance tests
python -m pytest agents/price-availability-agent/test_price_availability.py::TestPerformance -v

# Run integration tests
python -m pytest agents/price-availability-agent/test_price_availability.py::TestEndToEnd -v
```

### Health Checks

```python
# Check agent health
status = await agent.get_status()
print(f"Agent running: {status['running']}")
print(f"API clients: {status.get('api_clients_count', 0)}")
print(f"Cache size: {status.get('cache_size', 0)}")

# Check API client health
for store, client in agent.api_clients.items():
    if hasattr(client, 'session') and client.session:
        print(f"{store}: Connected")
    else:
        print(f"{store}: Disconnected")
```

## 📈 Metrics and Monitoring

### Performance Metrics

The agent automatically tracks:

- **API Calls**: Total calls, success rate, error rate
- **Response Times**: Average, P95, P99 percentiles
- **Cache Performance**: Hit rate, miss rate, eviction rate
- **Rate Limiting**: Queue depth, throttling events
- **Error Rates**: By error type and store
- **Data Freshness**: Age of cached data, refresh rates

### CloudWatch Integration

```python
# Metrics are sent to CloudWatch automatically
aws cloudwatch get-metric-statistics \
  --namespace "GroceryOptima/PriceAvailability" \
  --metric-name "PriceCheckSuccess" \
  --start-time "2024-01-01T00:00:00Z" \
  --end-time "2024-01-02T00:00:00Z" \
  --period 3600 \
  --statistics Sum
```

### Custom Metrics

```python
# Track business metrics
agent.metrics_collector.record_metric(
    "PriceComparisonCompleted",
    1.0,
    dimensions={"StoreCount": "5", "ProductCategory": "dairy"}
)

# Monitor price ranges
agent.metrics_collector.record_metric(
    "PriceRange",
    max_price - min_price,
    dimensions={"Product": "milk", "StoreCount": len(stores)}
)
```

## 🔄 Integration Patterns

### With Other Agents

```python
# Coordinate with Catalog Matching Agent
catalog_request = await agent.send_request(
    target_agent="catalog-matching-agent",
    method="find_product",
    params={"query": "organic milk", "store": "walmart"}
)

if catalog_request and catalog_request.result:
    catalog_data = catalog_request.result

    # Use catalog data for price checking
    price_request = await agent.send_request(
        target_agent="price-availability-agent",
        method="get_product_price",
        params={
            "product_id": catalog_data["product_id"],
            "store": "walmart"
        }
    )
```

### Web API Integration

```python
# FastAPI integration
@app.post("/check-prices")
async def check_prices_endpoint(request: dict):
    products = request.get("products", [])
    stores = request.get("stores", ["walmart", "target"])

    price_request = PriceCheckRequest(products=products, stores=stores)
    response = await agent.batch_price_check(price_request)

    return {
        "prices": [
            {
                "product": result.product_name,
                "store": result.store,
                "price": result.current_price.amount if result.current_price else None,
                "availability": result.availability.status.value if result.availability else None
            }
            for result in response.results
        ],
        "processing_time": response.processing_time,
        "cache_hit_rate": response.cache_hit_rate
    }
```

### Real-Time Updates

```python
# Subscribe to price updates
subscription = await agent.send_request(
    target_agent="price-availability-agent",
    method="subscribe_price_updates",
    params={
        "product_id": "milk",
        "stores": ["walmart"],
        "callback_url": "https://your-app.com/price-update"
    }
)

# Receive real-time notifications
# Agent will send notifications when prices change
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

*Price & Availability Agent v1.0.0 - Real-time pricing intelligence for modern grocery shopping.*
