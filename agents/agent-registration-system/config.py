"""
Configuration for Agent Registration System

This module provides configuration settings for the agent registration system,
including database connections, health monitoring, caching, and security settings.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


class HealthCheckStrategy:
    """Strategies for health checking agents"""
    HTTP = "http"
    TCP = "tcp"
    CUSTOM = "custom"


class LoadBalancingStrategy:
    """Strategies for load balancing across agent instances"""
    ROUND_ROBIN = "round_robin"
    LEAST_LOADED = "least_loaded"
    WEIGHTED = "weighted"
    RANDOM = "random"
    HEALTH_BASED = "health_based"


class CacheStrategy:
    """Strategies for caching agent information"""
    MEMORY = "memory"
    REDIS = "redis"
    DATABASE = "database"


@dataclass
class DatabaseConfig:
    """Database configuration for agent registration"""

    # Connection settings
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "groceryoptima"
    db_user: str = "groceryoptima_user"
    db_password: str = ""

    # Connection pool settings
    pool_min_size: int = 5
    pool_max_size: int = 20
    command_timeout: float = 30.0

    # Schema settings
    schema_name: str = "agents"
    create_schema_if_not_exists: bool = True

    # Backup and recovery
    enable_backups: bool = True
    backup_interval_hours: int = 24
    retention_days: int = 30


@dataclass
class HealthMonitoringConfig:
    """Configuration for health monitoring"""

    enabled: bool = True
    health_check_interval: int = 30  # seconds
    health_check_timeout: float = 10.0  # seconds
    unhealthy_threshold: int = 3  # consecutive failures
    recovery_attempts: int = 3
    recovery_interval_seconds: int = 60

    # Health check strategies
    primary_strategy: HealthCheckStrategy = HealthCheckStrategy.HTTP
    fallback_strategies: List[HealthCheckStrategy] = field(default_factory=lambda: [HealthCheckStrategy.TCP])

    # Health thresholds
    healthy_response_time_threshold: float = 2.0  # seconds
    degraded_response_time_threshold: float = 5.0  # seconds
    max_response_time_threshold: float = 10.0  # seconds

    # Circuit breaker settings
    enable_circuit_breaker: bool = True
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_recovery_timeout: int = 60
    circuit_breaker_monitoring_window: int = 300  # seconds


@dataclass
class LoadBalancingConfig:
    """Configuration for load balancing"""

    enabled: bool = True
    strategy: LoadBalancingStrategy = LoadBalancingStrategy.HEALTH_BASED
    enable_sticky_sessions: bool = False
    session_timeout_minutes: int = 30

    # Scoring weights for health-based strategy
    health_weight: float = 0.4
    load_weight: float = 0.3
    success_rate_weight: float = 0.2
    response_time_weight: float = 0.1

    # Instance selection settings
    max_instances_per_agent: int = 10
    min_healthy_instances: int = 1
    enable_instance_isolation: bool = True

    # Failover settings
    enable_failover: bool = True
    failover_timeout_seconds: float = 5.0
    max_failover_attempts: int = 3


@dataclass
class CacheConfig:
    """Configuration for caching"""

    enabled: bool = True
    strategy: CacheStrategy = CacheStrategy.MEMORY

    # Memory cache settings
    memory_cache_size: int = 1000  # entries
    memory_cache_ttl_seconds: int = 300  # 5 minutes

    # Redis cache settings
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    redis_key_prefix: str = "groceryoptima:agents:"
    redis_ttl_seconds: int = 300

    # Cache invalidation settings
    enable_auto_invalidation: bool = True
    invalidation_interval_seconds: int = 60
    enable_write_through: bool = True

    # Cache warming
    enable_cache_warming: bool = True
    cache_warming_interval_minutes: int = 15


@dataclass
class SecurityConfig:
    """Configuration for security settings"""

    # Authentication
    enable_authentication: bool = True
    enable_api_keys: bool = True
    enable_jwt_tokens: bool = True

    # API Key settings
    api_key_length: int = 32
    api_key_prefix: str = "gro_"
    api_key_expiry_days: int = 365

    # JWT settings
    jwt_secret_key: Optional[str] = None
    jwt_algorithm: str = "HS256"
    jwt_expiry_minutes: int = 60

    # Encryption
    enable_encryption: bool = True
    encryption_algorithm: str = "AES256"
    encryption_key: Optional[str] = None

    # Access control
    enable_access_control: bool = True
    enable_rate_limiting: bool = True
    rate_limit_per_minute: int = 100

    # Audit logging
    enable_audit_logging: bool = True
    audit_log_retention_days: int = 90
    audit_sensitive_data_masking: bool = True


@dataclass
class MetricsConfig:
    """Configuration for metrics collection"""

    enabled: bool = True
    collection_interval_seconds: int = 60

    # Metrics to collect
    collect_health_metrics: bool = True
    collect_performance_metrics: bool = True
    collect_usage_metrics: bool = True
    collect_error_metrics: bool = True

    # Storage settings
    metrics_retention_days: int = 30
    enable_metrics_aggregation: bool = True
    aggregation_interval_minutes: int = 5

    # Alerting
    enable_alerting: bool = True
    alert_on_unhealthy_agents: bool = True
    alert_on_high_error_rate: bool = True
    alert_on_low_success_rate: bool = True

    # Thresholds
    unhealthy_threshold: float = 0.8  # 80% of instances unhealthy
    high_error_rate_threshold: float = 0.1  # 10% error rate
    low_success_rate_threshold: float = 0.95  # 95% success rate


@dataclass
class NotificationConfig:
    """Configuration for notifications"""

    enabled: bool = False  # Disabled by default for demo

    # Email notifications
    enable_email_notifications: bool = False
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    notification_email: str = ""

    # Slack notifications
    enable_slack_notifications: bool = False
    slack_webhook_url: str = ""
    slack_channel: str = "#agent-alerts"

    # Webhook notifications
    enable_webhook_notifications: bool = False
    webhook_url: str = ""
    webhook_secret: str = ""

    # Notification types
    notify_on_agent_registration: bool = True
    notify_on_agent_unregistration: bool = True
    notify_on_health_change: bool = True
    notify_on_performance_issues: bool = True


@dataclass
class AgentRegistrationConfig:
    """Main configuration for Agent Registration System"""

    # Component configurations
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    health_monitoring: HealthMonitoringConfig = field(default_factory=HealthMonitoringConfig)
    load_balancing: LoadBalancingConfig = field(default_factory=LoadBalancingConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    metrics: MetricsConfig = field(default_factory=MetricsConfig)
    notifications: NotificationConfig = field(default_factory=NotificationConfig)

    # System settings
    system_name: str = "GroceryOptima Agent Registration System"
    version: str = "1.0.0"
    environment: str = "development"  # development, staging, production

    # Agent settings
    supported_agent_types: List[str] = field(default_factory=lambda: [
        "item_parser", "catalog_matching", "price_availability",
        "routing_cost", "multi_store_optimization", "store_integration",
        "orchestration", "analytics", "data_processing"
    ])

    max_agents_per_type: int = 10
    max_instances_per_agent: int = 5
    agent_registration_timeout_seconds: int = 30

    # Performance settings
    max_concurrent_health_checks: int = 50
    health_check_thread_pool_size: int = 10
    enable_async_health_checks: bool = True

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'agent_discovery': True,
        'health_monitoring': True,
        'load_balancing': True,
        'metrics_collection': True,
        'cache_management': True,
        'security_features': True,
        'notification_system': False,  # Disabled by default
        'auto_scaling': False,  # Coming soon
        'cross_region_support': False,  # Coming soon
        'federated_agents': False,  # Coming soon
        'ai_powered_optimization': False,  # Coming soon
        'predictive_health_monitoring': False,  # Coming soon
        'advanced_analytics': False  # Coming soon
    })


def load_config_from_env() -> AgentRegistrationConfig:
    """Load configuration from environment variables"""
    config = AgentRegistrationConfig()

    # Database configuration
    config.database.db_host = os.getenv("AGENT_REG_DB_HOST", config.database.db_host)
    config.database.db_port = int(os.getenv("AGENT_REG_DB_PORT", config.database.db_port))
    config.database.db_name = os.getenv("AGENT_REG_DB_NAME", config.database.db_name)
    config.database.db_user = os.getenv("AGENT_REG_DB_USER", config.database.db_user)
    config.database.db_password = os.getenv("AGENT_REG_DB_PASSWORD", config.database.db_password)

    # Health monitoring
    config.health_monitoring.enabled = os.getenv("AGENT_REG_HEALTH_ENABLED", str(config.health_monitoring.enabled)).lower() == "true"
    config.health_monitoring.health_check_interval = int(os.getenv("AGENT_REG_HEALTH_INTERVAL", config.health_monitoring.health_check_interval))

    # Load balancing
    config.load_balancing.enabled = os.getenv("AGENT_REG_LOAD_BALANCING_ENABLED", str(config.load_balancing.enabled)).lower() == "true"

    # Cache configuration
    config.cache.enabled = os.getenv("AGENT_REG_CACHE_ENABLED", str(config.cache.enabled)).lower() == "true"
    config.cache.memory_cache_ttl_seconds = int(os.getenv("AGENT_REG_CACHE_TTL", config.cache.memory_cache_ttl_seconds))

    # Redis configuration
    config.cache.redis_host = os.getenv("AGENT_REG_REDIS_HOST", config.cache.redis_host)
    config.cache.redis_port = int(os.getenv("AGENT_REG_REDIS_PORT", config.cache.redis_port))
    config.cache.redis_password = os.getenv("AGENT_REG_REDIS_PASSWORD")

    # Security configuration
    config.security.enable_authentication = os.getenv("AGENT_REG_SECURITY_ENABLED", str(config.security.enable_authentication)).lower() == "true"
    config.security.jwt_secret_key = os.getenv("AGENT_REG_JWT_SECRET")
    config.security.encryption_key = os.getenv("AGENT_REG_ENCRYPTION_KEY")

    # Metrics configuration
    config.metrics.enabled = os.getenv("AGENT_REG_METRICS_ENABLED", str(config.metrics.enabled)).lower() == "true"

    # Notifications
    config.notifications.enabled = os.getenv("AGENT_REG_NOTIFICATIONS_ENABLED", str(config.notifications.enabled)).lower() == "true"
    config.notifications.enable_email_notifications = os.getenv("AGENT_REG_EMAIL_NOTIFICATIONS", str(config.notifications.enable_email_notifications)).lower() == "true"
    config.notifications.notification_email = os.getenv("AGENT_REG_NOTIFICATION_EMAIL", config.notifications.notification_email)

    # System settings
    config.environment = os.getenv("AGENT_REG_ENVIRONMENT", config.environment)
    config.max_agents_per_type = int(os.getenv("AGENT_REG_MAX_AGENTS_PER_TYPE", config.max_agents_per_type))

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"AGENT_REG_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> AgentRegistrationConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = AgentRegistrationConfig()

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
        return AgentRegistrationConfig()


def get_default_config() -> AgentRegistrationConfig:
    """Get default configuration for development"""
    config = AgentRegistrationConfig()

    # Development-specific settings
    config.environment = "development"
    config.database.db_host = "localhost"
    config.database.db_name = "groceryoptima"
    config.database.db_user = "groceryoptima_user"
    config.database.db_password = "dev_password"

    # Enable all features for development
    for feature in config.features.keys():
        config.features[feature] = True

    # Relax limits for development
    config.max_agents_per_type = 20
    config.max_instances_per_agent = 10
    config.health_monitoring.health_check_interval = 60

    return config


def get_production_config() -> AgentRegistrationConfig:
    """Get production-ready configuration"""
    config = AgentRegistrationConfig()

    # Production settings
    config.environment = "production"

    # Strict security
    config.security.enable_authentication = True
    config.security.enable_encryption = True
    config.security.enable_audit_logging = True

    # Optimized performance
    config.database.pool_max_size = 50
    config.max_concurrent_health_checks = 100
    config.health_monitoring.health_check_interval = 30

    # Enable production features
    config.features['notification_system'] = True
    config.features['auto_scaling'] = False  # Not implemented yet
    config.features['cross_region_support'] = False  # Not implemented yet

    # Strict monitoring
    config.metrics.enabled = True
    config.metrics.enable_alerting = True

    return config


def validate_config(config: AgentRegistrationConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Database validation
    if not config.database.db_host:
        issues.append("Database host is required")

    if not config.database.db_name:
        issues.append("Database name is required")

    if config.database.pool_min_size > config.database.pool_max_size:
        issues.append("Pool min size cannot be greater than max size")

    # Health monitoring validation
    if config.health_monitoring.health_check_interval < 5:
        issues.append("Health check interval must be at least 5 seconds")

    if config.health_monitoring.health_check_timeout < 1:
        issues.append("Health check timeout must be at least 1 second")

    # Security validation
    if config.security.enable_authentication:
        if config.security.enable_jwt_tokens and not config.security.jwt_secret_key:
            issues.append("JWT secret key is required when JWT tokens are enabled")

        if config.security.enable_encryption and not config.security.encryption_key:
            issues.append("Encryption key is required when encryption is enabled")

    # Load balancing validation
    if config.load_balancing.health_weight + config.load_balancing.load_weight + \
       config.load_balancing.success_rate_weight + config.load_balancing.response_time_weight != 1.0:
        issues.append("Load balancing weights must sum to 1.0")

    # Cache validation
    if config.cache.enabled and config.cache.strategy == CacheStrategy.REDIS:
        if not config.cache.redis_host:
            issues.append("Redis host is required when using Redis cache")

    # Performance validation
    if config.max_concurrent_health_checks < 1:
        issues.append("Max concurrent health checks must be at least 1")

    if config.health_check_thread_pool_size < 1:
        issues.append("Health check thread pool size must be at least 1")

    return issues


def save_config_to_file(config: AgentRegistrationConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'system_name': config.system_name,
        'version': config.version,
        'environment': config.environment,
        'supported_agent_types': config.supported_agent_types,
        'max_agents_per_type': config.max_agents_per_type,
        'max_instances_per_agent': config.max_instances_per_agent,
        'agent_registration_timeout_seconds': config.agent_registration_timeout_seconds,
        'max_concurrent_health_checks': config.max_concurrent_health_checks,
        'health_check_thread_pool_size': config.health_check_thread_pool_size,
        'enable_async_health_checks': config.enable_async_health_checks,
        'features': config.features,

        # Database configuration
        'database': {
            'db_host': config.database.db_host,
            'db_port': config.database.db_port,
            'db_name': config.database.db_name,
            'pool_min_size': config.database.pool_min_size,
            'pool_max_size': config.database.pool_max_size,
            'command_timeout': config.database.command_timeout,
            'schema_name': config.database.schema_name,
            'create_schema_if_not_exists': config.database.create_schema_if_not_exists,
            'enable_backups': config.database.enable_backups,
            'backup_interval_hours': config.database.backup_interval_hours,
            'retention_days': config.database.retention_days
        },

        # Health monitoring configuration
        'health_monitoring': {
            'enabled': config.health_monitoring.enabled,
            'health_check_interval': config.health_monitoring.health_check_interval,
            'health_check_timeout': config.health_monitoring.health_check_timeout,
            'unhealthy_threshold': config.health_monitoring.unhealthy_threshold,
            'recovery_attempts': config.health_monitoring.recovery_attempts,
            'recovery_interval_seconds': config.health_monitoring.recovery_interval_seconds,
            'primary_strategy': config.health_monitoring.primary_strategy.value,
            'fallback_strategies': [s.value for s in config.health_monitoring.fallback_strategies],
            'healthy_response_time_threshold': config.health_monitoring.healthy_response_time_threshold,
            'degraded_response_time_threshold': config.health_monitoring.degraded_response_time_threshold,
            'max_response_time_threshold': config.health_monitoring.max_response_time_threshold,
            'enable_circuit_breaker': config.health_monitoring.enable_circuit_breaker,
            'circuit_breaker_failure_threshold': config.health_monitoring.circuit_breaker_failure_threshold,
            'circuit_breaker_recovery_timeout': config.health_monitoring.circuit_breaker_recovery_timeout,
            'circuit_breaker_monitoring_window': config.health_monitoring.circuit_breaker_monitoring_window
        },

        # Load balancing configuration
        'load_balancing': {
            'enabled': config.load_balancing.enabled,
            'strategy': config.load_balancing.strategy.value,
            'enable_sticky_sessions': config.load_balancing.enable_sticky_sessions,
            'session_timeout_minutes': config.load_balancing.session_timeout_minutes,
            'health_weight': config.load_balancing.health_weight,
            'load_weight': config.load_balancing.load_weight,
            'success_rate_weight': config.load_balancing.success_rate_weight,
            'response_time_weight': config.load_balancing.response_time_weight,
            'max_instances_per_agent': config.load_balancing.max_instances_per_agent,
            'min_healthy_instances': config.load_balancing.min_healthy_instances,
            'enable_instance_isolation': config.load_balancing.enable_instance_isolation,
            'enable_failover': config.load_balancing.enable_failover,
            'failover_timeout_seconds': config.load_balancing.failover_timeout_seconds,
            'max_failover_attempts': config.load_balancing.max_failover_attempts
        },

        # Cache configuration
        'cache': {
            'enabled': config.cache.enabled,
            'strategy': config.cache.strategy.value,
            'memory_cache_size': config.cache.memory_cache_size,
            'memory_cache_ttl_seconds': config.cache.memory_cache_ttl_seconds,
            'redis_host': config.cache.redis_host,
            'redis_port': config.cache.redis_port,
            'redis_db': config.cache.redis_db,
            'redis_key_prefix': config.cache.redis_key_prefix,
            'redis_ttl_seconds': config.cache.redis_ttl_seconds,
            'enable_auto_invalidation': config.cache.enable_auto_invalidation,
            'invalidation_interval_seconds': config.cache.invalidation_interval_seconds,
            'enable_write_through': config.cache.enable_write_through,
            'enable_cache_warming': config.cache.enable_cache_warming,
            'cache_warming_interval_minutes': config.cache.cache_warming_interval_minutes
        },

        # Security configuration
        'security': {
            'enable_authentication': config.security.enable_authentication,
            'enable_api_keys': config.security.enable_api_keys,
            'enable_jwt_tokens': config.security.enable_jwt_tokens,
            'api_key_length': config.security.api_key_length,
            'api_key_prefix': config.security.api_key_prefix,
            'api_key_expiry_days': config.security.api_key_expiry_days,
            'jwt_algorithm': config.security.jwt_algorithm,
            'jwt_expiry_minutes': config.security.jwt_expiry_minutes,
            'enable_encryption': config.security.enable_encryption,
            'encryption_algorithm': config.security.encryption_algorithm,
            'enable_access_control': config.security.enable_access_control,
            'enable_rate_limiting': config.security.enable_rate_limiting,
            'rate_limit_per_minute': config.security.rate_limit_per_minute,
            'enable_audit_logging': config.security.enable_audit_logging,
            'audit_log_retention_days': config.security.audit_log_retention_days,
            'audit_sensitive_data_masking': config.security.audit_sensitive_data_masking
        },

        # Metrics configuration
        'metrics': {
            'enabled': config.metrics.enabled,
            'collection_interval_seconds': config.metrics.collection_interval_seconds,
            'collect_health_metrics': config.metrics.collect_health_metrics,
            'collect_performance_metrics': config.metrics.collect_performance_metrics,
            'collect_usage_metrics': config.metrics.collect_usage_metrics,
            'collect_error_metrics': config.metrics.collect_error_metrics,
            'metrics_retention_days': config.metrics.metrics_retention_days,
            'enable_metrics_aggregation': config.metrics.enable_metrics_aggregation,
            'aggregation_interval_minutes': config.metrics.aggregation_interval_minutes,
            'enable_alerting': config.metrics.enable_alerting,
            'alert_on_unhealthy_agents': config.metrics.alert_on_unhealthy_agents,
            'alert_on_high_error_rate': config.metrics.alert_on_high_error_rate,
            'alert_on_low_success_rate': config.metrics.alert_on_low_success_rate,
            'unhealthy_threshold': config.metrics.unhealthy_threshold,
            'high_error_rate_threshold': config.metrics.high_error_rate_threshold,
            'low_success_rate_threshold': config.metrics.low_success_rate_threshold
        },

        # Notifications configuration
        'notifications': {
            'enabled': config.notifications.enabled,
            'enable_email_notifications': config.notifications.enable_email_notifications,
            'smtp_server': config.notifications.smtp_server,
            'smtp_port': config.notifications.smtp_port,
            'notification_email': config.notifications.notification_email,
            'enable_slack_notifications': config.notifications.enable_slack_notifications,
            'slack_channel': config.notifications.slack_channel,
            'enable_webhook_notifications': config.notifications.enable_webhook_notifications,
            'notify_on_agent_registration': config.notifications.notify_on_agent_registration,
            'notify_on_agent_unregistration': config.notifications.notify_on_agent_unregistration,
            'notify_on_health_change': config.notifications.notify_on_health_change,
            'notify_on_performance_issues': config.notifications.notify_on_performance_issues
        }
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: AgentRegistrationConfig):
    """Print a summary of the configuration"""
    print("=== Agent Registration System Configuration ===")
    print(f"System: {config.system_name} v{config.version}")
    print(f"Environment: {config.environment}")
    print(f"Database: {config.database.db_host}:{config.database.db_port}/{config.database.db_name}")
    print(f"Health Monitoring: {'Enabled' if config.health_monitoring.enabled else 'Disabled'}")
    print(f"Load Balancing: {'Enabled' if config.load_balancing.enabled else 'Disabled'}")
    print(f"Cache: {'Enabled' if config.cache.enabled else 'Disabled'} ({config.cache.strategy.value})")
    print(f"Security: {'Enabled' if config.security.enable_authentication else 'Disabled'}")
    print(f"Metrics: {'Enabled' if config.metrics.enabled else 'Disabled'}")
    print(f"Notifications: {'Enabled' if config.notifications.enabled else 'Disabled'}")
    print(f"Max Agents per Type: {config.max_agents_per_type}")
    print(f"Max Instances per Agent: {config.max_instances_per_agent}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 60)


# Configuration utilities
def create_development_config() -> AgentRegistrationConfig:
    """Create development configuration"""
    config = get_default_config()

    # Development-specific overrides
    config.environment = "development"
    config.health_monitoring.health_check_interval = 60
    config.cache.memory_cache_ttl_seconds = 60

    # Enable development-friendly features
    config.features['notification_system'] = False
    config.features['advanced_analytics'] = False

    return config


def create_staging_config() -> AgentRegistrationConfig:
    """Create staging configuration"""
    config = get_production_config()

    # Staging-specific overrides
    config.environment = "staging"
    config.database.db_name = "groceryoptima_staging"
    config.notifications.enabled = True

    # Enable staging features
    config.features['auto_scaling'] = False
    config.features['cross_region_support'] = False

    return config


def create_production_config() -> AgentRegistrationConfig:
    """Create production configuration"""
    config = get_production_config()

    # Production-specific overrides
    config.environment = "production"
    config.database.db_host = os.getenv("PROD_DB_HOST", "prod-db-cluster")
    config.database.db_user = os.getenv("PROD_DB_USER", "groceryoptima_prod")
    config.database.db_password = os.getenv("PROD_DB_PASSWORD", "")

    # Enable all security features
    config.security.enable_authentication = True
    config.security.enable_encryption = True
    config.security.enable_audit_logging = True

    # Enable production monitoring
    config.notifications.enabled = True
    config.metrics.enable_alerting = True

    return config


def create_config_from_environment() -> AgentRegistrationConfig:
    """Create configuration from environment variables"""
    environment = os.getenv("AGENT_REG_ENVIRONMENT", "development")

    if environment == "production":
        config = create_production_config()
    elif environment == "staging":
        config = create_staging_config()
    else:
        config = create_development_config()

    # Override with environment variables
    return load_config_from_env()


# Global configuration instance
_current_config: Optional[AgentRegistrationConfig] = None


def get_config() -> AgentRegistrationConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = create_config_from_environment()

        # Override with file if it exists
        config_file = os.getenv("AGENT_REG_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: AgentRegistrationConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Agent Registration System configuration...")

    # Development config
    dev_config = create_development_config()
    print_config_summary(dev_config)

    # Validate development config
    issues = validate_config(dev_config)
    if issues:
        print("Development config issues:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("Development config is valid!")

    # Production config
    prod_config = create_production_config()
    print("\nProduction Configuration:")
    print_config_summary(prod_config)

    # Validate production config
    issues = validate_config(prod_config)
    if issues:
        print("Production config issues:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("Production config is valid!")

    # Environment-based config
    env_config = create_config_from_environment()
    print("\nEnvironment Configuration:")
    print_config_summary(env_config)
