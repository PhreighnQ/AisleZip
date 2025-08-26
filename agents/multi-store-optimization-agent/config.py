"""
Configuration for Multi-Store Optimization Agent

This module provides configuration settings for the Multi-Store Optimization Agent,
including optimization algorithms, constraints, integration settings, and performance parameters.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class IntegrationMode(Enum):
    """Integration modes with other agents"""
    DIRECT_MCP = "direct_mcp"          # Direct MCP communication
    REST_API = "rest_api"              # REST API calls
    MESSAGE_QUEUE = "message_queue"    # Message queue (Redis/Kafka)
    MOCK_MODE = "mock_mode"            # Mock data for testing


class DataFreshness(Enum):
    """Data freshness requirements"""
    REAL_TIME = "real_time"            # < 1 minute
    NEAR_REAL_TIME = "near_real_time"  # < 5 minutes
    FRESH = "fresh"                    # < 15 minutes
    RECENT = "recent"                  # < 1 hour
    STALE_OK = "stale_ok"              # < 4 hours


@dataclass
class AgentIntegrationConfig:
    """Configuration for integration with other agents"""

    item_parser_agent: str = "item-parser-agent"
    catalog_matching_agent: str = "catalog-matching-agent"
    price_availability_agent: str = "price-availability-agent"
    routing_cost_agent: str = "routing-cost-agent"

    integration_mode: IntegrationMode = IntegrationMode.MOCK_MODE

    # MCP Configuration
    mcp_timeout_seconds: int = 30
    mcp_retry_attempts: int = 3
    mcp_retry_backoff: float = 1.0

    # REST API Configuration
    api_base_url: str = "http://localhost:8000"
    api_timeout_seconds: int = 30
    api_key: Optional[str] = None

    # Message Queue Configuration
    queue_host: str = "localhost"
    queue_port: int = 6379
    queue_db: int = 0
    queue_key_prefix: str = "groceryoptima:"

    # Data freshness requirements
    product_data_freshness: DataFreshness = DataFreshness.RECENT
    price_data_freshness: DataFreshness = DataFreshness.FRESH
    routing_data_freshness: DataFreshness = DataFreshness.NEAR_REAL_TIME

    # Request batching
    enable_request_batching: bool = True
    max_batch_size: int = 10
    batch_timeout_seconds: float = 5.0

    # Health checks
    enable_health_checks: bool = True
    health_check_interval_seconds: int = 60
    health_check_timeout_seconds: int = 10


@dataclass
class AlgorithmConfig:
    """Configuration for optimization algorithms"""

    # Available algorithms
    enabled_algorithms: List[str] = field(default_factory=lambda: [
        "greedy", "genetic_algorithm", "simulated_annealing", "dynamic_programming"
    ])

    # Default algorithm selection
    default_algorithm: str = "greedy"

    # Algorithm-specific parameters
    greedy: Dict[str, Any] = field(default_factory=lambda: {
        "max_iterations": 1000,
        "early_termination_threshold": 0.95
    })

    genetic_algorithm: Dict[str, Any] = field(default_factory=lambda: {
        "population_size": 50,
        "generations": 100,
        "mutation_rate": 0.1,
        "crossover_rate": 0.8,
        "tournament_size": 3,
        "elitism_rate": 0.1
    })

    simulated_annealing: Dict[str, Any] = field(default_factory=lambda: {
        "initial_temperature": 1000.0,
        "cooling_rate": 0.95,
        "min_temperature": 1.0,
        "max_iterations": 1000,
        "equilibrium_iterations": 10
    })

    dynamic_programming: Dict[str, Any] = field(default_factory=lambda: {
        "max_states": 10000,
        "pruning_threshold": 0.1,
        "memoization_enabled": True
    })

    # Hybrid algorithm configuration
    hybrid_algorithms: Dict[str, Any] = field(default_factory=lambda: {
        "greedy_genetic": {
            "greedy_weight": 0.7,
            "genetic_weight": 0.3,
            "switch_threshold": 0.8
        },
        "genetic_annealing": {
            "genetic_weight": 0.6,
            "annealing_weight": 0.4,
            "temperature_decay": 0.9
        }
    })

    # Performance limits
    max_computation_time_seconds: int = 30
    max_memory_usage_mb: int = 256
    max_iterations: int = 10000

    # Convergence criteria
    convergence_threshold: float = 0.001
    max_convergence_iterations: int = 100

    # Multi-objective optimization
    pareto_front_size: int = 10
    objective_weights: Dict[str, float] = field(default_factory=lambda: {
        "cost": 0.4,
        "time": 0.3,
        "convenience": 0.2,
        "environmental": 0.1
    })


@dataclass
class ConstraintConfig:
    """Configuration for optimization constraints"""

    # Constraint types
    supported_constraints: List[str] = field(default_factory=lambda: [
        "budget", "time_limit", "store_hours", "product_availability",
        "store_distance", "carrying_capacity", "dietary_restrictions",
        "brand_preferences", "environmental_impact", "parking_cost"
    ])

    # Default constraint settings
    default_constraint_weights: Dict[str, float] = field(default_factory=lambda: {
        "budget": 1.0,
        "time_limit": 0.8,
        "store_hours": 0.9,
        "product_availability": 1.0,
        "store_distance": 0.6,
        "carrying_capacity": 0.7,
        "dietary_restrictions": 1.0,
        "brand_preferences": 0.5,
        "environmental_impact": 0.4,
        "parking_cost": 0.3
    })

    # Hard vs soft constraints
    hard_constraints: List[str] = field(default_factory=lambda: [
        "budget", "product_availability", "dietary_restrictions"
    ])

    # Constraint validation
    enable_constraint_validation: bool = True
    constraint_violation_tolerance: float = 0.1

    # Budget constraints
    default_budget_buffer_percent: float = 10.0
    budget_constraint_strictness: str = "hard"  # hard, soft, flexible

    # Time constraints
    default_time_buffer_minutes: int = 30
    time_constraint_flexibility: str = "flexible"  # strict, flexible, ignore

    # Distance constraints
    max_store_distance_km: float = 50.0
    preferred_max_distance_km: float = 25.0

    # Product constraints
    min_product_availability_percent: float = 80.0
    max_substitute_distance: int = 2  # Levenshtein distance for substitutes

    # Environmental constraints
    max_carbon_footprint_kg: float = 10.0
    carbon_cost_per_kg: float = 0.05

    # Carrying capacity
    max_items_carried: int = 50
    max_weight_kg: float = 20.0
    max_volume_liters: float = 50.0


@dataclass
class ObjectiveConfig:
    """Configuration for optimization objectives"""

    # Supported objectives
    supported_objectives: List[str] = field(default_factory=lambda: [
        "minimum_cost", "minimum_time", "best_value", "environmental",
        "convenience", "multi_objective"
    ])

    # Objective priorities
    objective_priorities: Dict[str, int] = field(default_factory=lambda: {
        "minimum_cost": 1,
        "minimum_time": 2,
        "best_value": 3,
        "environmental": 4,
        "convenience": 5,
        "multi_objective": 6
    })

    # Multi-objective configuration
    multi_objective_enabled: bool = True
    pareto_optimization: bool = True
    max_pareto_solutions: int = 5

    # Objective weights for multi-objective optimization
    default_weights: Dict[str, float] = field(default_factory=lambda: {
        "cost": 0.35,
        "time": 0.30,
        "convenience": 0.20,
        "environmental": 0.10,
        "quality": 0.05
    })

    # Objective scaling
    normalize_objectives: bool = True
    objective_ranges: Dict[str, Dict[str, float]] = field(default_factory=lambda: {
        "cost": {"min": 0, "max": 500},
        "time": {"min": 0, "max": 240},  # 4 hours
        "convenience": {"min": 0, "max": 100},
        "environmental": {"min": 0, "max": 50},
        "quality": {"min": 0, "max": 10}
    })

    # Trade-off analysis
    enable_trade_off_analysis: bool = True
    trade_off_tolerance: float = 0.1
    max_trade_off_solutions: int = 10

    # Sensitivity analysis
    enable_sensitivity_analysis: bool = False
    sensitivity_variables: List[str] = field(default_factory=lambda: [
        "fuel_cost", "time_value", "environmental_cost"
    ])


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""

    # Processing limits
    max_concurrent_optimizations: int = 10
    max_optimization_time_seconds: int = 30
    max_memory_usage_mb: int = 256

    # Caching configuration
    enable_caching: bool = True
    cache_ttl_seconds: int = 300  # 5 minutes
    max_cache_entries: int = 1000

    # Algorithm performance tuning
    algorithm_timeout_seconds: int = 25
    early_termination_enabled: bool = True
    early_termination_threshold: float = 0.95

    # Batch processing
    enable_batch_processing: bool = True
    max_batch_size: int = 20
    batch_processing_timeout_seconds: float = 60.0

    # Parallel processing
    enable_parallel_processing: bool = True
    max_worker_threads: int = 4
    thread_pool_timeout_seconds: float = 30.0

    # Memory optimization
    enable_memory_optimization: bool = True
    max_cache_memory_mb: int = 100
    garbage_collection_interval: int = 60

    # I/O optimization
    enable_async_io: bool = True
    max_concurrent_api_calls: int = 20
    api_call_timeout_seconds: float = 10.0

    # Load balancing
    enable_load_balancing: bool = False
    load_balancing_strategy: str = "round_robin"  # round_robin, least_loaded, adaptive


@dataclass
class LearningConfig:
    """Configuration for machine learning and adaptation"""

    # Learning capabilities
    enable_learning: bool = True
    learning_data_retention_days: int = 90

    # User preference learning
    learn_user_preferences: bool = True
    preference_update_frequency: str = "daily"  # hourly, daily, weekly
    min_interactions_for_learning: int = 5

    # Algorithm performance learning
    algorithm_performance_tracking: bool = True
    algorithm_adaptation_enabled: bool = True
    performance_window_days: int = 7

    # Collaborative filtering
    collaborative_filtering: bool = False
    user_similarity_threshold: float = 0.7
    min_similar_users: int = 5

    # Recommendation engine
    enable_recommendations: bool = True
    recommendation_confidence_threshold: float = 0.6
    max_recommendations_per_request: int = 5

    # A/B testing
    enable_ab_testing: bool = False
    test_percentage: float = 0.1  # 10% of requests
    test_metrics: List[str] = field(default_factory=lambda: [
        "optimization_score", "user_satisfaction", "processing_time"
    ])

    # Feedback processing
    process_user_feedback: bool = True
    feedback_batch_size: int = 100
    feedback_processing_interval: int = 3600  # 1 hour

    # Model updates
    auto_update_models: bool = False
    model_update_interval_hours: int = 24
    model_accuracy_threshold: float = 0.85


@dataclass
class MultiStoreOptimizationConfig:
    """Main configuration for Multi-Store Optimization Agent"""

    # Component configurations
    agent_integration: AgentIntegrationConfig = field(default_factory=AgentIntegrationConfig)
    algorithm: AlgorithmConfig = field(default_factory=AlgorithmConfig)
    constraints: ConstraintConfig = field(default_factory=ConstraintConfig)
    objectives: ObjectiveConfig = field(default_factory=ObjectiveConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    learning: LearningConfig = field(default_factory=LearningConfig)

    # Agent settings
    agent_name: str = "multi-store-optimization-agent"
    version: str = "1.0.0"
    description: str = "Advanced multi-store shopping optimization agent"

    # Core settings
    max_products_per_request: int = 50
    max_stores_per_request: int = 20
    max_alternative_solutions: int = 5
    default_optimization_timeout: int = 30

    # Data quality settings
    require_product_data: bool = True
    require_store_data: bool = True
    allow_partial_solutions: bool = True
    partial_solution_threshold: float = 0.8

    # Result quality settings
    min_optimization_score: float = 0.5
    max_constraint_violations: int = 2
    result_confidence_threshold: float = 0.7

    # User experience settings
    provide_explanations: bool = True
    include_recommendations: bool = True
    show_alternatives: bool = True
    detailed_progress_updates: bool = False

    # Business rules
    enable_business_rules: bool = True
    business_rules: Dict[str, Any] = field(default_factory=lambda: {
        "max_stores_per_trip": 5,
        "min_products_per_store": 1,
        "max_trip_duration_hours": 4,
        "preferred_store_types": ["grocery", "specialty"],
        "avoid_empty_stores": True
    })


def load_config_from_env() -> MultiStoreOptimizationConfig:
    """Load configuration from environment variables"""
    config = MultiStoreOptimizationConfig()

    # Agent integration
    config.agent_integration.integration_mode = IntegrationMode(os.getenv("OPTIMIZATION_INTEGRATION_MODE", config.agent_integration.integration_mode.value))
    config.agent_integration.api_base_url = os.getenv("OPTIMIZATION_API_BASE_URL", config.agent_integration.api_base_url)
    config.agent_integration.mcp_timeout_seconds = int(os.getenv("OPTIMIZATION_MCP_TIMEOUT", config.agent_integration.mcp_timeout_seconds))

    # Algorithm configuration
    config.algorithm.default_algorithm = os.getenv("OPTIMIZATION_DEFAULT_ALGORITHM", config.algorithm.default_algorithm)
    config.algorithm.max_computation_time_seconds = int(os.getenv("OPTIMIZATION_MAX_TIME", config.algorithm.max_computation_time_seconds))

    # Constraint configuration
    config.constraints.default_budget_buffer_percent = float(os.getenv("OPTIMIZATION_BUDGET_BUFFER", config.constraints.default_budget_buffer_percent))
    config.constraints.max_store_distance_km = float(os.getenv("OPTIMIZATION_MAX_DISTANCE", config.constraints.max_store_distance_km))

    # Objective configuration
    config.objectives.normalize_objectives = os.getenv("OPTIMIZATION_NORMALIZE_OBJECTIVES", str(config.objectives.normalize_objectives)).lower() == "true"
    config.objectives.max_pareto_solutions = int(os.getenv("OPTIMIZATION_MAX_PARETO", config.objectives.max_pareto_solutions))

    # Performance configuration
    config.performance.enable_caching = os.getenv("OPTIMIZATION_CACHING", str(config.performance.enable_caching)).lower() == "true"
    config.performance.max_concurrent_optimizations = int(os.getenv("OPTIMIZATION_MAX_CONCURRENT", config.performance.max_concurrent_optimizations))

    # Learning configuration
    config.learning.enable_learning = os.getenv("OPTIMIZATION_LEARNING", str(config.learning.enable_learning)).lower() == "true"
    config.learning.enable_recommendations = os.getenv("OPTIMIZATION_RECOMMENDATIONS", str(config.learning.enable_recommendations)).lower() == "true"

    # Core settings
    config.max_products_per_request = int(os.getenv("OPTIMIZATION_MAX_PRODUCTS", config.max_products_per_request))
    config.max_stores_per_request = int(os.getenv("OPTIMIZATION_MAX_STORES", config.max_stores_per_request))

    return config


def load_config_from_file(file_path: str) -> MultiStoreOptimizationConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = MultiStoreOptimizationConfig()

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
        return MultiStoreOptimizationConfig()


def get_default_config() -> MultiStoreOptimizationConfig:
    """Get default configuration"""
    return MultiStoreOptimizationConfig()


def create_development_config() -> MultiStoreOptimizationConfig:
    """Create development configuration"""
    config = MultiStoreOptimizationConfig()

    # Development-specific settings
    config.agent_integration.integration_mode = IntegrationMode.MOCK_MODE
    config.algorithm.max_computation_time_seconds = 10
    config.performance.max_concurrent_optimizations = 3
    config.performance.enable_caching = True
    config.performance.cache_ttl_seconds = 60

    # Enable detailed logging for debugging
    config.performance.enable_memory_optimization = False

    # Disable advanced features in development
    config.learning.enable_learning = False
    config.learning.enable_recommendations = False
    config.objectives.enable_sensitivity_analysis = False

    # Relax constraints for testing
    config.constraints.constraint_violation_tolerance = 0.2
    config.max_products_per_request = 20
    config.max_stores_per_request = 10

    return config


def create_production_config() -> MultiStoreOptimizationConfig:
    """Create production configuration"""
    config = MultiStoreOptimizationConfig()

    # Production-specific settings
    config.agent_integration.integration_mode = IntegrationMode.DIRECT_MCP
    config.algorithm.max_computation_time_seconds = 30
    config.performance.max_concurrent_optimizations = 20
    config.performance.enable_caching = True
    config.performance.cache_ttl_seconds = 600

    # Enable all production features
    config.learning.enable_learning = True
    config.learning.enable_recommendations = True
    config.objectives.enable_sensitivity_analysis = False  # Enable if needed
    config.performance.enable_memory_optimization = True
    config.performance.enable_parallel_processing = True

    # Strict constraints for production
    config.constraints.constraint_violation_tolerance = 0.05
    config.max_products_per_request = 100
    config.max_stores_per_request = 50

    # Enable monitoring and health checks
    config.agent_integration.enable_health_checks = True

    return config


# Global configuration instance
_current_config: Optional[MultiStoreOptimizationConfig] = None


def get_config() -> MultiStoreOptimizationConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("MULTI_STORE_OPTIMIZATION_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: MultiStoreOptimizationConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: MultiStoreOptimizationConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate agent integration
    if config.agent_integration.integration_mode == IntegrationMode.REST_API and not config.agent_integration.api_base_url:
        issues.append("REST API mode requires api_base_url")

    if config.agent_integration.mcp_timeout_seconds <= 0:
        issues.append("MCP timeout must be positive")

    # Validate algorithm configuration
    if config.algorithm.max_computation_time_seconds <= 0:
        issues.append("Max computation time must be positive")

    if not config.algorithm.enabled_algorithms:
        issues.append("At least one algorithm must be enabled")

    if config.algorithm.default_algorithm not in config.algorithm.enabled_algorithms:
        issues.append("Default algorithm must be in enabled algorithms list")

    # Validate constraint configuration
    if config.constraints.default_budget_buffer_percent < 0:
        issues.append("Budget buffer percent cannot be negative")

    if config.constraints.max_store_distance_km <= 0:
        issues.append("Max store distance must be positive")

    # Validate objective configuration
    if config.objectives.normalize_objectives and not config.objectives.objective_ranges:
        issues.append("Objective ranges required when normalization is enabled")

    # Validate performance configuration
    if config.performance.max_concurrent_optimizations <= 0:
        issues.append("Max concurrent optimizations must be positive")

    if config.performance.max_optimization_time_seconds <= 0:
        issues.append("Max optimization time must be positive")

    if config.performance.enable_caching and config.performance.cache_ttl_seconds <= 0:
        issues.append("Cache TTL must be positive when caching is enabled")

    # Validate learning configuration
    if config.learning.enable_learning and config.learning.min_interactions_for_learning <= 0:
        issues.append("Min interactions for learning must be positive")

    # Validate core settings
    if config.max_products_per_request <= 0:
        issues.append("Max products per request must be positive")

    if config.max_stores_per_request <= 0:
        issues.append("Max stores per request must be positive")

    if config.max_alternative_solutions <= 0:
        issues.append("Max alternative solutions must be positive")

    if not 0 <= config.result_confidence_threshold <= 1:
        issues.append("Result confidence threshold must be between 0 and 1")

    return issues


# Configuration utilities
def save_config_to_file(config: MultiStoreOptimizationConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'agent_name': config.agent_name,
        'version': config.version,
        'description': config.description,
        'max_products_per_request': config.max_products_per_request,
        'max_stores_per_request': config.max_stores_per_request,
        'max_alternative_solutions': config.max_alternative_solutions,
        'default_optimization_timeout': config.default_optimization_timeout,
        'require_product_data': config.require_product_data,
        'require_store_data': config.require_store_data,
        'allow_partial_solutions': config.allow_partial_solutions,
        'partial_solution_threshold': config.partial_solution_threshold,
        'min_optimization_score': config.min_optimization_score,
        'max_constraint_violations': config.max_constraint_violations,
        'result_confidence_threshold': config.result_confidence_threshold,
        'provide_explanations': config.provide_explanations,
        'include_recommendations': config.include_recommendations,
        'show_alternatives': config.show_alternatives,
        'detailed_progress_updates': config.detailed_progress_updates,
        'enable_business_rules': config.enable_business_rules,
        'business_rules': config.business_rules,

        # Agent integration
        'agent_integration': {
            'item_parser_agent': config.agent_integration.item_parser_agent,
            'catalog_matching_agent': config.agent_integration.catalog_matching_agent,
            'price_availability_agent': config.agent_integration.price_availability_agent,
            'routing_cost_agent': config.agent_integration.routing_cost_agent,
            'integration_mode': config.agent_integration.integration_mode.value,
            'mcp_timeout_seconds': config.agent_integration.mcp_timeout_seconds,
            'api_base_url': config.agent_integration.api_base_url,
            'product_data_freshness': config.agent_integration.product_data_freshness.value,
            'price_data_freshness': config.agent_integration.price_data_freshness.value,
            'routing_data_freshness': config.agent_integration.routing_data_freshness.value,
            'enable_request_batching': config.agent_integration.enable_request_batching,
            'max_batch_size': config.agent_integration.max_batch_size,
            'enable_health_checks': config.agent_integration.enable_health_checks
        },

        # Algorithm configuration
        'algorithm': {
            'enabled_algorithms': config.algorithm.enabled_algorithms,
            'default_algorithm': config.algorithm.default_algorithm,
            'max_computation_time_seconds': config.algorithm.max_computation_time_seconds,
            'max_memory_usage_mb': config.algorithm.max_memory_usage_mb,
            'max_iterations': config.algorithm.max_iterations,
            'convergence_threshold': config.algorithm.convergence_threshold,
            'max_convergence_iterations': config.algorithm.max_convergence_iterations,
            'pareto_front_size': config.algorithm.pareto_front_size,
            'objective_weights': config.algorithm.objective_weights
        },

        # Constraints
        'constraints': {
            'supported_constraints': config.constraints.supported_constraints,
            'hard_constraints': config.constraints.hard_constraints,
            'enable_constraint_validation': config.constraints.enable_constraint_validation,
            'constraint_violation_tolerance': config.constraints.constraint_violation_tolerance,
            'default_budget_buffer_percent': config.constraints.default_budget_buffer_percent,
            'budget_constraint_strictness': config.constraints.budget_constraint_strictness,
            'default_time_buffer_minutes': config.constraints.default_time_buffer_minutes,
            'time_constraint_flexibility': config.constraints.time_constraint_flexibility,
            'max_store_distance_km': config.constraints.max_store_distance_km,
            'preferred_max_distance_km': config.constraints.preferred_max_distance_km,
            'min_product_availability_percent': config.constraints.min_product_availability_percent,
            'max_substitute_distance': config.constraints.max_substitute_distance,
            'max_carbon_footprint_kg': config.constraints.max_carbon_footprint_kg,
            'carbon_cost_per_kg': config.constraints.carbon_cost_per_kg,
            'max_items_carried': config.constraints.max_items_carried,
            'max_weight_kg': config.constraints.max_weight_kg,
            'max_volume_liters': config.constraints.max_volume_liters
        },

        # Performance
        'performance': {
            'max_concurrent_optimizations': config.performance.max_concurrent_optimizations,
            'max_optimization_time_seconds': config.performance.max_optimization_time_seconds,
            'max_memory_usage_mb': config.performance.max_memory_usage_mb,
            'enable_caching': config.performance.enable_caching,
            'cache_ttl_seconds': config.performance.cache_ttl_seconds,
            'max_cache_entries': config.performance.max_cache_entries,
            'enable_batch_processing': config.performance.enable_batch_processing,
            'max_batch_size': config.performance.max_batch_size,
            'enable_parallel_processing': config.performance.enable_parallel_processing,
            'max_worker_threads': config.performance.max_worker_threads,
            'enable_memory_optimization': config.performance.enable_memory_optimization,
            'max_cache_memory_mb': config.performance.max_cache_memory_mb,
            'enable_async_io': config.performance.enable_async_io,
            'max_concurrent_api_calls': config.performance.max_concurrent_api_calls,
            'enable_load_balancing': config.performance.enable_load_balancing,
            'load_balancing_strategy': config.performance.load_balancing_strategy
        },

        # Learning
        'learning': {
            'enable_learning': config.learning.enable_learning,
            'learning_data_retention_days': config.learning.learning_data_retention_days,
            'learn_user_preferences': config.learning.learn_user_preferences,
            'preference_update_frequency': config.learning.preference_update_frequency,
            'min_interactions_for_learning': config.learning.min_interactions_for_learning,
            'algorithm_performance_tracking': config.learning.algorithm_performance_tracking,
            'algorithm_adaptation_enabled': config.learning.algorithm_adaptation_enabled,
            'performance_window_days': config.learning.performance_window_days,
            'collaborative_filtering': config.learning.collaborative_filtering,
            'user_similarity_threshold': config.learning.user_similarity_threshold,
            'min_similar_users': config.learning.min_similar_users,
            'enable_recommendations': config.learning.enable_recommendations,
            'recommendation_confidence_threshold': config.learning.recommendation_confidence_threshold,
            'max_recommendations_per_request': config.learning.max_recommendations_per_request,
            'enable_ab_testing': config.learning.enable_ab_testing,
            'test_percentage': config.learning.test_percentage,
            'process_user_feedback': config.learning.process_user_feedback,
            'feedback_batch_size': config.learning.feedback_batch_size,
            'auto_update_models': config.learning.auto_update_models,
            'model_accuracy_threshold': config.learning.model_accuracy_threshold
        }
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: MultiStoreOptimizationConfig):
    """Print a summary of the configuration"""
    print("=== Multi-Store Optimization Agent Configuration ===")
    print(f"Agent: {config.agent_name} v{config.version}")
    print(f"Integration Mode: {config.agent_integration.integration_mode.value}")
    print(f"Default Algorithm: {config.algorithm.default_algorithm}")
    print(f"Max Products/Request: {config.max_products_per_request}")
    print(f"Max Stores/Request: {config.max_stores_per_request}")
    print(f"Max Computation Time: {config.algorithm.max_computation_time_seconds}s")
    print(f"Caching: {config.performance.enable_caching} (TTL: {config.performance.cache_ttl_seconds}s)")
    print(f"Max Concurrent: {config.performance.max_concurrent_optimizations}")
    print(f"Batch Processing: {config.performance.enable_batch_processing}")
    print(f"Learning: {config.learning.enable_learning}")
    print(f"Recommendations: {config.learning.enable_recommendations}")
    print(f"Enabled Algorithms: {len(config.algorithm.enabled_algorithms)}")
    print(f"Supported Constraints: {len(config.constraints.supported_constraints)}")
    print(f"Supported Objectives: {len(config.objectives.supported_objectives)}")
    print(f"Features: {sum([config.learning.enable_learning, config.learning.enable_recommendations, config.performance.enable_caching, config.performance.enable_batch_processing])}/4 enabled")
    print("=" * 60)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Multi-Store Optimization Agent configuration...")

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
