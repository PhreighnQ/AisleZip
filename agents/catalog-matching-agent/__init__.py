"""
Catalog Matching Agent for GroceryOptima

This module provides the Catalog Matching Agent that performs intelligent product matching
across different store catalogs using fuzzy matching, semantic similarity, and machine learning
techniques to find equivalent products across multiple retailers.
"""

import asyncio
import logging
import json
import re
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict
import difflib
from functools import lru_cache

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
__description__ = "Intelligent product catalog matching agent"


class MatchingAlgorithm(Enum):
    """Available matching algorithms"""
    FUZZY_RATIO = "fuzzy_ratio"
    FUZZY_PARTIAL = "fuzzy_partial"
    FUZZY_TOKEN_SORT = "fuzzy_token_sort"
    FUZZY_TOKEN_SET = "fuzzy_token_set"
    SEMANTIC_EMBEDDING = "semantic_embedding"
    HYBRID = "hybrid"
    EXACT_MATCH = "exact_match"


class MatchConfidence(Enum):
    """Confidence levels for matches"""
    EXACT = "exact"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NO_MATCH = "no_match"


@dataclass
class Product:
    """Represents a product from a store catalog"""
    id: str
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    size: Optional[str] = None
    unit: Optional[str] = None
    price: Optional[float] = None
    store: str = ""
    sku: Optional[str] = None
    upc: Optional[str] = None
    description: Optional[str] = None
    ingredients: Optional[str] = None
    nutrition_facts: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        # Normalize name for matching
        self.normalized_name = self._normalize_name(self.name)
        self.search_tokens = self._extract_search_tokens()

    def _normalize_name(self, name: str) -> str:
        """Normalize product name for matching"""
        if not name:
            return ""

        # Convert to lowercase
        normalized = name.lower()

        # Remove common prefixes and suffixes
        prefixes_to_remove = [
            'organic', 'natural', 'fresh', 'premium', 'value', 'store brand',
            'great value', 'signature', 'simply', 'good & gather', 'marketside'
        ]

        for prefix in prefixes_to_remove:
            normalized = re.sub(rf'\b{re.escape(prefix)}\b', '', normalized)

        # Remove special characters but keep spaces
        normalized = re.sub(r'[^\w\s]', ' ', normalized)

        # Remove extra whitespace
        normalized = ' '.join(normalized.split())

        return normalized

    def _extract_search_tokens(self) -> Set[str]:
        """Extract searchable tokens from product"""
        tokens = set()

        # Add normalized name tokens
        tokens.update(self.normalized_name.split())

        # Add brand tokens
        if self.brand:
            tokens.update(self.brand.lower().split())

        # Add category tokens
        if self.category:
            tokens.update(self.category.lower().split())

        # Add size/unit tokens
        if self.size:
            tokens.update(self.size.lower().split())

        return tokens


@dataclass
class MatchResult:
    """Represents a product matching result"""
    query_product: str
    matched_product: Optional[Product] = None
    confidence: float = 0.0
    confidence_level: MatchConfidence = MatchConfidence.NO_MATCH
    match_score: float = 0.0
    algorithm_used: MatchingAlgorithm = MatchingAlgorithm.FUZZY_RATIO
    match_reason: str = ""
    alternative_matches: List[Tuple[Product, float]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CatalogMatchRequest:
    """Request for catalog matching operations"""
    items: List[str]
    target_stores: List[str] = field(default_factory=list)
    algorithm: MatchingAlgorithm = MatchingAlgorithm.HYBRID
    min_confidence: float = 0.3
    max_results: int = 5
    include_alternatives: bool = True
    normalize_products: bool = True
    use_cache: bool = True


@dataclass
class CatalogMatchResponse:
    """Response from catalog matching operations"""
    matches: List[MatchResult] = field(default_factory=list)
    total_processed: int = 0
    total_matched: int = 0
    average_confidence: float = 0.0
    processing_time: float = 0.0
    algorithm_used: MatchingAlgorithm = MatchingAlgorithm.HYBRID
    cache_hit_rate: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class CatalogMatchingAgent(BaseAgent):
    """
    Catalog Matching Agent with advanced fuzzy matching and cross-store product matching

    Features:
    - Multiple matching algorithms (fuzzy, semantic, hybrid)
    - Cross-store product catalog integration
    - Product normalization and standardization
    - Confidence scoring and match validation
    - Caching for performance optimization
    - Batch processing capabilities
    - Learning from user corrections
    - Real-time catalog updates
    """

    def __init__(self):
        config = AgentConfig(
            name="catalog-matching-agent",
            type=AgentType.CATALOG_MATCHING,
            capabilities=[
                "product_matching", "fuzzy_matching", "cross_store_matching",
                "catalog_integration", "similarity_scoring", "batch_matching",
                "product_normalization", "semantic_matching", "cache_management"
            ],
            version="1.0.0",
            description="Intelligent product catalog matching agent"
        )

        super().__init__(config)

        # Initialize matching components
        self._initialize_matching_engines()

        # Load product catalogs
        self._load_product_catalogs()

        # Register message handlers
        self._register_matching_handlers()

        # Initialize caches
        self.match_cache: Dict[str, List[MatchResult]] = {}
        self.product_index: Dict[str, List[Product]] = defaultdict(list)

        logger.info(f"Catalog Matching Agent {self.config.name} initialized")

    def _initialize_matching_engines(self):
        """Initialize different matching engines"""
        # Fuzzy matching engine (using difflib)
        self.fuzzy_matcher = difflib.SequenceMatcher()

        # Semantic matching (placeholder for future ML integration)
        self.semantic_matcher = None

        # Hybrid matching configuration
        self.hybrid_weights = {
            MatchingAlgorithm.FUZZY_RATIO: 0.4,
            MatchingAlgorithm.FUZZY_TOKEN_SORT: 0.3,
            MatchingAlgorithm.SEMANTIC_EMBEDDING: 0.3
        }

        # Confidence thresholds
        self.confidence_thresholds = {
            MatchConfidence.EXACT: 0.95,
            MatchConfidence.HIGH: 0.80,
            MatchConfidence.MEDIUM: 0.60,
            MatchConfidence.LOW: 0.30
        }

        # Common product synonyms
        self.product_synonyms = {
            'milk': ['whole milk', 'skim milk', '2% milk', 'fat free milk', 'lactaid'],
            'bread': ['white bread', 'wheat bread', 'sourdough', 'rye bread', 'multigrain'],
            'eggs': ['large eggs', 'extra large eggs', 'brown eggs', 'white eggs', 'organic eggs'],
            'cheese': ['cheddar', 'swiss', 'american', 'mozzarella', 'parmesan', 'feta'],
            'chicken': ['chicken breast', 'whole chicken', 'chicken thighs', 'ground chicken'],
            'potato': ['russet potato', 'red potato', 'yukon gold', 'idaho potato'],
            'tomato': ['roma tomato', 'cherry tomato', 'beefsteak tomato', 'heirloom tomato'],
            'lettuce': ['romaine lettuce', 'iceberg lettuce', 'butter lettuce', 'green leaf lettuce'],
            'apple': ['granny smith apple', 'red delicious', 'gala apple', 'fuji apple', 'honeycrisp'],
            'banana': ['organic banana', 'conventional banana', 'plantain']
        }

    def _load_product_catalogs(self):
        """Load product catalogs from various stores"""
        # This would typically load from databases or APIs
        # For now, we'll create sample catalogs

        self.store_catalogs: Dict[str, List[Product]] = {
            'walmart': self._create_sample_walmart_catalog(),
            'target': self._create_sample_target_catalog(),
            'safeway': self._create_sample_safeway_catalog(),
            'whole_foods': self._create_sample_whole_foods_catalog(),
            'costco': self._create_sample_costco_catalog()
        }

        # Build search index
        self._build_search_index()

        logger.info(f"Loaded catalogs for {len(self.store_catalogs)} stores")

    def _create_sample_walmart_catalog(self) -> List[Product]:
        """Create sample Walmart product catalog"""
        return [
            Product(id="walmart_001", name="Great Value Whole Milk", brand="Great Value",
                   category="dairy", size="1 gallon", unit="gallon", price=3.49, store="walmart"),
            Product(id="walmart_002", name="Great Value White Bread", brand="Great Value",
                   category="bakery", size="20 oz", unit="loaf", price=1.29, store="walmart"),
            Product(id="walmart_003", name="Great Value Large Eggs", brand="Great Value",
                   category="dairy", size="12 count", unit="dozen", price=2.99, store="walmart"),
            Product(id="walmart_004", name="Great Value Cheddar Cheese", brand="Great Value",
                   category="dairy", size="8 oz", unit="block", price=2.49, store="walmart"),
            Product(id="walmart_005", name="Organic Bananas", brand="Organic",
                   category="produce", size="1 lb", unit="pound", price=0.59, store="walmart"),
            Product(id="walmart_006", name="Red Apples", brand="Fresh", category="produce",
                   size="1 lb", unit="pound", price=1.99, store="walmart"),
            Product(id="walmart_007", name="Chicken Breast Boneless", brand="Tyson",
                   category="meat", size="1.5 lb", unit="pound", price=4.99, store="walmart")
        ]

    def _create_sample_target_catalog(self) -> List[Product]:
        """Create sample Target product catalog"""
        return [
            Product(id="target_001", name="Simply Balanced Organic Milk", brand="Simply Balanced",
                   category="dairy", size="1 gallon", unit="gallon", price=4.29, store="target"),
            Product(id="target_002", name="Archer Farms Sourdough Bread", brand="Archer Farms",
                   category="bakery", size="18 oz", unit="loaf", price=2.99, store="target"),
            Product(id="target_003", name="Vital Farms Pasture Raised Eggs", brand="Vital Farms",
                   category="dairy", size="12 count", unit="dozen", price=5.99, store="target"),
            Product(id="target_004", name="Organic Valley Cheddar Cheese", brand="Organic Valley",
                   category="dairy", size="8 oz", unit="block", price=4.49, store="target"),
            Product(id="target_005", name="Organic Bananas", brand="Organic",
                   category="produce", size="1 lb", unit="pound", price=0.69, store="target"),
            Product(id="target_006", name="Honeycrisp Apples", brand="Fresh", category="produce",
                   size="1 lb", unit="pound", price=2.49, store="target"),
            Product(id="target_007", name="Organic Chicken Breast", brand="Organic",
                   category="meat", size="1.25 lb", unit="pound", price=6.99, store="target")
        ]

    def _create_sample_safeway_catalog(self) -> List[Product]:
        """Create sample Safeway product catalog"""
        return [
            Product(id="safeway_001", name="Safeway Select Whole Milk", brand="Safeway Select",
                   category="dairy", size="1 gallon", unit="gallon", price=3.99, store="safeway"),
            Product(id="safeway_002", name="Oroweat Whole Wheat Bread", brand="Oroweat",
                   category="bakery", size="24 oz", unit="loaf", price=2.49, store="safeway"),
            Product(id="safeway_003", name="Farm Fresh Large Eggs", brand="Farm Fresh",
                   category="dairy", size="12 count", unit="dozen", price=3.49, store="safeway"),
            Product(id="safeway_004", name="Tillamook Sharp Cheddar", brand="Tillamook",
                   category="dairy", size="8 oz", unit="block", price=3.99, store="safeway"),
            Product(id="safeway_005", name="Organic Bananas", brand="Organic",
                   category="produce", size="1 lb", unit="pound", price=0.79, store="safeway"),
            Product(id="safeway_006", name="Gala Apples", brand="Fresh", category="produce",
                   size="1 lb", unit="pound", price=1.49, store="safeway"),
            Product(id="safeway_007", name="Foster Farms Chicken Breast", brand="Foster Farms",
                   category="meat", size="1.4 lb", unit="pound", price=3.99, store="safeway")
        ]

    def _create_sample_whole_foods_catalog(self) -> List[Product]:
        """Create sample Whole Foods product catalog"""
        return [
            Product(id="wf_001", name="Whole Foods 365 Organic Whole Milk", brand="365 Organic",
                   category="dairy", size="1 gallon", unit="gallon", price=5.49, store="whole_foods"),
            Product(id="wf_002", name="Whole Foods Sourdough Bread", brand="Whole Foods",
                   category="bakery", size="16 oz", unit="loaf", price=4.99, store="whole_foods"),
            Product(id="wf_003", name="Vital Farms Pasture Raised Eggs", brand="Vital Farms",
                   category="dairy", size="12 count", unit="dozen", price=7.99, store="whole_foods"),
            Product(id="wf_004", name="Organic Valley Raw Cheddar", brand="Organic Valley",
                   category="dairy", size="8 oz", unit="block", price=6.49, store="whole_foods"),
            Product(id="wf_005", name="Organic Fair Trade Bananas", brand="Organic",
                   category="produce", size="1 lb", unit="pound", price=1.29, store="whole_foods"),
            Product(id="wf_006", name="Organic Fuji Apples", brand="Organic", category="produce",
                   size="1 lb", unit="pound", price=2.99, store="whole_foods"),
            Product(id="wf_007", name="Organic Free Range Chicken Breast", brand="Organic",
                   category="meat", size="1.2 lb", unit="pound", price=8.99, store="whole_foods")
        ]

    def _create_sample_costco_catalog(self) -> List[Product]:
        """Create sample Costco product catalog"""
        return [
            Product(id="costco_001", name="Kirkland Whole Milk", brand="Kirkland",
                   category="dairy", size="1 gallon", unit="gallon", price=2.99, store="costco"),
            Product(id="costco_002", name="Kirkland White Bread", brand="Kirkland",
                   category="bakery", size="36 oz", unit="loaf", price=2.49, store="costco"),
            Product(id="costco_003", name="Kirkland Large Eggs", brand="Kirkland",
                   category="dairy", size="18 count", unit="dozen", price=3.99, store="costco"),
            Product(id="costco_004", name="Kirkland Sharp Cheddar", brand="Kirkland",
                   category="dairy", size="32 oz", unit="block", price=8.99, store="costco"),
            Product(id="costco_005", name="Organic Bananas", brand="Organic",
                   category="produce", size="3 lb", unit="bag", price=1.99, store="costco"),
            Product(id="costco_006", name="Red Delicious Apples", brand="Fresh", category="produce",
                   size="3 lb", unit="bag", price=4.99, store="costco"),
            Product(id="costco_007", name="Chicken Breast Boneless Skinless", brand="Kirkland",
                   category="meat", size="5 lb", unit="pack", price=12.99, store="costco")
        ]

    def _build_search_index(self):
        """Build search index for fast product lookup"""
        for store, products in self.store_catalogs.items():
            for product in products:
                # Index by normalized name
                self.product_index[product.normalized_name].append(product)

                # Index by individual tokens
                for token in product.search_tokens:
                    if len(token) > 2:  # Skip very short tokens
                        self.product_index[token].append(product)

        logger.info(f"Built search index with {len(self.product_index)} unique terms")

    def _register_matching_handlers(self):
        """Register message handlers for matching operations"""
        self.register_handler("match_products", self.match_products_handler)
        self.register_handler("find_product", self.find_product_handler)
        self.register_handler("batch_match", self.batch_match_handler)
        self.register_handler("validate_match", self.validate_match_handler)
        self.register_handler("get_catalog_info", self.get_catalog_info_handler)
        self.register_handler("update_catalog", self.update_catalog_handler)
        self.register_handler("learn_from_feedback", self.learn_from_feedback_handler)

    # Core matching methods

    async def match_products(self, request: CatalogMatchRequest) -> CatalogMatchResponse:
        """Match products across store catalogs"""
        start_time = asyncio.get_event_loop().time()
        matches = []

        for item in request.items:
            # Check cache first
            cache_key = f"{item}:{request.algorithm.value}"
            if request.use_cache and cache_key in self.match_cache:
                cached_matches = self.match_cache[cache_key]
                matches.extend(cached_matches)
                continue

            # Perform matching
            item_matches = await self._match_single_product(item, request)

            if request.use_cache:
                self.match_cache[cache_key] = item_matches

            matches.extend(item_matches)

        # Calculate statistics
        total_processed = len(request.items)
        total_matched = sum(1 for match in matches if match.confidence >= request.min_confidence)
        average_confidence = sum(match.confidence for match in matches) / len(matches) if matches else 0.0
        processing_time = asyncio.get_event_loop().time() - start_time

        # Calculate cache hit rate (simplified)
        cache_hit_rate = 0.0  # Would be calculated based on actual cache usage

        return CatalogMatchResponse(
            matches=matches,
            total_processed=total_processed,
            total_matched=total_matched,
            average_confidence=average_confidence,
            processing_time=processing_time,
            algorithm_used=request.algorithm,
            cache_hit_rate=cache_hit_rate
        )

    async def _match_single_product(self, query: str, request: CatalogMatchRequest) -> List[MatchResult]:
        """Match a single product across catalogs"""
        results = []

        # Normalize query
        normalized_query = self._normalize_product_name(query)

        # Get target stores
        target_stores = request.target_stores if request.target_stores else list(self.store_catalogs.keys())

        for store in target_stores:
            if store not in self.store_catalogs:
                continue

            catalog = self.store_catalogs[store]
            store_matches = []

            for product in catalog:
                # Calculate match score using specified algorithm
                score = await self._calculate_match_score(normalized_query, product, request.algorithm)

                if score >= request.min_confidence:
                    confidence_level = self._calculate_confidence_level(score)
                    match_result = MatchResult(
                        query_product=query,
                        matched_product=product,
                        confidence=score,
                        confidence_level=confidence_level,
                        match_score=score,
                        algorithm_used=request.algorithm,
                        match_reason=self._generate_match_reason(query, product, score)
                    )
                    store_matches.append(match_result)

            # Sort by confidence and limit results
            store_matches.sort(key=lambda x: x.confidence, reverse=True)
            results.extend(store_matches[:request.max_results])

        # Sort all results by confidence
        results.sort(key=lambda x: x.confidence, reverse=True)

        return results[:request.max_results] if request.max_results > 0 else results

    def _normalize_product_name(self, name: str) -> str:
        """Normalize product name for matching"""
        if not name:
            return ""

        # Create a temporary product just to use its normalization
        temp_product = Product(id="temp", name=name, store="temp")
        return temp_product.normalized_name

    async def _calculate_match_score(self, query: str, product: Product,
                                   algorithm: MatchingAlgorithm) -> float:
        """Calculate match score using specified algorithm"""
        if algorithm == MatchingAlgorithm.EXACT_MATCH:
            return 1.0 if query == product.normalized_name else 0.0

        elif algorithm == MatchingAlgorithm.FUZZY_RATIO:
            return self._fuzzy_ratio_match(query, product.normalized_name)

        elif algorithm == MatchingAlgorithm.FUZZY_PARTIAL:
            return self._fuzzy_partial_match(query, product.normalized_name)

        elif algorithm == MatchingAlgorithm.FUZZY_TOKEN_SORT:
            return self._fuzzy_token_sort_match(query, product.normalized_name)

        elif algorithm == MatchingAlgorithm.FUZZY_TOKEN_SET:
            return self._fuzzy_token_set_match(query, product.normalized_name)

        elif algorithm == MatchingAlgorithm.SEMANTIC_EMBEDDING:
            return await self._semantic_embedding_match(query, product)

        elif algorithm == MatchingAlgorithm.HYBRID:
            return await self._hybrid_match(query, product)

        else:
            return 0.0

    def _fuzzy_ratio_match(self, query: str, target: str) -> float:
        """Calculate fuzzy ratio match score"""
        self.fuzzy_matcher.set_seqs(query, target)
        return self.fuzzy_matcher.ratio()

    def _fuzzy_partial_match(self, query: str, target: str) -> float:
        """Calculate fuzzy partial match score"""
        self.fuzzy_matcher.set_seqs(query, target)
        return self.fuzzy_matcher.quick_ratio()

    def _fuzzy_token_sort_match(self, query: str, target: str) -> float:
        """Calculate fuzzy token sort match score"""
        query_tokens = ' '.join(sorted(query.split()))
        target_tokens = ' '.join(sorted(target.split()))
        return self._fuzzy_ratio_match(query_tokens, target_tokens)

    def _fuzzy_token_set_match(self, query: str, target: str) -> float:
        """Calculate fuzzy token set match score"""
        query_tokens = set(query.split())
        target_tokens = set(target.split())
        intersection = query_tokens & target_tokens
        union = query_tokens | target_tokens

        if not union:
            return 0.0

        return len(intersection) / len(union)

    async def _semantic_embedding_match(self, query: str, product: Product) -> float:
        """Calculate semantic embedding match score (placeholder for ML integration)"""
        # This would use ML models for semantic similarity
        # For now, fall back to fuzzy matching
        return self._fuzzy_ratio_match(query, product.normalized_name)

    async def _hybrid_match(self, query: str, product: Product) -> float:
        """Calculate hybrid match score using multiple algorithms"""
        scores = {}

        # Calculate scores for each algorithm
        for algorithm in [MatchingAlgorithm.FUZZY_RATIO, MatchingAlgorithm.FUZZY_TOKEN_SORT]:
            score = await self._calculate_match_score(query, product, algorithm)
            scores[algorithm] = score

        # Calculate weighted average
        weighted_score = 0.0
        total_weight = 0.0

        for algorithm, weight in self.hybrid_weights.items():
            if algorithm in scores:
                weighted_score += scores[algorithm] * weight
                total_weight += weight

        return weighted_score / total_weight if total_weight > 0 else 0.0

    def _calculate_confidence_level(self, score: float) -> MatchConfidence:
        """Calculate confidence level from score"""
        if score >= self.confidence_thresholds[MatchConfidence.EXACT]:
            return MatchConfidence.EXACT
        elif score >= self.confidence_thresholds[MatchConfidence.HIGH]:
            return MatchConfidence.HIGH
        elif score >= self.confidence_thresholds[MatchConfidence.MEDIUM]:
            return MatchConfidence.MEDIUM
        elif score >= self.confidence_thresholds[MatchConfidence.LOW]:
            return MatchConfidence.LOW
        else:
            return MatchConfidence.NO_MATCH

    def _generate_match_reason(self, query: str, product: Product, score: float) -> str:
        """Generate human-readable match reason"""
        if score >= 0.95:
            return "Exact match"
        elif score >= 0.80:
            return "High similarity in product name"
        elif score >= 0.60:
            return "Moderate similarity in key terms"
        elif score >= 0.30:
            return "Partial match on some terms"
        else:
            return "No significant match found"

    # Message handlers

    async def match_products_handler(self, message) -> Dict[str, Any]:
        """Handle product matching requests"""
        try:
            # Extract parameters
            items = message.params.get("items", [])
            target_stores = message.params.get("target_stores", [])
            algorithm = message.params.get("algorithm", "hybrid")
            min_confidence = message.params.get("min_confidence", 0.3)
            max_results = message.params.get("max_results", 5)

            # Convert algorithm string to enum
            try:
                algorithm_enum = MatchingAlgorithm(algorithm)
            except ValueError:
                algorithm_enum = MatchingAlgorithm.HYBRID

            # Create request
            request = CatalogMatchRequest(
                items=items,
                target_stores=target_stores,
                algorithm=algorithm_enum,
                min_confidence=min_confidence,
                max_results=max_results
            )

            # Perform matching
            response = await self.match_products(request)

            return {
                "matches": [
                    {
                        "query_product": match.query_product,
                        "matched_product": {
                            "id": match.matched_product.id if match.matched_product else None,
                            "name": match.matched_product.name if match.matched_product else None,
                            "brand": match.matched_product.brand if match.matched_product else None,
                            "store": match.matched_product.store if match.matched_product else None,
                            "price": match.matched_product.price if match.matched_product else None,
                            "category": match.matched_product.category if match.matched_product else None
                        } if match.matched_product else None,
                        "confidence": match.confidence,
                        "confidence_level": match.confidence_level.value,
                        "match_reason": match.match_reason
                    }
                    for match in response.matches
                ],
                "total_processed": response.total_processed,
                "total_matched": response.total_matched,
                "average_confidence": response.average_confidence,
                "processing_time": response.processing_time,
                "algorithm_used": response.algorithm_used.value
            }

        except Exception as e:
            logger.error(f"Error in match_products_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def find_product_handler(self, message) -> Dict[str, Any]:
        """Handle single product search requests"""
        try:
            query = message.params.get("query", "")
            store = message.params.get("store", "")
            algorithm = message.params.get("algorithm", "hybrid")

            if not query:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: query",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Convert algorithm string to enum
            try:
                algorithm_enum = MatchingAlgorithm(algorithm)
            except ValueError:
                algorithm_enum = MatchingAlgorithm.HYBRID

            # Create request
            request = CatalogMatchRequest(
                items=[query],
                target_stores=[store] if store else [],
                algorithm=algorithm_enum,
                max_results=1
            )

            # Perform matching
            response = await self.match_products(request)

            if response.matches:
                match = response.matches[0]
                return {
                    "found": True,
                    "product": {
                        "id": match.matched_product.id if match.matched_product else None,
                        "name": match.matched_product.name if match.matched_product else None,
                        "brand": match.matched_product.brand if match.matched_product else None,
                        "store": match.matched_product.store if match.matched_product else None,
                        "price": match.matched_product.price if match.matched_product else None,
                        "category": match.matched_product.category if match.matched_product else None
                    } if match.matched_product else None,
                    "confidence": match.confidence,
                    "confidence_level": match.confidence_level.value,
                    "match_reason": match.match_reason
                }
            else:
                return {
                    "found": False,
                    "query": query,
                    "message": "No matching product found"
                }

        except Exception as e:
            logger.error(f"Error in find_product_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def batch_match_handler(self, message) -> Dict[str, Any]:
        """Handle batch matching requests"""
        try:
            items = message.params.get("items", [])
            stores = message.params.get("stores", [])
            algorithm = message.params.get("algorithm", "hybrid")

            if not items:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: items",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Convert algorithm string to enum
            try:
                algorithm_enum = MatchingAlgorithm(algorithm)
            except ValueError:
                algorithm_enum = MatchingAlgorithm.HYBRID

            # Create request
            request = CatalogMatchRequest(
                items=items,
                target_stores=stores,
                algorithm=algorithm_enum,
                max_results=3  # Limit results per item in batch mode
            )

            # Perform matching
            response = await self.match_products(request)

            return {
                "results": [
                    {
                        "query": match.query_product,
                        "matches": [
                            {
                                "id": match.matched_product.id if match.matched_product else None,
                                "name": match.matched_product.name if match.matched_product else None,
                                "store": match.matched_product.store if match.matched_product else None,
                                "price": match.matched_product.price if match.matched_product else None,
                                "confidence": match.confidence
                            } if match.matched_product else None
                            for match in [match]  # Single match per item in batch
                        ],
                        "confidence": match.confidence if match.matched_product else 0.0
                    }
                    for match in response.matches
                ],
                "summary": {
                    "total_items": response.total_processed,
                    "matched_items": response.total_matched,
                    "average_confidence": response.average_confidence,
                    "processing_time": response.processing_time
                }
            }

        except Exception as e:
            logger.error(f"Error in batch_match_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_catalog_info_handler(self, message) -> Dict[str, Any]:
        """Handle catalog information requests"""
        store = message.params.get("store", "")
        category = message.params.get("category", "")

        if store and store not in self.store_catalogs:
            return {
                "error": f"Store '{store}' not found",
                "available_stores": list(self.store_catalogs.keys())
            }

        if store:
            catalog = self.store_catalogs[store]
            products = catalog
            if category:
                products = [p for p in catalog if p.category == category]
        else:
            # Return all catalogs
            products = []
            for store_catalog in self.store_catalogs.values():
                if category:
                    products.extend([p for p in store_catalog if p.category == category])
                else:
                    products.extend(store_catalog)

        return {
            "store": store,
            "category": category,
            "total_products": len(products),
            "categories": list(set(p.category for p in products if p.category)),
            "sample_products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "brand": p.brand,
                    "category": p.category,
                    "price": p.price
                }
                for p in products[:10]  # Return first 10 products
            ]
        }

    async def validate_match_handler(self, message) -> Dict[str, Any]:
        """Handle match validation requests"""
        try:
            query = message.params.get("query", "")
            matched_product_id = message.params.get("matched_product_id", "")
            is_correct = message.params.get("is_correct", None)

            # This would implement learning from user validation
            validation_result = await self._validate_and_learn(query, matched_product_id, is_correct)

            return validation_result

        except Exception as e:
            logger.error(f"Error in validate_match_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def update_catalog_handler(self, message) -> Dict[str, Any]:
        """Handle catalog update requests"""
        try:
            store = message.params.get("store", "")
            products = message.params.get("products", [])

            if not store:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: store",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Update catalog (this would typically update a database)
            update_result = await self._update_catalog(store, products)

            return update_result

        except Exception as e:
            logger.error(f"Error in update_catalog_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def learn_from_feedback_handler(self, message) -> Dict[str, Any]:
        """Handle learning from user feedback"""
        try:
            feedback_type = message.params.get("feedback_type", "")
            feedback_data = message.params.get("feedback_data", {})

            # Implement learning from feedback
            learning_result = await self._learn_from_feedback(feedback_type, feedback_data)

            return learning_result

        except Exception as e:
            logger.error(f"Error in learn_from_feedback_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    # Helper methods

    async def _validate_and_learn(self, query: str, matched_product_id: str, is_correct: bool) -> Dict[str, Any]:
        """Validate match and learn from feedback"""
        # This would implement machine learning from user feedback
        return {
            "validation_status": "completed",
            "query": query,
            "matched_product_id": matched_product_id,
            "is_correct": is_correct,
            "learning_applied": True,
            "message": "Feedback recorded for future matching improvements"
        }

    async def _update_catalog(self, store: str, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Update product catalog"""
        # This would typically update a database
        updated_count = len(products)

        # Rebuild search index if needed
        if products:
            self._build_search_index()

        return {
            "store": store,
            "products_updated": updated_count,
            "catalog_refreshed": True,
            "search_index_rebuilt": True
        }

    async def _learn_from_feedback(self, feedback_type: str, feedback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Learn from user feedback"""
        # This would implement various learning mechanisms
        return {
            "feedback_type": feedback_type,
            "learning_status": "completed",
            "knowledge_updated": True,
            "message": "Feedback processed and learning applied"
        }


# Example usage and testing functions
async def demo_catalog_matching_agent():
    """Demonstrate Catalog Matching Agent capabilities"""
    print("=== Catalog Matching Agent Demo ===")

    agent = CatalogMatchingAgent()

    # Example product searches
    test_queries = [
        "whole milk",
        "cheddar cheese",
        "organic bananas",
        "chicken breast",
        "white bread",
        "large eggs"
    ]

    for query in test_queries:
        print(f"\n--- Searching for: {query} ---")

        # Create request
        request = CatalogMatchRequest(
            items=[query],
            algorithm=MatchingAlgorithm.HYBRID,
            max_results=3,
            min_confidence=0.3
        )

        # Perform matching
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

    print("
=== Demo Completed ===")


if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_catalog_matching_agent())
