"""
Configuration for Price & Availability Agent

This module provides configuration settings for the Price & Availability Agent,
including API endpoints, rate limiting, caching, and performance settings.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class DataSource(Enum):
    """Supported data sources"""
    LIVE_API = "live_api"
    MOCK_API = "mock_api"
    CACHED_DATA = "cached_data"
    FALLBACK_DATA = "fallback_data"


class CacheStrategy(Enum):
    """Cache strategies"""
    LRU = "lru"  # Least Recently Used
    TTL = "ttl"  # Time To Live
    ADAPTIVE = "adaptive"  # Adaptive based on usage patterns


@dataclass
class APIConfig:
    """Configuration for individual store APIs"""

    store_name: str
    base_url: str
    api_key: Optional[str] = None
    client_secret: Optional[str] = None
    rate_limit_per_minute: int = 60
    timeout_seconds: int = 30
    retry_attempts: int = 3
    retry_delay: float = 1.0
    enabled: bool = True
    authentication_method: str = "bearer_token"  # bearer_token, api_key, oauth2
    endpoints: Dict[str, str] = field(default_factory=dict)
    headers: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        # Set default endpoints if not provided
        if not self.endpoints:
            self.endpoints = {
                "product_search": "/search",
                "product_details": "/products/{product_id}",
                "price_check": "/products/{product_id}/price",
                "availability_check": "/products/{product_id}/availability",
                "store_locations": "/stores",
                "categories": "/categories"
            }

        # Set default headers
        if not self.headers:
            self.headers = {
                "User-Agent": f"GroceryOptima-PriceAgent/1.0 ({self.store_name})",
                "Accept": "application/json",
                "Content-Type": "application/json"
            }


@dataclass
class RateLimitConfig:
    """Configuration for rate limiting"""

    global_rate_limit_per_minute: int = 1000
    per_store_rate_limit_per_minute: int = 100
    burst_limit: int = 50
    enable_queueing: bool = True
    queue_timeout_seconds: int = 60
    adaptive_rate_limiting: bool = True
    backoff_strategy: str = "exponential"  # linear, exponential, fixed
    backoff_multiplier: float = 2.0
    jitter_enabled: bool = True


@dataclass
class CacheConfig:
    """Configuration for caching"""

    enabled: bool = True
    strategy: CacheStrategy = CacheStrategy.TTL
    max_size: int = 10000  # Maximum number of cache entries
    default_ttl_seconds: int = 300  # 5 minutes default
    per_store_ttl_seconds: Dict[str, int] = field(default_factory=dict)
    compression_enabled: bool = False
    persistence_enabled: bool = False
    persistence_path: str = "cache/price_data.json"
    cleanup_interval_seconds: int = 600  # 10 minutes
    hit_rate_tracking: bool = True

    def __post_init__(self):
        # Set store-specific TTL if not provided
        if not self.per_store_ttl_seconds:
            self.per_store_ttl_seconds = {
                "walmart": 180,      # 3 minutes - frequent updates
                "target": 300,       # 5 minutes - moderate updates
                "safeway": 600,      # 10 minutes - slower updates
                "whole_foods": 900,  # 15 minutes - premium pricing
                "costco": 1800,      # 30 minutes - bulk pricing
                "amazon_fresh": 120, # 2 minutes - dynamic pricing
                "instacart": 60      # 1 minute - real-time delivery
            }


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""

    max_concurrent_requests: int = 20
    request_timeout_seconds: int = 30
    connection_pool_size: int = 10
    connection_keep_alive: bool = True
    connection_reuse: bool = True
    dns_cache_enabled: bool = True
    dns_cache_ttl: int = 300

    # Batch processing
    batch_size: int = 50
    max_batch_wait_time: float = 5.0
    enable_parallel_processing: bool = True
    worker_pool_size: int = 4

    # Circuit breaker
    circuit_breaker_enabled: bool = True
    failure_threshold: int = 5
    recovery_timeout_seconds: int = 60
    monitoring_window_seconds: int = 300

    # Load balancing
    load_balancing_enabled: bool = False
    load_balancing_strategy: str = "round_robin"  # round_robin, least_loaded, adaptive


@dataclass
class ErrorHandlingConfig:
    """Configuration for error handling and recovery"""

    retry_enabled: bool = True
    max_retry_attempts: int = 3
    retry_backoff_strategy: str = "exponential"
    retry_base_delay: float = 1.0
    retry_max_delay: float = 60.0
    retry_jitter_enabled: bool = True

    # Fallback mechanisms
    fallback_to_cache: bool = True
    fallback_to_mock_data: bool = False
    fallback_staleness_limit: int = 3600  # 1 hour

    # Error classification
    classify_errors: bool = True
    error_categories: Dict[str, List[str]] = field(default_factory=lambda: {
        "network": ["connection", "timeout", "dns", "ssl"],
        "api": ["rate_limit", "auth", "quota", "maintenance"],
        "data": ["not_found", "invalid_format", "parsing_error"],
        "system": ["memory", "cpu", "disk"]
    })

    # Alert thresholds
    alert_on_error_rate: float = 0.1  # 10% error rate
    alert_cooldown_seconds: int = 300  # 5 minutes


@dataclass
class MonitoringConfig:
    """Configuration for monitoring and metrics"""

    enabled: bool = True
    metrics_namespace: str = "GroceryOptima/PriceAvailability"
    metrics_interval_seconds: int = 60

    # Metrics to track
    track_request_metrics: bool = True
    track_error_metrics: bool = True
    track_performance_metrics: bool = True
    track_cache_metrics: bool = True
    track_api_metrics: bool = True

    # CloudWatch configuration
    cloudwatch_enabled: bool = True
    cloudwatch_region: str = "us-east-1"
    custom_metrics_enabled: bool = True

    # Health checks
    health_check_enabled: bool = True
    health_check_interval_seconds: int = 30
    health_check_timeout_seconds: int = 10
    health_check_endpoints: List[str] = field(default_factory=lambda: [
        "/health", "/status", "/metrics"
    ])

    # Logging
    log_level: str = "INFO"
    log_requests: bool = False  # Set to True for debugging
    log_responses: bool = False  # Set to True for debugging
    log_errors: bool = True
    log_performance: bool = True


@dataclass
class SecurityConfig:
    """Configuration for security settings"""

    ssl_verification: bool = True
    certificate_validation: bool = True
    allowed_domains: List[str] = field(default_factory=lambda: [
        "*.walmart.com", "*.target.com", "*.safeway.com",
        "*.wholefoods.com", "*.costco.com", "*.amazon.com",
        "*.instacart.com"
    ])

    # API key management
    api_key_rotation_enabled: bool = False
    api_key_rotation_interval_days: int = 30
    encrypt_api_keys: bool = True

    # Rate limiting protection
    enable_ip_whitelisting: bool = False
    allowed_ips: List[str] = field(default_factory=list)

    # Data protection
    encrypt_sensitive_data: bool = False
    data_retention_days: int = 90
    anonymize_user_data: bool = True


@dataclass
class PriceAvailabilityConfig:
    """Main configuration for Price & Availability Agent"""

    # Component configurations
    api_configs: Dict[str, APIConfig] = field(default_factory=dict)
    rate_limiting: RateLimitConfig = field(default_factory=RateLimitConfig)
    caching: CacheConfig = field(default_factory=CacheConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    error_handling: ErrorHandlingConfig = field(default_factory=ErrorHandlingConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)

    # Agent settings
    agent_name: str = "price-availability-agent"
    version: str = "1.0.0"
    description: str = "Real-time price and availability agent"

    # Data source configuration
    primary_data_source: DataSource = DataSource.LIVE_API
    fallback_data_sources: List[DataSource] = field(default_factory=lambda: [
        DataSource.CACHED_DATA, DataSource.MOCK_API
    ])

    # Store configurations
    supported_stores: List[str] = field(default_factory=lambda: [
        "walmart", "target", "safeway", "whole_foods", "costco",
        "kroger", "publix", "amazon_fresh", "instacart"
    ])

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'real_time_pricing': True,
        'availability_checking': True,
        'price_history_tracking': False,  # Coming soon
        'price_alerts': False,           # Coming soon
        'bulk_pricing': True,
        'cross_store_comparison': True,
        'intelligent_caching': True,
        'adaptive_rate_limiting': True,
        'circuit_breaker': True,
        'fallback_mechanisms': True,
        'batch_processing': True,
        'async_processing': True,
        'api_monitoring': True
    })

    def __post_init__(self):
        # Initialize API configurations for supported stores
        if not self.api_configs:
            self.api_configs = self._create_default_api_configs()

    def _create_default_api_configs(self) -> Dict[str, APIConfig]:
        """Create default API configurations for supported stores"""
        configs = {}

        # Walmart API configuration
        configs["walmart"] = APIConfig(
            store_name="walmart",
            base_url="https://api.walmart.com/v3",
            rate_limit_per_minute=100,
            timeout_seconds=30
        )

        # Target API configuration
        configs["target"] = APIConfig(
            store_name="target",
            base_url="https://api.target.com/v3",
            rate_limit_per_minute=50,
            timeout_seconds=30
        )

        # Safeway API configuration
        configs["safeway"] = APIConfig(
            store_name="safeway",
            base_url="https://api.safeway.com/v1",
            rate_limit_per_minute=30,
            timeout_seconds=30
        )

        # Whole Foods API configuration
        configs["whole_foods"] = APIConfig(
            store_name="whole_foods",
            base_url="https://api.wholefoods.com/v2",
            rate_limit_per_minute=20,
            timeout_seconds=30
        )

        # Costco API configuration
        configs["costco"] = APIConfig(
            store_name="costco",
            base_url="https://api.costco.com/v1",
            rate_limit_per_minute=25,
            timeout_seconds=30
        )

        # Other stores with mock configurations
        for store in ["kroger", "publix", "amazon_fresh", "instacart"]:
            configs[store] = APIConfig(
                store_name=store,
                base_url=f"https://api.{store.replace('_', '')}.com/v1",
                rate_limit_per_minute=10,
                timeout_seconds=30
            )

        return configs


def load_config_from_env() -> PriceAvailabilityConfig:
    """Load configuration from environment variables"""
    config = PriceAvailabilityConfig()

    # API Configurations
    for store in config.supported_stores:
        env_prefix = f"PRICE_AVAILABILITY_{store.upper()}_"

        if base_url := os.getenv(env_prefix + "BASE_URL"):
            if store in config.api_configs:
                config.api_configs[store].base_url = base_url

        if api_key := os.getenv(env_prefix + "API_KEY"):
            if store in config.api_configs:
                config.api_configs[store].api_key = api_key

        if rate_limit := os.getenv(env_prefix + "RATE_LIMIT"):
            if store in config.api_configs:
                config.api_configs[store].rate_limit_per_minute = int(rate_limit)

    # Rate Limiting
    config.rate_limiting.global_rate_limit_per_minute = int(os.getenv(
        "PRICE_AVAILABILITY_GLOBAL_RATE_LIMIT", config.rate_limiting.global_rate_limit_per_minute))

    # Caching
    config.caching.enabled = os.getenv("PRICE_AVAILABILITY_CACHING", str(config.caching.enabled)).lower() == "true"
    config.caching.max_size = int(os.getenv("PRICE_AVAILABILITY_CACHE_SIZE", config.caching.max_size))
    config.caching.default_ttl_seconds = int(os.getenv("PRICE_AVAILABILITY_CACHE_TTL", config.caching.default_ttl_seconds))

    # Performance
    config.performance.max_concurrent_requests = int(os.getenv(
        "PRICE_AVAILABILITY_MAX_CONCURRENT", config.performance.max_concurrent_requests))
    config.performance.batch_size = int(os.getenv("PRICE_AVAILABILITY_BATCH_SIZE", config.performance.batch_size))

    # Error Handling
    config.error_handling.retry_enabled = os.getenv("PRICE_AVAILABILITY_RETRY", str(config.error_handling.retry_enabled)).lower() == "true"
    config.error_handling.max_retry_attempts = int(os.getenv("PRICE_AVAILABILITY_MAX_RETRIES", config.error_handling.max_retry_attempts))

    # Monitoring
    config.monitoring.enabled = os.getenv("PRICE_AVAILABILITY_MONITORING", str(config.monitoring.enabled)).lower() == "true"
    config.monitoring.log_level = os.getenv("PRICE_AVAILABILITY_LOG_LEVEL", config.monitoring.log_level)

    # Security
    config.security.ssl_verification = os.getenv("PRICE_AVAILABILITY_SSL_VERIFY", str(config.security.ssl_verification)).lower() == "true"

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"PRICE_AVAILABILITY_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> PriceAvailabilityConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = PriceAvailabilityConfig()

        # Recursively update configuration from file data
        def update_config_recursive(config_obj, data_dict):
            for key, value in data.items():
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
        return PriceAvailabilityConfig()


def get_default_config() -> PriceAvailabilityConfig:
    """Get default configuration"""
    return PriceAvailabilityConfig()


def create_development_config() -> PriceAvailabilityConfig:
    """Create development configuration"""
    config = PriceAvailabilityConfig()

    # Development-specific settings
    config.monitoring.log_level = "DEBUG"
    config.monitoring.log_requests = True
    config.monitoring.log_responses = True

    config.caching.default_ttl_seconds = 60  # 1 minute for faster testing
    config.performance.max_concurrent_requests = 5
    config.performance.batch_size = 10

    config.error_handling.retry_enabled = False  # Disable retries for faster feedback
    config.rate_limiting.global_rate_limit_per_minute = 500  # Higher limit for testing

    # Use mock APIs in development
    config.primary_data_source = DataSource.MOCK_API
    config.fallback_data_sources = [DataSource.CACHED_DATA]

    # Disable advanced features in development
    config.features['adaptive_rate_limiting'] = False
    config.features['circuit_breaker'] = False
    config.features['api_monitoring'] = False

    return config


def create_production_config() -> PriceAvailabilityConfig:
    """Create production configuration"""
    config = PriceAvailabilityConfig()

    # Production-specific settings
    config.monitoring.log_level = "INFO"
    config.monitoring.log_requests = False
    config.monitoring.log_responses = False

    config.caching.enabled = True
    config.caching.compression_enabled = True
    config.caching.persistence_enabled = True

    config.error_handling.retry_enabled = True
    config.error_handling.classify_errors = True

    config.performance.enable_parallel_processing = True
    config.performance.load_balancing_enabled = True

    config.security.encrypt_sensitive_data = True
    config.security.ssl_verification = True

    # Enable all production features
    config.features['real_time_pricing'] = True
    config.features['availability_checking'] = True
    config.features['intelligent_caching'] = True
    config.features['adaptive_rate_limiting'] = True
    config.features['circuit_breaker'] = True
    config.features['fallback_mechanisms'] = True
    config.features['api_monitoring'] = True

    return config


# Global configuration instance
_current_config: Optional[PriceAvailabilityConfig] = None


def get_config() -> PriceAvailabilityConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("PRICE_AVAILABILITY_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: PriceAvailabilityConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: PriceAvailabilityConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate API configurations
    for store, api_config in config.api_configs.items():
        if not api_config.base_url:
            issues.append(f"API config for {store} missing base_url")

        if api_config.rate_limit_per_minute <= 0:
            issues.append(f"Rate limit for {store} must be positive")

        if api_config.timeout_seconds <= 0:
            issues.append(f"Timeout for {store} must be positive")

    # Validate rate limiting
    if config.rate_limiting.global_rate_limit_per_minute <= 0:
        issues.append("Global rate limit must be positive")

    if config.rate_limiting.per_store_rate_limit_per_minute <= 0:
        issues.append("Per-store rate limit must be positive")

    # Validate caching
    if config.caching.enabled:
        if config.caching.max_size <= 0:
            issues.append("Cache max size must be positive")

        if config.caching.default_ttl_seconds <= 0:
            issues.append("Cache TTL must be positive")

    # Validate performance
    if config.performance.max_concurrent_requests <= 0:
        issues.append("Max concurrent requests must be positive")

    if config.performance.request_timeout_seconds <= 0:
        issues.append("Request timeout must be positive")

    if config.performance.batch_size <= 0:
        issues.append("Batch size must be positive")

    # Validate error handling
    if config.error_handling.retry_enabled:
        if config.error_handling.max_retry_attempts <= 0:
            issues.append("Max retry attempts must be positive")

        if config.error_handling.retry_base_delay <= 0:
            issues.append("Retry base delay must be positive")

    # Validate monitoring
    if config.monitoring.enabled:
        if config.monitoring.metrics_interval_seconds <= 0:
            issues.append("Metrics interval must be positive")

    # Validate supported stores
    if not config.supported_stores:
        issues.append("Supported stores cannot be empty")

    for store in config.supported_stores:
        if store not in config.api_configs:
            issues.append(f"No API configuration found for supported store: {store}")

    return issues


# Configuration utilities
def save_config_to_file(config: PriceAvailabilityConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'agent_name': config.agent_name,
        'version': config.version,
        'description': config.description,
        'supported_stores': config.supported_stores,
        'primary_data_source': config.primary_data_source.value,
        'fallback_data_sources': [ds.value for ds in config.fallback_data_sources],
        'features': config.features,

        # Rate limiting
        'rate_limiting': {
            'global_rate_limit_per_minute': config.rate_limiting.global_rate_limit_per_minute,
            'per_store_rate_limit_per_minute': config.rate_limiting.per_store_rate_limit_per_minute,
            'enable_queueing': config.rate_limiting.enable_queueing
        },

        # Caching
        'caching': {
            'enabled': config.caching.enabled,
            'max_size': config.caching.max_size,
            'default_ttl_seconds': config.caching.default_ttl_seconds,
            'strategy': config.caching.strategy.value
        },

        # Performance
        'performance': {
            'max_concurrent_requests': config.performance.max_concurrent_requests,
            'batch_size': config.performance.batch_size,
            'request_timeout_seconds': config.performance.request_timeout_seconds
        },

        # Monitoring
        'monitoring': {
            'enabled': config.monitoring.enabled,
            'log_level': config.monitoring.log_level,
            'metrics_namespace': config.monitoring.metrics_namespace
        }
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: PriceAvailabilityConfig):
    """Print a summary of the configuration"""
    print("=== Price & Availability Agent Configuration ===")
    print(f"Agent: {config.agent_name} v{config.version}")
    print(f"Supported Stores: {len(config.supported_stores)}")
    print(f"Primary Data Source: {config.primary_data_source.value}")
    print(f"Global Rate Limit: {config.rate_limiting.global_rate_limit_per_minute}/min")
    print(f"Caching: {config.caching.enabled} (TTL: {config.caching.default_ttl_seconds}s)")
    print(f"Max Concurrent Requests: {config.performance.max_concurrent_requests}")
    print(f"Batch Size: {config.performance.batch_size}")
    print(f"Retry Enabled: {config.error_handling.retry_enabled}")
    print(f"Monitoring: {config.monitoring.enabled}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 55)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Price & Availability Agent configuration...")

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
