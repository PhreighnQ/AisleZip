"""
Configuration for Routing & Cost Agent

This module provides configuration settings for the Routing & Cost Agent,
including Google Maps API settings, cost factors, caching, and optimization parameters.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class MapsProvider(Enum):
    """Supported maps providers"""
    GOOGLE_MAPS = "google_maps"
    MAPBOX = "mapbox"
    HERE_MAPS = "here_maps"
    OPENSTREETMAP = "openstreetmap"
    MOCK_PROVIDER = "mock_provider"


class CacheBackend(Enum):
    """Cache backend options"""
    MEMORY = "memory"
    REDIS = "redis"
    DATABASE = "database"
    FILE = "file"


@dataclass
class MapsAPIConfig:
    """Configuration for Maps API integration"""

    provider: MapsProvider = MapsProvider.MOCK_PROVIDER
    api_key: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    base_url: Optional[str] = None
    timeout_seconds: int = 30
    retry_attempts: int = 3
    retry_backoff: float = 1.0
    rate_limit_per_minute: int = 50
    enabled: bool = True

    # Google Maps specific
    google_maps_premium_plan: bool = False
    google_maps_channel: Optional[str] = None

    # Provider-specific endpoints
    endpoints: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        # Set default endpoints based on provider
        if not self.endpoints:
            if self.provider == MapsProvider.GOOGLE_MAPS:
                self.endpoints = {
                    "directions": "https://maps.googleapis.com/maps/api/directions/json",
                    "distancematrix": "https://maps.googleapis.com/maps/api/distancematrix/json",
                    "geocoding": "https://maps.googleapis.com/maps/api/geocode/json",
                    "roads": "https://roads.googleapis.com/v1"
                }
            elif self.provider == MapsProvider.MAPBOX:
                self.endpoints = {
                    "directions": "https://api.mapbox.com/directions/v5/mapbox",
                    "matrix": "https://api.mapbox.com/directions-matrix/v1/mapbox"
                }
            else:
                # Mock provider or defaults
                self.endpoints = {
                    "directions": "mock://directions",
                    "distancematrix": "mock://distancematrix"
                }


@dataclass
class CostCalculationConfig:
    """Configuration for cost calculation factors"""

    # Fuel costs
    fuel_cost_per_liter: float = 1.50  # USD per liter
    fuel_efficiency_kmpl: float = 12.0  # kilometers per liter

    # Time valuation
    time_value_per_hour: float = 25.0  # USD per hour (opportunity cost)
    rush_hour_multiplier: float = 1.5  # Time value multiplier during rush hours

    # Infrastructure costs
    toll_cost_per_km: float = 0.10  # USD per kilometer
    parking_cost_per_hour: float = 2.0  # USD per hour

    # Vehicle ownership costs
    depreciation_per_km: float = 0.15  # USD per kilometer
    maintenance_per_km: float = 0.05  # USD per kilometer
    insurance_per_month: float = 150.0  # USD per month
    insurance_days_per_month: int = 30  # days per month for calculation

    # Environmental factors
    co2_emission_per_liter: float = 2.31  # kg CO2 per liter gasoline
    carbon_cost_per_kg: float = 0.05  # USD per kg CO2 (optional)

    # Regional variations
    region_multipliers: Dict[str, float] = field(default_factory=lambda: {
        "urban": 1.2,      # Higher costs in cities
        "suburban": 1.0,   # Baseline
        "rural": 0.8       # Lower costs in rural areas
    })

    # Transportation mode multipliers
    mode_cost_multipliers: Dict[str, float] = field(default_factory=lambda: {
        "driving": 1.0,      # Baseline
        "walking": 0.0,      # No vehicle costs
        "bicycling": 0.0,    # No vehicle costs
        "transit": 0.5       # Lower vehicle costs
    })


@dataclass
class OptimizationConfig:
    """Configuration for route optimization algorithms"""

    # Algorithm selection
    default_algorithm: str = "balanced"
    available_algorithms: List[str] = field(default_factory=lambda: [
        "nearest_neighbor", "genetic_algorithm", "simulated_annealing",
        "ant_colony", "greedy", "balanced"
    ])

    # Optimization parameters
    max_optimization_time: float = 10.0  # seconds
    population_size: int = 50  # For genetic algorithm
    generations: int = 100     # For genetic algorithm
    cooling_rate: float = 0.95  # For simulated annealing

    # Constraints
    max_stops_per_route: int = 10
    max_route_distance_km: float = 100.0
    max_route_time_hours: float = 4.0

    # Waypoint optimization
    optimize_waypoint_order: bool = True
    waypoint_chunk_size: int = 20  # For API limits
    max_alternatives: int = 3

    # Traffic consideration
    traffic_time_window: int = 3600  # seconds (1 hour)
    traffic_prediction_enabled: bool = True
    historical_traffic_data: bool = False

    # Cost vs time trade-offs
    time_importance_weight: float = 0.4
    cost_importance_weight: float = 0.4
    distance_importance_weight: float = 0.2


@dataclass
class CacheConfig:
    """Configuration for caching"""

    enabled: bool = True
    backend: CacheBackend = CacheBackend.MEMORY
    max_size: int = 1000  # Maximum number of cached routes
    default_ttl_seconds: int = 300  # 5 minutes default

    # TTL by route type
    route_ttl_seconds: int = 300     # 5 minutes
    traffic_ttl_seconds: int = 60    # 1 minute (more volatile)
    matrix_ttl_seconds: int = 600    # 10 minutes

    # Redis configuration (if backend is REDIS)
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    redis_key_prefix: str = "groceryoptima:routing:"

    # File cache configuration (if backend is FILE)
    cache_file_path: str = "cache/routes.json"
    compress_cache: bool = False

    # Cleanup configuration
    cleanup_interval_seconds: int = 300  # 5 minutes
    cleanup_batch_size: int = 100
    auto_cleanup: bool = True

    # Performance monitoring
    hit_rate_tracking: bool = True
    performance_logging: bool = False


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""

    # Concurrent processing
    max_concurrent_requests: int = 10
    request_timeout_seconds: int = 30
    connection_pool_size: int = 5

    # Batch processing
    enable_batch_processing: bool = True
    batch_size: int = 10
    batch_timeout_seconds: float = 30.0

    # Async processing
    use_async_processing: bool = True
    worker_pool_size: int = 4
    queue_size: int = 100

    # Memory management
    max_memory_usage_mb: int = 256
    garbage_collection_interval: int = 60

    # API optimization
    enable_request_deduplication: bool = True
    deduplication_window_seconds: int = 30

    # Load balancing
    enable_load_balancing: bool = False
    load_balancing_strategy: str = "round_robin"  # round_robin, least_loaded


@dataclass
class TrafficConfig:
    """Configuration for traffic data and prediction"""

    enabled: bool = True
    provider: str = "google_maps"  # google_maps, tom tom, here
    api_key: Optional[str] = None

    # Traffic data settings
    real_time_traffic: bool = True
    historical_traffic: bool = False
    traffic_prediction: bool = False

    # Update intervals
    traffic_update_interval: int = 300  # 5 minutes
    prediction_update_interval: int = 1800  # 30 minutes

    # Traffic thresholds
    light_traffic_threshold: float = 1.2  # 20% over normal
    moderate_traffic_threshold: float = 1.5  # 50% over normal
    heavy_traffic_threshold: float = 2.0   # 100% over normal

    # Rush hour configuration
    rush_hour_start: str = "07:00"
    rush_hour_end: str = "09:00"
    evening_rush_start: str = "16:00"
    evening_rush_end: str = "18:00"

    # Weekend configuration
    weekend_traffic_multiplier: float = 0.7  # Generally less traffic


@dataclass
class MonitoringConfig:
    """Configuration for monitoring and metrics"""

    enabled: bool = True
    metrics_namespace: str = "GroceryOptima/RoutingCost"
    metrics_interval_seconds: int = 60

    # Metrics to track
    track_request_metrics: bool = True
    track_performance_metrics: bool = True
    track_error_metrics: bool = True
    track_cache_metrics: bool = True
    track_cost_metrics: bool = True
    track_traffic_metrics: bool = True

    # CloudWatch configuration
    cloudwatch_enabled: bool = True
    cloudwatch_region: str = "us-east-1"

    # Health checks
    health_check_enabled: bool = True
    health_check_interval_seconds: int = 30
    health_check_endpoints: List[str] = field(default_factory=lambda: [
        "/health", "/status", "/metrics"
    ])

    # Alert thresholds
    alert_on_error_rate: float = 0.1  # 10% error rate
    alert_on_high_latency: float = 5.0  # 5 second average latency
    alert_on_low_cache_hit_rate: float = 0.5  # 50% cache hit rate

    # Logging
    log_level: str = "INFO"
    log_requests: bool = False  # Set to True for debugging
    log_responses: bool = False  # Set to True for debugging
    log_performance: bool = True
    log_errors: bool = True


@dataclass
class RoutingCostConfig:
    """Main configuration for Routing & Cost Agent"""

    # Component configurations
    maps_api: MapsAPIConfig = field(default_factory=MapsAPIConfig)
    cost_calculation: CostCalculationConfig = field(default_factory=CostCalculationConfig)
    optimization: OptimizationConfig = field(default_factory=OptimizationConfig)
    caching: CacheConfig = field(default_factory=CacheConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    traffic: TrafficConfig = field(default_factory=TrafficConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)

    # Agent settings
    agent_name: str = "routing-cost-agent"
    version: str = "1.0.0"
    description: str = "Intelligent routing and cost optimization agent"

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'google_maps_integration': True,
        'real_time_traffic': True,
        'cost_optimization': True,
        'multi_stop_routing': True,
        'alternative_routes': True,
        'traffic_prediction': False,  # Coming soon
        'historical_analysis': False, # Coming soon
        'environmental_impact': False, # Coming soon
        'parking_optimization': False, # Coming soon
        'toll_optimization': True,
        'batch_processing': True,
        'async_processing': True,
        'caching': True,
        'load_balancing': False,
        'health_monitoring': True
    })


def load_config_from_env() -> RoutingCostConfig:
    """Load configuration from environment variables"""
    config = RoutingCostConfig()

    # Maps API configuration
    if maps_provider := os.getenv("ROUTING_MAPS_PROVIDER"):
        try:
            config.maps_api.provider = MapsProvider(maps_provider)
        except ValueError:
            pass  # Keep default if invalid

    config.maps_api.api_key = os.getenv("ROUTING_GOOGLE_MAPS_API_KEY")
    config.maps_api.timeout_seconds = int(os.getenv("ROUTING_API_TIMEOUT", config.maps_api.timeout_seconds))
    config.maps_api.rate_limit_per_minute = int(os.getenv("ROUTING_API_RATE_LIMIT", config.maps_api.rate_limit_per_minute))

    # Cost calculation configuration
    config.cost_calculation.fuel_cost_per_liter = float(os.getenv("ROUTING_FUEL_COST_PER_LITER", config.cost_calculation.fuel_cost_per_liter))
    config.cost_calculation.fuel_efficiency_kmpl = float(os.getenv("ROUTING_FUEL_EFFICIENCY", config.cost_calculation.fuel_efficiency_kmpl))
    config.cost_calculation.time_value_per_hour = float(os.getenv("ROUTING_TIME_VALUE_PER_HOUR", config.cost_calculation.time_value_per_hour))

    # Optimization configuration
    config.optimization.default_algorithm = os.getenv("ROUTING_DEFAULT_ALGORITHM", config.optimization.default_algorithm)
    config.optimization.max_optimization_time = float(os.getenv("ROUTING_MAX_OPTIMIZATION_TIME", config.optimization.max_optimization_time))

    # Caching configuration
    config.caching.enabled = os.getenv("ROUTING_CACHING", str(config.caching.enabled)).lower() == "true"
    config.caching.max_size = int(os.getenv("ROUTING_CACHE_SIZE", config.caching.max_size))
    config.caching.default_ttl_seconds = int(os.getenv("ROUTING_CACHE_TTL", config.caching.default_ttl_seconds))

    if cache_backend := os.getenv("ROUTING_CACHE_BACKEND"):
        try:
            config.caching.backend = CacheBackend(cache_backend)
        except ValueError:
            pass

    # Performance configuration
    config.performance.max_concurrent_requests = int(os.getenv("ROUTING_MAX_CONCURRENT", config.performance.max_concurrent_requests))
    config.performance.batch_size = int(os.getenv("ROUTING_BATCH_SIZE", config.performance.batch_size))

    # Traffic configuration
    config.traffic.enabled = os.getenv("ROUTING_TRAFFIC_ENABLED", str(config.traffic.enabled)).lower() == "true"
    config.traffic.api_key = os.getenv("ROUTING_TRAFFIC_API_KEY")

    # Monitoring configuration
    config.monitoring.enabled = os.getenv("ROUTING_MONITORING", str(config.monitoring.enabled)).lower() == "true"
    config.monitoring.log_level = os.getenv("ROUTING_LOG_LEVEL", config.monitoring.log_level)

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"ROUTING_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> RoutingCostConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = RoutingCostConfig()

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
        return RoutingCostConfig()


def get_default_config() -> RoutingCostConfig:
    """Get default configuration"""
    return RoutingCostConfig()


def create_development_config() -> RoutingCostConfig:
    """Create development configuration"""
    config = RoutingCostConfig()

    # Development-specific settings
    config.monitoring.log_level = "DEBUG"
    config.monitoring.log_requests = True
    config.monitoring.log_responses = True

    config.maps_api.provider = MapsProvider.MOCK_PROVIDER
    config.maps_api.timeout_seconds = 10

    config.caching.default_ttl_seconds = 60  # 1 minute for faster testing
    config.performance.max_concurrent_requests = 5
    config.performance.batch_size = 5

    config.optimization.max_optimization_time = 5.0  # Faster optimization for testing

    config.traffic.enabled = False  # Disable traffic in development

    # Disable advanced features in development
    config.features['real_time_traffic'] = False
    config.features['traffic_prediction'] = False
    config.features['load_balancing'] = False

    return config


def create_production_config() -> RoutingCostConfig:
    """Create production configuration"""
    config = RoutingCostConfig()

    # Production-specific settings
    config.monitoring.log_level = "INFO"
    config.monitoring.log_requests = False
    config.monitoring.log_responses = False

    config.maps_api.provider = MapsProvider.GOOGLE_MAPS
    config.maps_api.timeout_seconds = 30
    config.maps_api.retry_attempts = 3

    config.caching.enabled = True
    config.caching.max_size = 5000
    config.caching.default_ttl_seconds = 600  # 10 minutes

    config.performance.max_concurrent_requests = 20
    config.performance.enable_batch_processing = True

    config.traffic.enabled = True
    config.traffic.real_time_traffic = True

    # Enable all production features
    config.features['google_maps_integration'] = True
    config.features['real_time_traffic'] = True
    config.features['cost_optimization'] = True
    config.features['multi_stop_routing'] = True
    config.features['alternative_routes'] = True
    config.features['batch_processing'] = True
    config.features['async_processing'] = True
    config.features['caching'] = True
    config.features['health_monitoring'] = True

    return config


# Global configuration instance
_current_config: Optional[RoutingCostConfig] = None


def get_config() -> RoutingCostConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("ROUTING_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: RoutingCostConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: RoutingCostConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate Maps API configuration
    if config.maps_api.provider == MapsProvider.GOOGLE_MAPS and not config.maps_api.api_key:
        issues.append("Google Maps API key required when using Google Maps provider")

    if config.maps_api.timeout_seconds <= 0:
        issues.append("API timeout must be positive")

    if config.maps_api.rate_limit_per_minute <= 0:
        issues.append("API rate limit must be positive")

    # Validate cost calculation configuration
    if config.cost_calculation.fuel_cost_per_liter <= 0:
        issues.append("Fuel cost per liter must be positive")

    if config.cost_calculation.fuel_efficiency_kmpl <= 0:
        issues.append("Fuel efficiency must be positive")

    if config.cost_calculation.time_value_per_hour < 0:
        issues.append("Time value per hour cannot be negative")

    # Validate optimization configuration
    if config.optimization.max_optimization_time <= 0:
        issues.append("Max optimization time must be positive")

    if config.optimization.population_size <= 0:
        issues.append("Population size must be positive")

    if config.optimization.max_stops_per_route <= 0:
        issues.append("Max stops per route must be positive")

    # Validate caching configuration
    if config.caching.enabled:
        if config.caching.max_size <= 0:
            issues.append("Cache max size must be positive")

        if config.caching.default_ttl_seconds <= 0:
            issues.append("Cache TTL must be positive")

    # Validate performance configuration
    if config.performance.max_concurrent_requests <= 0:
        issues.append("Max concurrent requests must be positive")

    if config.performance.request_timeout_seconds <= 0:
        issues.append("Request timeout must be positive")

    if config.performance.batch_size <= 0:
        issues.append("Batch size must be positive")

    # Validate traffic configuration
    if config.traffic.enabled and not config.traffic.api_key:
        issues.append("Traffic API key required when traffic is enabled")

    # Validate monitoring configuration
    if config.monitoring.enabled:
        if config.monitoring.metrics_interval_seconds <= 0:
            issues.append("Metrics interval must be positive")

    return issues


# Configuration utilities
def save_config_to_file(config: RoutingCostConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'agent_name': config.agent_name,
        'version': config.version,
        'description': config.description,
        'maps_api': {
            'provider': config.maps_api.provider.value,
            'timeout_seconds': config.maps_api.timeout_seconds,
            'rate_limit_per_minute': config.maps_api.rate_limit_per_minute
        },
        'cost_calculation': {
            'fuel_cost_per_liter': config.cost_calculation.fuel_cost_per_liter,
            'fuel_efficiency_kmpl': config.cost_calculation.fuel_efficiency_kmpl,
            'time_value_per_hour': config.cost_calculation.time_value_per_hour
        },
        'optimization': {
            'default_algorithm': config.optimization.default_algorithm,
            'max_optimization_time': config.optimization.max_optimization_time,
            'max_stops_per_route': config.optimization.max_stops_per_route
        },
        'caching': {
            'enabled': config.caching.enabled,
            'max_size': config.caching.max_size,
            'default_ttl_seconds': config.caching.default_ttl_seconds,
            'backend': config.caching.backend.value
        },
        'performance': {
            'max_concurrent_requests': config.performance.max_concurrent_requests,
            'batch_size': config.performance.batch_size,
            'request_timeout_seconds': config.performance.request_timeout_seconds
        },
        'traffic': {
            'enabled': config.traffic.enabled,
            'real_time_traffic': config.traffic.real_time_traffic
        },
        'monitoring': {
            'enabled': config.monitoring.enabled,
            'log_level': config.monitoring.log_level,
            'metrics_namespace': config.monitoring.metrics_namespace
        },
        'features': config.features
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: RoutingCostConfig):
    """Print a summary of the configuration"""
    print("=== Routing & Cost Agent Configuration ===")
    print(f"Agent: {config.agent_name} v{config.version}")
    print(f"Maps Provider: {config.maps_api.provider.value}")
    print(f"API Timeout: {config.maps_api.timeout_seconds}s")
    print(f"Fuel Cost: ${config.cost_calculation.fuel_cost_per_liter}/L")
    print(f"Fuel Efficiency: {config.cost_calculation.fuel_efficiency_kmpl} km/L")
    print(f"Time Value: ${config.cost_calculation.time_value_per_hour}/hr")
    print(f"Optimization Algorithm: {config.optimization.default_algorithm}")
    print(f"Caching: {config.caching.enabled} (TTL: {config.caching.default_ttl_seconds}s)")
    print(f"Max Concurrent Requests: {config.performance.max_concurrent_requests}")
    print(f"Batch Size: {config.performance.batch_size}")
    print(f"Traffic: {config.traffic.enabled}")
    print(f"Monitoring: {config.monitoring.enabled}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 50)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Routing & Cost Agent configuration...")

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
