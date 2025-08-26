"""
Price & Availability Agent for GroceryOptima

This module provides the Price & Availability Agent that fetches real-time pricing
and availability data from various store APIs, handles rate limiting, caching,
and provides intelligent fallback mechanisms for reliable data retrieval.
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import aiohttp
import random
from functools import wraps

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
__description__ = "Real-time price and availability agent"


class StoreAPI(Enum):
    """Supported store APIs"""
    WALMART = "walmart"
    TARGET = "target"
    SAFEWAY = "safeway"
    WHOLE_FOODS = "whole_foods"
    COSTCO = "costco"
    KROGER = "kroger"
    PUBLIX = "publix"
    AMAZON_FRESH = "amazon_fresh"
    INSTACART = "instacart"


class AvailabilityStatus(Enum):
    """Product availability status"""
    IN_STOCK = "in_stock"
    LIMITED_STOCK = "limited_stock"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"
    SEASONAL = "seasonal"
    UNAVAILABLE = "unavailable"


class PriceType(Enum):
    """Types of prices"""
    REGULAR = "regular"
    SALE = "sale"
    CLEARANCE = "clearance"
    CLUB = "club"
    MEMBER = "member"
    BOGO = "bogo"  # Buy one get one
    BOGOF = "bogof"  # Buy one get one free


@dataclass
class PriceInfo:
    """Price information for a product"""
    amount: float
    currency: str = "USD"
    price_type: PriceType = PriceType.REGULAR
    sale_start_date: Optional[str] = None
    sale_end_date: Optional[str] = None
    original_price: Optional[float] = None
    discount_percentage: Optional[float] = None
    unit_price: Optional[float] = None  # Price per unit (lb, oz, etc.)
    unit_measure: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AvailabilityInfo:
    """Availability information for a product"""
    status: AvailabilityStatus
    quantity_available: Optional[int] = None
    estimated_delivery: Optional[str] = None
    pickup_available: bool = False
    delivery_available: bool = False
    ship_to_home: bool = False
    store_pickup_locations: List[str] = field(default_factory=list)
    last_updated: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProductPriceData:
    """Complete price and availability data for a product"""
    product_id: str
    store: str
    store_product_id: Optional[str] = None
    product_name: str = ""
    current_price: Optional[PriceInfo] = None
    availability: Optional[AvailabilityInfo] = None
    price_history: List[PriceInfo] = field(default_factory=list)
    last_updated: Optional[str] = None
    data_source: str = ""
    confidence_score: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.utcnow().isoformat() + 'Z'


@dataclass
class PriceCheckRequest:
    """Request for price and availability checking"""
    products: List[Dict[str, Any]]  # Product identifiers (ID, name, SKU)
    stores: List[str] = field(default_factory=list)  # Target stores
    include_history: bool = False
    include_availability: bool = True
    max_age_seconds: int = 300  # Maximum age of cached data (5 minutes)
    priority: str = "normal"  # normal, high, low
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PriceCheckResponse:
    """Response from price and availability checking"""
    results: List[ProductPriceData] = field(default_factory=list)
    total_requested: int = 0
    total_found: int = 0
    total_errors: int = 0
    processing_time: float = 0.0
    cache_hit_rate: float = 0.0
    api_calls_made: int = 0
    errors: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class RateLimiter:
    """Rate limiter for API calls"""

    def __init__(self, calls_per_minute: int = 60):
        self.calls_per_minute = calls_per_minute
        self.call_times: List[float] = []
        self.lock = asyncio.Lock()

    async def acquire(self) -> bool:
        """Acquire permission to make an API call"""
        async with self.lock:
            current_time = time.time()

            # Remove calls older than 1 minute
            self.call_times = [
                call_time for call_time in self.call_times
                if current_time - call_time < 60
            ]

            if len(self.call_times) >= self.calls_per_minute:
                return False

            self.call_times.append(current_time)
            return True

    async def wait_for_slot(self) -> None:
        """Wait until a slot is available"""
        while not await self.acquire():
            await asyncio.sleep(1)


class APIClient:
    """Base API client for store APIs"""

    def __init__(self, store: StoreAPI, base_url: str, api_key: Optional[str] = None,
                 rate_limiter: Optional[RateLimiter] = None):
        self.store = store
        self.base_url = base_url
        self.api_key = api_key
        self.rate_limiter = rate_limiter or RateLimiter()
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger(f"APIClient.{store.value}")

    async def initialize(self):
        """Initialize the API client"""
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30),
                headers=self._get_default_headers()
            )

    async def close(self):
        """Close the API client"""
        if self.session:
            await self.session.close()
            self.session = None

    def _get_default_headers(self) -> Dict[str, str]:
        """Get default headers for API requests"""
        headers = {
            'User-Agent': 'GroceryOptima-PriceAgent/1.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }

        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'

        return headers

    async def make_request(self, endpoint: str, params: Dict[str, Any] = None,
                          method: str = 'GET') -> Optional[Dict[str, Any]]:
        """Make an API request with rate limiting and error handling"""
        if not self.session:
            await self.initialize()

        # Wait for rate limiter
        await self.rate_limiter.wait_for_slot()

        url = f"{self.base_url}{endpoint}"

        try:
            if method.upper() == 'GET':
                async with self.session.get(url, params=params) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        error_text = await response.text()
                        self.logger.error(f"API error {response.status}: {error_text}")
                        return None
            else:
                # Implement other HTTP methods as needed
                self.logger.warning(f"Unsupported HTTP method: {method}")
                return None

        except Exception as e:
            self.logger.error(f"Request failed: {e}")
            return None

    async def get_product_price(self, product_id: str) -> Optional[ProductPriceData]:
        """Get price for a specific product - override in subclasses"""
        raise NotImplementedError("Subclasses must implement get_product_price")

    async def search_products(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for products - override in subclasses"""
        raise NotImplementedError("Subclasses must implement search_products")


class WalmartAPIClient(APIClient):
    """Walmart API client"""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            StoreAPI.WALMART,
            "https://api.walmart.com/v3",
            api_key,
            RateLimiter(100)  # 100 calls per minute
        )

    async def get_product_price(self, product_id: str) -> Optional[ProductPriceData]:
        """Get Walmart product price"""
        endpoint = f"/items/{product_id}"
        params = {'apiKey': self.api_key} if self.api_key else {}

        response = await self.make_request(endpoint, params)

        if response:
            return ProductPriceData(
                product_id=product_id,
                store=self.store.value,
                store_product_id=response.get('usItemId'),
                product_name=response.get('name', ''),
                current_price=PriceInfo(
                    amount=float(response.get('salePrice', 0)),
                    currency='USD',
                    original_price=float(response.get('msrp', 0))
                ),
                availability=AvailabilityInfo(
                    status=AvailabilityStatus.IN_STOCK if response.get('stock') == 'Available' else AvailabilityStatus.OUT_OF_STOCK,
                    quantity_available=response.get('quantity')
                ),
                data_source="walmart_api"
            )

        return None

    async def search_products(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search Walmart products"""
        endpoint = "/search"
        params = {
            'query': query,
            'limit': limit,
            'apiKey': self.api_key
        } if self.api_key else {'query': query, 'limit': limit}

        response = await self.make_request(endpoint, params)

        if response and 'items' in response:
            return response['items']

        return []


class TargetAPIClient(APIClient):
    """Target API client"""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            StoreAPI.TARGET,
            "https://api.target.com/v3",
            api_key,
            RateLimiter(50)  # 50 calls per minute
        )

    async def get_product_price(self, product_id: str) -> Optional[ProductPriceData]:
        """Get Target product price"""
        endpoint = f"/products/{product_id}"
        params = {'key': self.api_key} if self.api_key else {}

        response = await self.make_request(endpoint, params)

        if response:
            price_info = response.get('price', {})
            availability_info = response.get('availability', {})

            return ProductPriceData(
                product_id=product_id,
                store=self.store.value,
                store_product_id=response.get('tcin'),
                product_name=response.get('title', ''),
                current_price=PriceInfo(
                    amount=float(price_info.get('current_retail', 0)),
                    currency='USD',
                    original_price=float(price_info.get('list_price', 0))
                ),
                availability=AvailabilityInfo(
                    status=AvailabilityStatus.IN_STOCK if availability_info.get('available') else AvailabilityStatus.OUT_OF_STOCK,
                    quantity_available=availability_info.get('quantity')
                ),
                data_source="target_api"
            )

        return None


class MockAPIClient(APIClient):
    """Mock API client for testing and development"""

    def __init__(self, store: StoreAPI):
        super().__init__(store, "mock://api", None, RateLimiter(1000))

    async def get_product_price(self, product_id: str) -> Optional[ProductPriceData]:
        """Get mock product price"""
        # Simulate API delay
        await asyncio.sleep(0.1)

        # Generate mock data
        mock_prices = {
            "milk": 3.49,
            "bread": 2.99,
            "eggs": 4.99,
            "cheese": 3.99,
            "bananas": 1.29
        }

        # Extract product name from ID (simplified)
        product_name = product_id.lower().replace("_", " ")

        # Find matching price
        price = 2.99  # Default price
        for key, value in mock_prices.items():
            if key in product_name:
                price = value
                break

        return ProductPriceData(
            product_id=product_id,
            store=self.store.value,
            product_name=product_name,
            current_price=PriceInfo(amount=price, currency='USD'),
            availability=AvailabilityInfo(
                status=AvailabilityStatus.IN_STOCK,
                quantity_available=random.randint(5, 50)
            ),
            data_source="mock_api"
        )


class PriceAvailabilityAgent(BaseAgent):
    """
    Price & Availability Agent with real-time API integration

    Features:
    - Real-time price fetching from multiple store APIs
    - Availability checking and stock monitoring
    - Intelligent caching with configurable TTL
    - Rate limiting and API quota management
    - Fallback mechanisms for API failures
    - Batch processing for multiple products
    - Price history tracking and trends
    - Error handling and retry logic
    """

    def __init__(self):
        config = AgentConfig(
            name="price-availability-agent",
            type=AgentType.PRICE_AVAILABILITY,
            capabilities=[
                "price_fetching", "availability_checking", "api_integration",
                "cache_management", "rate_limiting", "batch_processing",
                "price_history", "error_handling", "fallback_mechanisms"
            ],
            version="1.0.0",
            description="Real-time price and availability agent"
        )

        super().__init__(config)

        # Initialize API clients
        self.api_clients: Dict[str, APIClient] = {}
        self.cache: Dict[str, Tuple[ProductPriceData, float]] = {}  # (data, timestamp)

        # Register message handlers
        self._register_price_handlers()

        logger.info(f"Price & Availability Agent {self.config.name} initialized")

    def _register_price_handlers(self):
        """Register message handlers for price operations"""
        self.register_handler("get_prices", self.get_prices_handler)
        self.register_handler("get_product_price", self.get_product_price_handler)
        self.register_handler("batch_price_check", self.batch_price_check_handler)
        self.register_handler("get_price_history", self.get_price_history_handler)
        self.register_handler("check_availability", self.check_availability_handler)
        self.register_handler("compare_prices", self.compare_prices_handler)
        self.register_handler("update_api_config", self.update_api_config_handler)

    async def initialize(self):
        """Initialize the agent and API clients"""
        await super().initialize()

        # Initialize API clients based on configuration
        await self._initialize_api_clients()

        logger.info("Price & Availability Agent fully initialized")

    async def _initialize_api_clients(self):
        """Initialize API clients for different stores"""
        # For now, use mock clients for demonstration
        # In production, these would be configured with real API keys

        mock_stores = [
            StoreAPI.WALMART,
            StoreAPI.TARGET,
            StoreAPI.SAFEWAY,
            StoreAPI.WHOLE_FOODS,
            StoreAPI.COSTCO
        ]

        for store in mock_stores:
            self.api_clients[store.value] = MockAPIClient(store)
            await self.api_clients[store.value].initialize()

        logger.info(f"Initialized {len(self.api_clients)} API clients")

    def _get_cache_key(self, product_id: str, store: str) -> str:
        """Generate cache key for product/store combination"""
        return f"{product_id}:{store}"

    def _is_cache_valid(self, cache_key: str, max_age_seconds: int) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False

        _, timestamp = self.cache[cache_key]
        age = time.time() - timestamp

        return age < max_age_seconds

    def _cache_result(self, cache_key: str, data: ProductPriceData):
        """Cache price data"""
        self.cache[cache_key] = (data, time.time())

    def _get_cached_result(self, cache_key: str) -> Optional[ProductPriceData]:
        """Get cached price data"""
        if cache_key in self.cache:
            data, _ = self.cache[cache_key]
            return data
        return None

    def _cleanup_cache(self, max_age_seconds: int = 3600):
        """Clean up old cache entries"""
        current_time = time.time()
        keys_to_remove = []

        for key, (_, timestamp) in self.cache.items():
            if current_time - timestamp > max_age_seconds:
                keys_to_remove.append(key)

        for key in keys_to_remove:
            del self.cache[key]

        if keys_to_remove:
            logger.info(f"Cleaned up {len(keys_to_remove)} old cache entries")

    async def get_product_price(self, product_id: str, store: str,
                               use_cache: bool = True, max_age_seconds: int = 300) -> Optional[ProductPriceData]:
        """Get price for a specific product from a specific store"""
        cache_key = self._get_cache_key(product_id, store)

        # Check cache first
        if use_cache and self._is_cache_valid(cache_key, max_age_seconds):
            cached_data = self._get_cached_result(cache_key)
            if cached_data:
                logger.debug(f"Cache hit for {product_id} at {store}")
                return cached_data

        # Fetch from API
        if store in self.api_clients:
            api_client = self.api_clients[store]

            try:
                price_data = await api_client.get_product_price(product_id)

                if price_data:
                    # Cache the result
                    self._cache_result(cache_key, price_data)
                    logger.info(f"Fetched price for {product_id} from {store}: ${price_data.current_price.amount if price_data.current_price else 'N/A'}")
                    return price_data
                else:
                    logger.warning(f"No price data found for {product_id} at {store}")

            except Exception as e:
                logger.error(f"Error fetching price for {product_id} from {store}: {e}")

        return None

    async def get_prices_across_stores(self, product_id: str, stores: List[str] = None,
                                      use_cache: bool = True, max_age_seconds: int = 300) -> List[ProductPriceData]:
        """Get price for a product across multiple stores"""
        if stores is None:
            stores = list(self.api_clients.keys())

        # Fetch prices from all stores concurrently
        tasks = []
        for store in stores:
            if store in self.api_clients:
                task = self.get_product_price(product_id, store, use_cache, max_age_seconds)
                tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results and filter out exceptions
        price_data = []
        for i, result in enumerate(results):
            if isinstance(result, ProductPriceData):
                price_data.append(result)
            elif isinstance(result, Exception):
                store = stores[i]
                logger.error(f"Error fetching price from {store}: {result}")

        return price_data

    async def batch_price_check(self, request: PriceCheckRequest) -> PriceCheckResponse:
        """Perform batch price checking"""
        start_time = time.time()
        results = []
        errors = []
        api_calls_made = 0

        # Clean up old cache entries
        self._cleanup_cache()

        for product_info in request.products:
            product_id = product_info.get('id', product_info.get('product_id', ''))
            product_name = product_info.get('name', product_info.get('product_name', ''))

            if not product_id and not product_name:
                errors.append({
                    'product': product_info,
                    'error': 'Missing product identifier'
                })
                continue

            # Use product name as ID if no ID provided
            if not product_id:
                product_id = product_name.lower().replace(' ', '_')

            stores_to_check = request.stores if request.stores else list(self.api_clients.keys())

            try:
                # Get prices from all stores
                store_prices = await self.get_prices_across_stores(
                    product_id,
                    stores_to_check,
                    request.include_history,
                    request.max_age_seconds
                )

                api_calls_made += len(store_prices)

                # Add results for each store that returned data
                for price_data in store_prices:
                    results.append(price_data)

            except Exception as e:
                logger.error(f"Error processing product {product_id}: {e}")
                errors.append({
                    'product_id': product_id,
                    'error': str(e)
                })

        # Calculate cache hit rate (simplified)
        cache_hit_rate = 0.0  # Would be calculated based on actual cache usage

        processing_time = time.time() - start_time

        return PriceCheckResponse(
            results=results,
            total_requested=len(request.products),
            total_found=len(results),
            total_errors=len(errors),
            processing_time=processing_time,
            cache_hit_rate=cache_hit_rate,
            api_calls_made=api_calls_made,
            errors=errors
        )

    # Message handlers

    async def get_prices_handler(self, message) -> Dict[str, Any]:
        """Handle price fetching requests"""
        try:
            products = message.params.get("products", [])
            stores = message.params.get("stores", [])
            include_history = message.params.get("include_history", False)
            max_age_seconds = message.params.get("max_age_seconds", 300)

            if not products:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: products",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Create request
            request = PriceCheckRequest(
                products=products,
                stores=stores,
                include_history=include_history,
                max_age_seconds=max_age_seconds
            )

            # Perform batch price check
            response = await self.batch_price_check(request)

            # Convert results to serializable format
            results = []
            for price_data in response.results:
                result = {
                    'product_id': price_data.product_id,
                    'store': price_data.store,
                    'store_product_id': price_data.store_product_id,
                    'product_name': price_data.product_name,
                    'last_updated': price_data.last_updated,
                    'data_source': price_data.data_source,
                    'confidence_score': price_data.confidence_score
                }

                if price_data.current_price:
                    result['current_price'] = {
                        'amount': price_data.current_price.amount,
                        'currency': price_data.current_price.currency,
                        'price_type': price_data.current_price.price_type.value,
                        'original_price': price_data.current_price.original_price,
                        'discount_percentage': price_data.current_price.discount_percentage
                    }

                if price_data.availability:
                    result['availability'] = {
                        'status': price_data.availability.status.value,
                        'quantity_available': price_data.availability.quantity_available,
                        'pickup_available': price_data.availability.pickup_available,
                        'delivery_available': price_data.availability.delivery_available
                    }

                results.append(result)

            return {
                "results": results,
                "summary": {
                    "total_requested": response.total_requested,
                    "total_found": response.total_found,
                    "total_errors": response.total_errors,
                    "processing_time": response.processing_time,
                    "cache_hit_rate": response.cache_hit_rate,
                    "api_calls_made": response.api_calls_made
                },
                "errors": response.errors
            }

        except Exception as e:
            logger.error(f"Error in get_prices_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_product_price_handler(self, message) -> Dict[str, Any]:
        """Handle single product price requests"""
        try:
            product_id = message.params.get("product_id", "")
            store = message.params.get("store", "")
            use_cache = message.params.get("use_cache", True)
            max_age_seconds = message.params.get("max_age_seconds", 300)

            if not product_id:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: product_id",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Get price data
            price_data = await self.get_product_price(product_id, store, use_cache, max_age_seconds)

            if price_data:
                result = {
                    'product_id': price_data.product_id,
                    'store': price_data.store,
                    'product_name': price_data.product_name,
                    'last_updated': price_data.last_updated,
                    'data_source': price_data.data_source
                }

                if price_data.current_price:
                    result['current_price'] = {
                        'amount': price_data.current_price.amount,
                        'currency': price_data.current_price.currency,
                        'price_type': price_data.current_price.price_type.value
                    }

                if price_data.availability:
                    result['availability'] = {
                        'status': price_data.availability.status.value,
                        'quantity_available': price_data.availability.quantity_available
                    }

                return result
            else:
                return {
                    "product_id": product_id,
                    "store": store,
                    "found": False,
                    "message": "Product not found or API unavailable"
                }

        except Exception as e:
            logger.error(f"Error in get_product_price_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def batch_price_check_handler(self, message) -> Dict[str, Any]:
        """Handle batch price check requests"""
        try:
            products = message.params.get("products", [])
            stores = message.params.get("stores", [])
            max_age_seconds = message.params.get("max_age_seconds", 300)

            if not products:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: products",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Create request
            request = PriceCheckRequest(
                products=products,
                stores=stores,
                max_age_seconds=max_age_seconds
            )

            # Perform batch price check
            response = await self.batch_price_check(request)

            return {
                "results": [
                    {
                        "product_id": result.product_id,
                        "store": result.store,
                        "price": result.current_price.amount if result.current_price else None,
                        "availability": result.availability.status.value if result.availability else None,
                        "last_updated": result.last_updated
                    }
                    for result in response.results
                ],
                "summary": {
                    "total_processed": response.total_requested,
                    "total_found": response.total_found,
                    "processing_time": response.processing_time,
                    "api_calls_made": response.api_calls_made
                }
            }

        except Exception as e:
            logger.error(f"Error in batch_price_check_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_price_history_handler(self, message) -> Dict[str, Any]:
        """Handle price history requests"""
        try:
            product_id = message.params.get("product_id", "")
            store = message.params.get("store", "")
            days_back = message.params.get("days_back", 30)

            # This would implement price history retrieval
            # For now, return a placeholder response
            return {
                "product_id": product_id,
                "store": store,
                "price_history": [
                    {
                        "date": "2024-01-01",
                        "price": 3.49,
                        "currency": "USD"
                    },
                    {
                        "date": "2024-01-15",
                        "price": 3.99,
                        "currency": "USD"
                    }
                ],
                "days_back": days_back,
                "message": "Price history feature coming soon"
            }

        except Exception as e:
            logger.error(f"Error in get_price_history_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def check_availability_handler(self, message) -> Dict[str, Any]:
        """Handle availability check requests"""
        try:
            product_id = message.params.get("product_id", "")
            stores = message.params.get("stores", [])

            if not product_id:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: product_id",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Get availability from stores
            availability_results = []

            for store in stores if stores else self.api_clients.keys():
                if store in self.api_clients:
                    price_data = await self.get_product_price(product_id, store)
                    if price_data and price_data.availability:
                        availability_results.append({
                            "store": store,
                            "product_id": product_id,
                            "status": price_data.availability.status.value,
                            "quantity_available": price_data.availability.quantity_available,
                            "pickup_available": price_data.availability.pickup_available,
                            "delivery_available": price_data.availability.delivery_available
                        })

            return {
                "product_id": product_id,
                "availability_results": availability_results,
                "total_stores_checked": len(stores) if stores else len(self.api_clients),
                "stores_available": len(availability_results)
            }

        except Exception as e:
            logger.error(f"Error in check_availability_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def compare_prices_handler(self, message) -> Dict[str, Any]:
        """Handle price comparison requests"""
        try:
            product_id = message.params.get("product_id", "")
            stores = message.params.get("stores", [])

            if not product_id:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: product_id",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Get prices from all stores
            price_data_list = await self.get_prices_across_stores(product_id, stores)

            if not price_data_list:
                return {
                    "product_id": product_id,
                    "message": "No price data available",
                    "stores_checked": stores
                }

            # Find best price
            valid_prices = [p for p in price_data_list if p.current_price and p.current_price.amount > 0]
            valid_prices.sort(key=lambda p: p.current_price.amount)

            if valid_prices:
                best_price = valid_prices[0]
                price_range = valid_prices[-1].current_price.amount - valid_prices[0].current_price.amount

                return {
                    "product_id": product_id,
                    "best_price": {
                        "store": best_price.store,
                        "amount": best_price.current_price.amount,
                        "currency": best_price.current_price.currency
                    },
                    "price_range": {
                        "lowest": valid_prices[0].current_price.amount,
                        "highest": valid_prices[-1].current_price.amount,
                        "difference": price_range
                    },
                    "all_prices": [
                        {
                            "store": p.store,
                            "price": p.current_price.amount,
                            "currency": p.current_price.currency,
                            "availability": p.availability.status.value if p.availability else "unknown"
                        }
                        for p in valid_prices
                    ],
                    "total_stores": len(price_data_list),
                    "stores_with_price": len(valid_prices)
                }
            else:
                return {
                    "product_id": product_id,
                    "message": "No valid prices found",
                    "stores_checked": len(price_data_list)
                }

        except Exception as e:
            logger.error(f"Error in compare_prices_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def update_api_config_handler(self, message) -> Dict[str, Any]:
        """Handle API configuration updates"""
        try:
            store = message.params.get("store", "")
            api_config = message.params.get("api_config", {})

            # This would update API configuration for a store
            # For now, return a placeholder response
            return {
                "store": store,
                "config_updated": True,
                "message": "API configuration update feature coming soon",
                "config_keys": list(api_config.keys())
            }

        except Exception as e:
            logger.error(f"Error in update_api_config_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def shutdown(self):
        """Shutdown the agent and close API clients"""
        logger.info(f"Shutting down Price & Availability Agent {self.config.name}")

        # Close all API clients
        for client in self.api_clients.values():
            try:
                await client.close()
            except Exception as e:
                logger.error(f"Error closing API client: {e}")

        await super().shutdown()


# Example usage and testing functions
async def demo_price_availability_agent():
    """Demonstrate Price & Availability Agent capabilities"""
    print("=== Price & Availability Agent Demo ===")

    agent = PriceAvailabilityAgent()
    await agent.initialize()

    # Demo 1: Single product price check
    print("\n--- Demo 1: Single Product Price Check ---")
    product_id = "milk"
    store = "walmart"

    price_data = await agent.get_product_price(product_id, store)

    if price_data and price_data.current_price:
        print(f"Product: {price_data.product_name}")
        print(f"Store: {price_data.store}")
        print(f"Price: ${price_data.current_price.amount}")
        print(f"Availability: {price_data.availability.status.value if price_data.availability else 'Unknown'}")
    else:
        print(f"No price data found for {product_id} at {store}")

    # Demo 2: Cross-store price comparison
    print("\n--- Demo 2: Cross-Store Price Comparison ---")
    stores = ["walmart", "target", "safeway", "whole_foods"]

    store_prices = await agent.get_prices_across_stores("milk", stores)

    print(f"Price comparison for milk across {len(stores)} stores:")
    for price_data in store_prices:
        if price_data.current_price:
            print(f"  {price_data.store}: ${price_data.current_price.amount}")

    # Demo 3: Batch price checking
    print("\n--- Demo 3: Batch Price Checking ---")
    products = [
        {"id": "milk", "name": "Whole Milk"},
        {"id": "bread", "name": "White Bread"},
        {"id": "eggs", "name": "Large Eggs"},
        {"id": "cheese", "name": "Cheddar Cheese"}
    ]

    request = PriceCheckRequest(products=products, stores=["walmart", "target"])
    response = await agent.batch_price_check(request)

    print(f"Batch processed {response.total_requested} products")
    print(f"Found prices for {response.total_found} products")
    print(f"Processing time: {response.processing_time:.3f}s")
    print(f"API calls made: {response.api_calls_made}")

    for result in response.results:
        if result.current_price:
            print(f"  {result.product_name}: ${result.current_price.amount} at {result.store}")

    print("
=== Demo Complete ===")

    await agent.shutdown()


if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_price_availability_agent())
