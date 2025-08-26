"""
Configuration for Catalog Matching Agent

This module provides configuration settings for the Catalog Matching Agent,
including matching algorithms, catalog sources, and performance settings.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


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
class MatchingConfig:
    """Configuration for matching algorithms"""

    # Algorithm selection
    default_algorithm: MatchingAlgorithm = MatchingAlgorithm.HYBRID
    available_algorithms: List[MatchingAlgorithm] = field(default_factory=lambda: [
        MatchingAlgorithm.FUZZY_RATIO,
        MatchingAlgorithm.FUZZY_PARTIAL,
        MatchingAlgorithm.FUZZY_TOKEN_SORT,
        MatchingAlgorithm.FUZZY_TOKEN_SET,
        MatchingAlgorithm.HYBRID,
        MatchingAlgorithm.EXACT_MATCH
    ])

    # Confidence thresholds
    confidence_thresholds: Dict[MatchConfidence, float] = field(default_factory=lambda: {
        MatchConfidence.EXACT: 0.95,
        MatchConfidence.HIGH: 0.80,
        MatchConfidence.MEDIUM: 0.60,
        MatchConfidence.LOW: 0.30,
        MatchConfidence.NO_MATCH: 0.0
    })

    # Hybrid algorithm weights
    hybrid_weights: Dict[MatchingAlgorithm, float] = field(default_factory=lambda: {
        MatchingAlgorithm.FUZZY_RATIO: 0.4,
        MatchingAlgorithm.FUZZY_TOKEN_SORT: 0.3,
        MatchingAlgorithm.SEMANTIC_EMBEDDING: 0.3
    })

    # Fuzzy matching parameters
    fuzzy_min_token_length: int = 3
    fuzzy_max_candidates: int = 100
    fuzzy_case_sensitive: bool = False

    # Semantic matching parameters
    semantic_model_name: str = "all-MiniLM-L6-v2"
    semantic_similarity_threshold: float = 0.7
    semantic_max_sequence_length: int = 512

    # Product normalization
    normalize_brand_names: bool = True
    normalize_product_sizes: bool = True
    remove_common_prefixes: bool = True
    expand_abbreviations: bool = True

    # Matching behavior
    prefer_exact_matches: bool = True
    include_size_variations: bool = True
    include_brand_variations: bool = True
    cross_store_matching: bool = True


@dataclass
class CatalogConfig:
    """Configuration for product catalogs"""

    # Catalog sources
    supported_stores: List[str] = field(default_factory=lambda: [
        'walmart', 'target', 'safeway', 'whole_foods', 'costco',
        'kroger', 'publix', 'meijer', 'stop_and_shop', 'wegmans'
    ])

    # Catalog update settings
    auto_update_catalogs: bool = True
    catalog_update_interval: int = 3600  # seconds
    catalog_cache_ttl: int = 7200  # seconds

    # Product data sources
    enable_api_integration: bool = False
    api_endpoints: Dict[str, str] = field(default_factory=dict)

    # Database configuration
    database_url: Optional[str] = None
    database_connection_pool_size: int = 10
    database_connection_timeout: int = 30

    # File-based catalog storage
    catalog_file_format: str = "json"
    catalog_storage_path: str = "data/catalogs"
    compress_catalog_files: bool = True

    # Product filtering
    min_product_price: float = 0.01
    max_product_price: float = 10000.0
    required_product_fields: List[str] = field(default_factory=lambda: [
        'id', 'name', 'price'
    ])

    # Category mapping
    standard_categories: Dict[str, List[str]] = field(default_factory=lambda: {
        'dairy': ['milk', 'cheese', 'yogurt', 'butter', 'cream', 'eggs', 'sour cream'],
        'produce': ['fruit', 'vegetable', 'apple', 'banana', 'lettuce', 'tomato', 'onion'],
        'meat': ['chicken', 'beef', 'pork', 'fish', 'turkey', 'bacon', 'sausage'],
        'bakery': ['bread', 'roll', 'bagel', 'cake', 'cookie', 'pie', 'muffin'],
        'pantry': ['rice', 'pasta', 'flour', 'sugar', 'salt', 'oil', 'canned goods'],
        'beverages': ['coffee', 'tea', 'juice', 'soda', 'water', 'wine', 'beer'],
        'frozen': ['ice cream', 'frozen pizza', 'frozen vegetables', 'frozen meals'],
        'snacks': ['chips', 'crackers', 'nuts', 'candy', 'popcorn', 'cookies'],
        'cleaning': ['soap', 'detergent', 'cleaner', 'paper towels', 'toilet paper'],
        'personal': ['shampoo', 'toothpaste', 'deodorant', 'lotion']
    })


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""

    # Caching configuration
    enable_caching: bool = True
    cache_backend: str = "memory"  # memory, redis, database
    cache_ttl: int = 3600  # seconds
    cache_max_size: int = 10000  # maximum cache entries

    # Batch processing
    batch_size: int = 50
    max_concurrent_requests: int = 10
    request_timeout: float = 30.0  # seconds

    # Search optimization
    enable_search_index: bool = True
    index_chunk_size: int = 1000
    search_timeout: float = 5.0  # seconds

    # Memory management
    max_memory_usage: int = 1024  # MB
    garbage_collection_interval: int = 300  # seconds

    # Async processing
    use_async_processing: bool = True
    worker_pool_size: int = 4

    # Rate limiting
    enable_rate_limiting: bool = True
    requests_per_minute: int = 1000


@dataclass
class LearningConfig:
    """Configuration for machine learning and adaptation"""

    # Learning settings
    enable_learning: bool = True
    learning_data_retention_days: int = 90
    min_learning_samples: int = 10

    # Feedback processing
    process_user_feedback: bool = True
    feedback_batch_size: int = 100
    feedback_processing_interval: int = 3600  # seconds

    # Model updates
    auto_update_models: bool = False
    model_update_interval: int = 86400  # seconds (24 hours)
    model_accuracy_threshold: float = 0.85

    # A/B testing
    enable_ab_testing: bool = False
    test_percentage: float = 0.1  # 10% of requests

    # Analytics
    track_matching_metrics: bool = True
    metrics_retention_days: int = 30


@dataclass
class CatalogMatchingConfig:
    """Main configuration for Catalog Matching Agent"""

    # Component configurations
    matching: MatchingConfig = field(default_factory=MatchingConfig)
    catalog: CatalogConfig = field(default_factory=CatalogConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    learning: LearningConfig = field(default_factory=LearningConfig)

    # Agent settings
    agent_name: str = "catalog-matching-agent"
    version: str = "1.0.0"
    description: str = "Intelligent product catalog matching agent"

    # Logging configuration
    log_level: str = "INFO"
    enable_structured_logging: bool = True
    log_to_file: bool = False
    log_file_path: str = "logs/catalog_matching.log"

    # Monitoring configuration
    enable_metrics: bool = True
    metrics_namespace: str = "GroceryOptima/CatalogMatching"
    metrics_interval: int = 60  # seconds

    # Security configuration
    enable_authentication: bool = False
    api_key_required: bool = False
    allowed_origins: List[str] = field(default_factory=lambda: ["*"])

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'fuzzy_matching': True,
        'semantic_matching': False,  # Requires ML models
        'cross_store_matching': True,
        'batch_processing': True,
        'real_time_updates': False,
        'product_learning': True,
        'api_integration': False,
        'advanced_analytics': False
    })


def load_config_from_env() -> CatalogMatchingConfig:
    """Load configuration from environment variables"""
    config = CatalogMatchingConfig()

    # Matching configuration
    if env_algorithm := os.getenv("CATALOG_MATCHING_DEFAULT_ALGORITHM"):
        try:
            config.matching.default_algorithm = MatchingAlgorithm(env_algorithm)
        except ValueError:
            pass  # Keep default if invalid

    config.matching.fuzzy_min_token_length = int(os.getenv("CATALOG_MATCHING_FUZZY_MIN_TOKEN", config.matching.fuzzy_min_token_length))
    config.matching.fuzzy_max_candidates = int(os.getenv("CATALOG_MATCHING_FUZZY_MAX_CANDIDATES", config.matching.fuzzy_max_candidates))

    # Catalog configuration
    if env_stores := os.getenv("CATALOG_MATCHING_SUPPORTED_STORES"):
        config.catalog.supported_stores = [store.strip() for store in env_stores.split(",")]

    config.catalog.auto_update_catalogs = os.getenv("CATALOG_MATCHING_AUTO_UPDATE", str(config.catalog.auto_update_catalogs)).lower() == "true"
    config.catalog.catalog_update_interval = int(os.getenv("CATALOG_MATCHING_UPDATE_INTERVAL", config.catalog.catalog_update_interval))

    # Performance configuration
    config.performance.enable_caching = os.getenv("CATALOG_MATCHING_CACHING", str(config.performance.enable_caching)).lower() == "true"
    config.performance.cache_ttl = int(os.getenv("CATALOG_MATCHING_CACHE_TTL", config.performance.cache_ttl))
    config.performance.batch_size = int(os.getenv("CATALOG_MATCHING_BATCH_SIZE", config.performance.batch_size))
    config.performance.max_concurrent_requests = int(os.getenv("CATALOG_MATCHING_MAX_CONCURRENT", config.performance.max_concurrent_requests))

    # Learning configuration
    config.learning.enable_learning = os.getenv("CATALOG_MATCHING_LEARNING", str(config.learning.enable_learning)).lower() == "true"
    config.learning.process_user_feedback = os.getenv("CATALOG_MATCHING_USER_FEEDBACK", str(config.learning.process_user_feedback)).lower() == "true"

    # Logging configuration
    config.log_level = os.getenv("CATALOG_MATCHING_LOG_LEVEL", config.log_level)
    config.enable_structured_logging = os.getenv("CATALOG_MATCHING_STRUCTURED_LOG", str(config.enable_structured_logging)).lower() == "true"
    config.log_to_file = os.getenv("CATALOG_MATCHING_LOG_TO_FILE", str(config.log_to_file)).lower() == "true"
    config.log_file_path = os.getenv("CATALOG_MATCHING_LOG_FILE", config.log_file_path)

    # Monitoring configuration
    config.enable_metrics = os.getenv("CATALOG_MATCHING_METRICS", str(config.enable_metrics)).lower() == "true"
    config.metrics_namespace = os.getenv("CATALOG_MATCHING_METRICS_NS", config.metrics_namespace)
    config.metrics_interval = int(os.getenv("CATALOG_MATCHING_METRICS_INTERVAL", config.metrics_interval))

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"CATALOG_MATCHING_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> CatalogMatchingConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = CatalogMatchingConfig()

        # Recursively update configuration from file data
        def update_config_recursive(config_obj, data_dict):
            for key, value in data_dict.items():
                if hasattr(config_obj, key):
                    if isinstance(value, dict):
                        # Handle nested configuration objects
                        nested_obj = getattr(config_obj, key)
                        if hasattr(nested_obj, '__dict__'):
                            update_config_recursive(nested_obj, value)
                        else:
                            setattr(config_obj, key, value)
                    else:
                        setattr(config_obj, key, value)

        update_config_recursive(config, data)

        return config

    except Exception as e:
        print(f"Error loading config from file {file_path}: {e}")
        return CatalogMatchingConfig()


def get_default_config() -> CatalogMatchingConfig:
    """Get default configuration"""
    return CatalogMatchingConfig()


def create_development_config() -> CatalogMatchingConfig:
    """Create development configuration"""
    config = CatalogMatchingConfig()

    # Development-specific settings
    config.log_level = "DEBUG"
    config.enable_structured_logging = False
    config.log_to_file = True
    config.log_file_path = "logs/catalog_matching_dev.log"

    config.performance.enable_caching = True
    config.performance.cache_ttl = 1800  # 30 minutes
    config.performance.batch_size = 10

    config.learning.enable_learning = False
    config.enable_metrics = False

    # Disable advanced features in development
    config.features['semantic_matching'] = False
    config.features['real_time_updates'] = False
    config.features['advanced_analytics'] = False

    return config


def create_production_config() -> CatalogMatchingConfig:
    """Create production configuration"""
    config = CatalogMatchingConfig()

    # Production-specific settings
    config.log_level = "INFO"
    config.enable_structured_logging = True
    config.log_to_file = True
    config.log_file_path = "/var/log/groceryoptima/catalog_matching.log"

    config.performance.enable_caching = True
    config.performance.cache_ttl = 7200  # 2 hours
    config.performance.batch_size = 100
    config.performance.max_concurrent_requests = 20

    config.catalog.auto_update_catalogs = True
    config.catalog.catalog_update_interval = 1800  # 30 minutes

    config.learning.enable_learning = True
    config.learning.process_user_feedback = True

    config.enable_metrics = True

    # Enable advanced features in production
    config.features['semantic_matching'] = True  # If ML models available
    config.features['real_time_updates'] = True
    config.features['advanced_analytics'] = True

    return config


# Global configuration instance
_current_config: Optional[CatalogMatchingConfig] = None


def get_config() -> CatalogMatchingConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("CATALOG_MATCHING_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: CatalogMatchingConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: CatalogMatchingConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate matching configuration
    if config.matching.fuzzy_min_token_length < 1:
        issues.append("fuzzy_min_token_length must be at least 1")

    if config.matching.fuzzy_max_candidates < 1:
        issues.append("fuzzy_max_candidates must be at least 1")

    if not 0.0 <= config.matching.semantic_similarity_threshold <= 1.0:
        issues.append("semantic_similarity_threshold must be between 0.0 and 1.0")

    # Validate confidence thresholds
    for confidence_level, threshold in config.matching.confidence_thresholds.items():
        if not 0.0 <= threshold <= 1.0:
            issues.append(f"{confidence_level.value} confidence threshold must be between 0.0 and 1.0")

    # Validate performance configuration
    if config.performance.batch_size <= 0:
        issues.append("batch_size must be positive")

    if config.performance.max_concurrent_requests <= 0:
        issues.append("max_concurrent_requests must be positive")

    if config.performance.request_timeout <= 0:
        issues.append("request_timeout must be positive")

    if config.performance.cache_ttl <= 0:
        issues.append("cache_ttl must be positive")

    # Validate catalog configuration
    if config.catalog.catalog_update_interval <= 0:
        issues.append("catalog_update_interval must be positive")

    if config.catalog.catalog_cache_ttl <= 0:
        issues.append("catalog_cache_ttl must be positive")

    if not config.catalog.supported_stores:
        issues.append("supported_stores cannot be empty")

    # Validate learning configuration
    if config.learning.enable_learning and config.learning.min_learning_samples <= 0:
        issues.append("min_learning_samples must be positive when learning is enabled")

    # Validate log file path
    if config.log_to_file and not config.log_file_path:
        issues.append("log_file_path required when log_to_file is enabled")

    # Validate metrics settings
    if config.enable_metrics and config.metrics_interval <= 0:
        issues.append("metrics_interval must be positive when metrics are enabled")

    return issues


# Configuration utilities
def save_config_to_file(config: CatalogMatchingConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'agent_name': config.agent_name,
        'version': config.version,
        'description': config.description,
        'log_level': config.log_level,
        'enable_structured_logging': config.enable_structured_logging,
        'log_to_file': config.log_to_file,
        'log_file_path': config.log_file_path,
        'enable_metrics': config.enable_metrics,
        'metrics_namespace': config.metrics_namespace,
        'metrics_interval': config.metrics_interval,
        'features': config.features
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: CatalogMatchingConfig):
    """Print a summary of the configuration"""
    print("=== Catalog Matching Agent Configuration ===")
    print(f"Agent: {config.agent_name} v{config.version}")
    print(f"Default Algorithm: {config.matching.default_algorithm.value}")
    print(f"Supported Stores: {len(config.catalog.supported_stores)}")
    print(f"Enable Caching: {config.performance.enable_caching}")
    print(f"Batch Size: {config.performance.batch_size}")
    print(f"Enable Learning: {config.learning.enable_learning}")
    print(f"Log Level: {config.log_level}")
    print(f"Metrics: {config.enable_metrics}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 50)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Catalog Matching Agent configuration...")

    # Default config
    default_config = get_default_config()
    print_config_summary(default_config)

    # Validate default config
    issues = validate_config(default_config)
    if issues:
        print("Configuration issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("Configuration is valid!")

    # Development config
    dev_config = create_development_config()
    print("\nDevelopment Configuration:")
    print_config_summary(dev_config)

    # Production config
    prod_config = create_production_config()
    print("\nProduction Configuration:")
    print_config_summary(prod_config)
