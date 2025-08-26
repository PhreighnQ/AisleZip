"""
Configuration for Agent Health Monitoring System

This module provides comprehensive configuration settings for the agent health
monitoring system, including health check strategies, recovery mechanisms,
alerting rules, and performance monitoring parameters.
"""

import os
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class MonitoringMode(Enum):
    """Monitoring operation modes"""
    ACTIVE = "active"      # Full monitoring with recovery
    PASSIVE = "passive"    # Monitoring only, no recovery
    DIAGNOSTIC = "diagnostic"  # Detailed monitoring for troubleshooting
    MAINTENANCE = "maintenance"  # Reduced monitoring during maintenance


class AlertAggregation(Enum):
    """Alert aggregation strategies"""
    INDIVIDUAL = "individual"  # Alert for each instance separately
    AGENT_LEVEL = "agent_level"  # Aggregate alerts by agent
    CLUSTER_LEVEL = "cluster_level"  # Aggregate alerts across cluster
    TIME_WINDOW = "time_window"  # Aggregate alerts within time windows


@dataclass
class HealthCheckConfig:
    """Configuration for health check execution"""

    # Execution settings
    enabled: bool = True
    monitoring_mode: MonitoringMode = MonitoringMode.ACTIVE
    check_interval_seconds: int = 30
    timeout_seconds: float = 10.0
    max_concurrent_checks: int = 50

    # Health status determination
    healthy_threshold: int = 2      # Consecutive successes to be healthy
    unhealthy_threshold: int = 3    # Consecutive failures to be unhealthy
    degraded_threshold: int = 1     # Consecutive issues to be degraded

    # Retry settings
    max_retry_attempts: int = 3
    retry_delay_seconds: float = 1.0
    exponential_backoff: bool = True

    # Agent-specific configurations
    agent_configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    # Default configurations by agent type
    default_configs: Dict[str, Dict[str, Any]] = field(default_factory=lambda: {
        "orchestration": {
            "strategy": "http",
            "endpoint_path": "/health",
            "timeout_seconds": 15.0,
            "interval_seconds": 30,
            "critical": True
        },
        "item_parser": {
            "strategy": "http",
            "endpoint_path": "/health",
            "timeout_seconds": 10.0,
            "interval_seconds": 60,
            "expected_response_pattern": "healthy"
        },
        "catalog_matching": {
            "strategy": "http",
            "endpoint_path": "/health",
            "timeout_seconds": 12.0,
            "interval_seconds": 45,
            "batch_size": 10
        },
        "price_availability": {
            "strategy": "tcp",
            "timeout_seconds": 8.0,
            "interval_seconds": 30,
            "rate_limit_check": True
        },
        "routing_cost": {
            "strategy": "http",
            "endpoint_path": "/health",
            "timeout_seconds": 10.0,
            "interval_seconds": 60,
            "quota_check": True
        },
        "multi_store_optimization": {
            "strategy": "http",
            "endpoint_path": "/health",
            "timeout_seconds": 15.0,
            "interval_seconds": 90,
            "performance_check": True
        },
        "store_integration": {
            "strategy": "custom",
            "timeout_seconds": 12.0,
            "interval_seconds": 45,
            "cart_check": True,
            "payment_check": True
        }
    })


@dataclass
class RecoveryConfig:
    """Configuration for recovery mechanisms"""

    enabled: bool = True
    auto_recovery: bool = True
    max_concurrent_recoveries: int = 5

    # Global recovery settings
    global_max_retry_attempts: int = 3
    global_retry_delay_seconds: float = 30.0
    global_escalation_timeout_seconds: int = 300

    # Circuit breaker settings
    enable_circuit_breaker: bool = True
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_recovery_timeout: int = 60
    circuit_breaker_monitoring_window: int = 300

    # Scaling settings
    enable_auto_scaling: bool = True
    scale_up_cooldown_seconds: int = 300
    scale_down_cooldown_seconds: int = 600
    min_instances_per_agent: int = 1
    max_instances_per_agent: int = 10

    # Recovery strategies by agent type
    agent_strategies: Dict[str, Dict[str, Any]] = field(default_factory=lambda: {
        "orchestration": {
            "strategy": "failover",
            "max_retry_attempts": 3,
            "priority": "critical"
        },
        "item_parser": {
            "strategy": "restart",
            "max_retry_attempts": 5,
            "graceful_shutdown": True
        },
        "catalog_matching": {
            "strategy": "restart",
            "max_retry_attempts": 3,
            "backup_index": True
        },
        "price_availability": {
            "strategy": "scale_up",
            "max_retry_attempts": 2,
            "load_threshold": 0.8
        },
        "routing_cost": {
            "strategy": "restart",
            "max_retry_attempts": 3,
            "cache_flush": True
        },
        "multi_store_optimization": {
            "strategy": "load_shedding",
            "max_retry_attempts": 2,
            "degradation_levels": ["reduce_precision", "limit_complexity", "queue_requests"]
        },
        "store_integration": {
            "strategy": "graceful_degradation",
            "max_retry_attempts": 3,
            "fallback_mode": "read_only"
        }
    })

    # Custom recovery functions
    custom_recovery_functions: Dict[str, Callable] = field(default_factory=dict)


@dataclass
class AlertConfig:
    """Configuration for alerting system"""

    enabled: bool = True
    max_active_alerts: int = 1000
    alert_retention_days: int = 7
    alert_aggregation: AlertAggregation = AlertAggregation.INDIVIDUAL
    aggregation_window_seconds: int = 300

    # Notification settings
    notification_channels: List[str] = field(default_factory=lambda: ["email"])
    notification_cooldown_seconds: int = 300
    emergency_channels: List[str] = field(default_factory=lambda: ["email", "sms"])

    # Email settings
    email_enabled: bool = True
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    email_from: str = "alerts@groceryoptima.com"
    email_recipients: List[str] = field(default_factory=list)

    # Slack settings
    slack_enabled: bool = False
    slack_webhook_url: str = ""
    slack_channel: str = "#agent-alerts"
    slack_username: str = "GroceryOptima Monitor"

    # SMS settings
    sms_enabled: bool = False
    sms_provider: str = "twilio"
    sms_account_sid: str = ""
    sms_auth_token: str = ""
    sms_from_number: str = ""
    sms_recipients: List[str] = field(default_factory=list)

    # Webhook settings
    webhook_enabled: bool = False
    webhook_url: str = ""
    webhook_secret: str = ""
    webhook_timeout_seconds: float = 5.0

    # Alert rules
    alert_rules: Dict[str, Dict[str, Any]] = field(default_factory=lambda: {
        "agent_unhealthy": {
            "name": "Agent Unhealthy",
            "description": "Agent instance is unhealthy",
            "severity": "high",
            "condition": {"health_status": "unhealthy"},
            "channels": ["email", "slack"],
            "cooldown_seconds": 300,
            "auto_resolve": False
        },
        "agent_degraded": {
            "name": "Agent Degraded",
            "description": "Agent instance is degraded",
            "severity": "medium",
            "condition": {"health_status": "degraded"},
            "channels": ["email"],
            "cooldown_seconds": 600,
            "auto_resolve": True,
            "auto_resolve_seconds": 1800
        },
        "high_error_rate": {
            "name": "High Error Rate",
            "description": "Agent has high error rate",
            "severity": "high",
            "condition": {"error_rate": {"gt": 0.1}},
            "channels": ["email", "slack"],
            "cooldown_seconds": 300,
            "aggregation": "agent_level"
        },
        "low_success_rate": {
            "name": "Low Success Rate",
            "description": "Agent has low success rate",
            "severity": "medium",
            "condition": {"success_rate": {"lt": 0.95}},
            "channels": ["email"],
            "cooldown_seconds": 600,
            "aggregation": "time_window"
        },
        "circuit_breaker_open": {
            "name": "Circuit Breaker Open",
            "description": "Circuit breaker opened for agent",
            "severity": "critical",
            "condition": {"circuit_breaker": "open"},
            "channels": ["email", "slack", "sms"],
            "cooldown_seconds": 60,
            "aggregation": "agent_level"
        },
        "response_time_spike": {
            "name": "Response Time Spike",
            "description": "Agent response time increased significantly",
            "severity": "medium",
            "condition": {"response_time_trend": {"increase_factor": 2.0}},
            "channels": ["email"],
            "cooldown_seconds": 900,
            "aggregation": "time_window"
        },
        "memory_usage_high": {
            "name": "High Memory Usage",
            "description": "Agent has high memory usage",
            "severity": "medium",
            "condition": {"memory_usage": {"gt": 85.0}},
            "channels": ["email"],
            "cooldown_seconds": 600
        },
        "cpu_usage_high": {
            "name": "High CPU Usage",
            "description": "Agent has high CPU usage",
            "severity": "medium",
            "condition": {"cpu_usage": {"gt": 90.0}},
            "channels": ["email", "slack"],
            "cooldown_seconds": 300
        },
        "recovery_failed": {
            "name": "Recovery Failed",
            "description": "Automatic recovery failed for agent",
            "severity": "high",
            "condition": {"recovery_attempts": {"exceeded": True}},
            "channels": ["email", "slack"],
            "cooldown_seconds": 300,
            "aggregation": "agent_level"
        },
        "scale_up_triggered": {
            "name": "Scale Up Triggered",
            "description": "Automatic scaling up triggered",
            "severity": "info",
            "condition": {"scale_action": "up"},
            "channels": ["email"],
            "cooldown_seconds": 1800,
            "aggregation": "cluster_level"
        }
    })


@dataclass
class PerformanceConfig:
    """Configuration for performance monitoring"""

    enabled: bool = True
    metrics_collection_interval_seconds: int = 60
    metrics_retention_days: int = 30

    # Metrics to collect
    collect_health_metrics: bool = True
    collect_performance_metrics: bool = True
    collect_usage_metrics: bool = True
    collect_error_metrics: bool = True
    collect_custom_metrics: bool = True

    # Performance thresholds
    response_time_warning_threshold: float = 2.0  # seconds
    response_time_critical_threshold: float = 5.0  # seconds
    error_rate_warning_threshold: float = 0.05    # 5%
    error_rate_critical_threshold: float = 0.1   # 10%
    memory_usage_warning_threshold: float = 80.0  # 80%
    memory_usage_critical_threshold: float = 90.0 # 90%
    cpu_usage_warning_threshold: float = 80.0     # 80%
    cpu_usage_critical_threshold: float = 95.0    # 95%

    # Predictive analytics
    enable_predictive_monitoring: bool = False
    prediction_window_minutes: int = 30
    failure_prediction_threshold: float = 0.7
    trend_analysis_window_hours: int = 24

    # Resource monitoring
    enable_system_resource_monitoring: bool = True
    resource_check_interval_seconds: int = 30
    enable_container_monitoring: bool = False
    container_metrics_endpoint: str = ""

    # Database performance monitoring
    enable_database_monitoring: bool = True
    database_metrics_interval_seconds: int = 300
    slow_query_threshold_seconds: float = 1.0

    # Cache performance monitoring
    enable_cache_monitoring: bool = True
    cache_metrics_interval_seconds: int = 60
    cache_hit_rate_warning_threshold: float = 0.8


@dataclass
class DashboardConfig:
    """Configuration for health monitoring dashboards"""

    enabled: bool = True
    dashboard_refresh_interval_seconds: int = 30
    dashboard_retention_days: int = 30

    # Dashboard components
    enable_health_overview: bool = True
    enable_performance_charts: bool = True
    enable_alert_timeline: bool = True
    enable_topology_view: bool = True
    enable_trend_analysis: bool = True

    # Web dashboard settings
    web_dashboard_enabled: bool = True
    web_dashboard_port: int = 8080
    web_dashboard_host: str = "localhost"
    web_dashboard_auth_required: bool = True

    # API settings
    api_enabled: bool = True
    api_port: int = 8081
    api_host: str = "localhost"
    api_cors_origins: List[str] = field(default_factory=lambda: ["http://localhost:3000"])

    # Export settings
    enable_metrics_export: bool = True
    export_formats: List[str] = field(default_factory=lambda: ["json", "csv", "prometheus"])
    export_interval_minutes: int = 5

    # Integration settings
    enable_cloudwatch_integration: bool = False
    cloudwatch_namespace: str = "GroceryOptima/HealthMonitoring"
    cloudwatch_region: str = "us-east-1"

    enable_datadog_integration: bool = False
    datadog_api_key: str = ""
    datadog_app_key: str = ""

    enable_new_relic_integration: bool = False
    new_relic_license_key: str = ""
    new_relic_app_name: str = "GroceryOptima Health Monitor"


@dataclass
class AgentHealthMonitoringConfig:
    """Main configuration for Agent Health Monitoring System"""

    # System settings
    system_name: str = "GroceryOptima Agent Health Monitoring System"
    version: str = "1.0.0"
    environment: str = "development"
    log_level: str = "INFO"

    # Component configurations
    health_check: HealthCheckConfig = field(default_factory=HealthCheckConfig)
    recovery: RecoveryConfig = field(default_factory=RecoveryConfig)
    alerting: AlertConfig = field(default_factory=AlertConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    dashboard: DashboardConfig = field(default_factory=DashboardConfig)

    # Monitoring settings
    monitoring_mode: MonitoringMode = MonitoringMode.ACTIVE
    monitoring_interval_seconds: int = 30
    enable_real_time_monitoring: bool = True
    enable_historical_analysis: bool = True

    # Data collection settings
    max_health_history_per_instance: int = 100
    max_metrics_history_per_instance: int = 1000
    data_cleanup_interval_hours: int = 24

    # Integration settings
    agent_registry_integration: bool = True
    agent_registry_endpoint: str = "http://localhost:8080"
    agent_registry_api_key: str = ""

    # Security settings
    enable_authentication: bool = True
    enable_encryption: bool = True
    encryption_key: Optional[str] = None
    enable_audit_logging: bool = True
    audit_log_retention_days: int = 90

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'health_monitoring': True,
        'auto_recovery': True,
        'alerting_system': True,
        'performance_monitoring': True,
        'predictive_analytics': False,
        'ai_powered_insights': False,
        'cross_region_monitoring': False,
        'federated_health_checks': False,
        'advanced_recovery_strategies': True,
        'custom_health_checks': True,
        'real_time_alerting': True,
        'historical_trend_analysis': True,
        'anomaly_detection': False,
        'automated_scaling': True,
        'circuit_breaker_protection': True,
        'graceful_degradation': True,
        'load_shedding': True,
        'multi_channel_notifications': True,
        'web_dashboard': True,
        'api_access': True,
        'metrics_export': True,
        'cloud_integrations': False,
        'custom_dashboards': True,
        'alert_aggregation': True,
        'escalation_policies': False,
        'on_call_rotation': False,
        'maintenance_mode': True,
        'diagnostic_mode': True
    })


def load_config_from_env() -> AgentHealthMonitoringConfig:
    """Load configuration from environment variables"""
    config = AgentHealthMonitoringConfig()

    # System settings
    config.environment = os.getenv("HEALTH_MONITOR_ENV", config.environment)
    config.log_level = os.getenv("HEALTH_MONITOR_LOG_LEVEL", config.log_level)

    # Monitoring settings
    config.monitoring_interval_seconds = int(os.getenv("HEALTH_MONITOR_INTERVAL", config.monitoring_interval_seconds))
    config.enable_real_time_monitoring = os.getenv("HEALTH_MONITOR_REALTIME", str(config.enable_real_time_monitoring)).lower() == "true"

    # Health check settings
    config.health_check.enabled = os.getenv("HEALTH_CHECK_ENABLED", str(config.health_check.enabled)).lower() == "true"
    config.health_check.check_interval_seconds = int(os.getenv("HEALTH_CHECK_INTERVAL", config.health_check.check_interval_seconds))
    config.health_check.timeout_seconds = float(os.getenv("HEALTH_CHECK_TIMEOUT", config.health_check.timeout_seconds))

    # Recovery settings
    config.recovery.enabled = os.getenv("RECOVERY_ENABLED", str(config.recovery.enabled)).lower() == "true"
    config.recovery.auto_recovery = os.getenv("AUTO_RECOVERY_ENABLED", str(config.recovery.auto_recovery)).lower() == "true"
    config.recovery.global_max_retry_attempts = int(os.getenv("RECOVERY_MAX_RETRIES", config.recovery.global_max_retry_attempts))

    # Alert settings
    config.alerting.enabled = os.getenv("ALERTING_ENABLED", str(config.alerting.enabled)).lower() == "true"
    config.alerting.email_enabled = os.getenv("EMAIL_ALERTS_ENABLED", str(config.alerting.email_enabled)).lower() == "true"
    config.alerting.email_recipients = os.getenv("EMAIL_RECIPIENTS", "").split(",") if os.getenv("EMAIL_RECIPIENTS") else []
    config.alerting.slack_enabled = os.getenv("SLACK_ALERTS_ENABLED", str(config.alerting.slack_enabled)).lower() == "true"
    config.alerting.slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL", config.alerting.slack_webhook_url)

    # Performance settings
    config.performance.enabled = os.getenv("PERFORMANCE_MONITORING", str(config.performance.enabled)).lower() == "true"
    config.performance.metrics_collection_interval_seconds = int(os.getenv("METRICS_INTERVAL", config.performance.metrics_collection_interval_seconds))

    # Dashboard settings
    config.dashboard.enabled = os.getenv("DASHBOARD_ENABLED", str(config.dashboard.enabled)).lower() == "true"
    config.dashboard.web_dashboard_port = int(os.getenv("DASHBOARD_PORT", config.dashboard.web_dashboard_port))

    # Integration settings
    config.agent_registry_endpoint = os.getenv("AGENT_REGISTRY_ENDPOINT", config.agent_registry_endpoint)
    config.agent_registry_api_key = os.getenv("AGENT_REGISTRY_API_KEY", config.agent_registry_api_key)

    # Security settings
    config.enable_authentication = os.getenv("AUTH_ENABLED", str(config.enable_authentication)).lower() == "true"
    config.enable_encryption = os.getenv("ENCRYPTION_ENABLED", str(config.enable_encryption)).lower() == "true"
    config.encryption_key = os.getenv("ENCRYPTION_KEY")

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"HEALTH_MONITOR_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> AgentHealthMonitoringConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = AgentHealthMonitoringConfig()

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
        return AgentHealthMonitoringConfig()


def get_default_config() -> AgentHealthMonitoringConfig:
    """Get default configuration for development"""
    config = AgentHealthMonitoringConfig()

    # Development-specific settings
    config.environment = "development"
    config.log_level = "DEBUG"
    config.monitoring_interval_seconds = 60  # Less frequent in development

    # Enable development-friendly features
    config.alerting.notification_channels = ["email"]  # Only email in development
    config.dashboard.web_dashboard_auth_required = False

    # Relax thresholds for development
    config.performance.response_time_warning_threshold = 5.0
    config.performance.error_rate_warning_threshold = 0.1

    return config


def get_production_config() -> AgentHealthMonitoringConfig:
    """Get production-ready configuration"""
    config = AgentHealthMonitoringConfig()

    # Production settings
    config.environment = "production"
    config.log_level = "INFO"
    config.monitoring_interval_seconds = 30

    # Enable all production features
    config.features['predictive_analytics'] = True
    config.features['anomaly_detection'] = True
    config.features['cloud_integrations'] = True
    config.features['escalation_policies'] = True

    # Strict alerting
    config.alerting.alert_aggregation = AlertAggregation.AGENT_LEVEL
    config.alerting.emergency_channels = ["email", "slack", "sms"]

    # Enhanced performance monitoring
    config.performance.enable_predictive_monitoring = True
    config.performance.enable_system_resource_monitoring = True
    config.performance.enable_database_monitoring = True

    # Enable all dashboard features
    config.dashboard.enable_cloudwatch_integration = True

    return config


def validate_config(config: AgentHealthMonitoringConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # System validation
    if config.monitoring_interval_seconds < 5:
        issues.append("Monitoring interval must be at least 5 seconds")

    # Health check validation
    if config.health_check.timeout_seconds < 1:
        issues.append("Health check timeout must be at least 1 second")

    if config.health_check.check_interval_seconds < 10:
        issues.append("Health check interval must be at least 10 seconds")

    if config.health_check.max_concurrent_checks < 1:
        issues.append("Max concurrent health checks must be at least 1")

    # Recovery validation
    if config.recovery.global_max_retry_attempts < 0:
        issues.append("Max retry attempts cannot be negative")

    if config.recovery.global_retry_delay_seconds < 0:
        issues.append("Retry delay cannot be negative")

    if config.recovery.max_concurrent_recoveries < 1:
        issues.append("Max concurrent recoveries must be at least 1")

    # Alert validation
    if config.alerting.max_active_alerts < 1:
        issues.append("Max active alerts must be at least 1")

    if config.alerting.notification_cooldown_seconds < 0:
        issues.append("Notification cooldown cannot be negative")

    # Email validation
    if config.alerting.email_enabled:
        if not config.alerting.smtp_server:
            issues.append("SMTP server is required when email is enabled")

        if not config.alerting.email_recipients:
            issues.append("Email recipients are required when email is enabled")

    # Slack validation
    if config.alerting.slack_enabled and not config.alerting.slack_webhook_url:
        issues.append("Slack webhook URL is required when Slack is enabled")

    # SMS validation
    if config.alerting.sms_enabled:
        if not config.alerting.sms_account_sid:
            issues.append("SMS account SID is required when SMS is enabled")

        if not config.alerting.sms_recipients:
            issues.append("SMS recipients are required when SMS is enabled")

    # Webhook validation
    if config.alerting.webhook_enabled and not config.alerting.webhook_url:
        issues.append("Webhook URL is required when webhook is enabled")

    # Performance validation
    if config.performance.metrics_collection_interval_seconds < 10:
        issues.append("Metrics collection interval must be at least 10 seconds")

    if config.performance.metrics_retention_days < 1:
        issues.append("Metrics retention must be at least 1 day")

    # Dashboard validation
    if config.dashboard.web_dashboard_enabled:
        if config.dashboard.web_dashboard_port < 1024 or config.dashboard.web_dashboard_port > 65535:
            issues.append("Web dashboard port must be between 1024 and 65535")

    if config.dashboard.api_enabled:
        if config.dashboard.api_port < 1024 or config.dashboard.api_port > 65535:
            issues.append("API port must be between 1024 and 65535")

    # Security validation
    if config.enable_authentication and config.enable_encryption and not config.encryption_key:
        issues.append("Encryption key is required when both authentication and encryption are enabled")

    # Feature validation
    if config.features.get('predictive_analytics') and not config.performance.enabled:
        issues.append("Performance monitoring must be enabled for predictive analytics")

    if config.features.get('anomaly_detection') and not config.features.get('predictive_analytics'):
        issues.append("Predictive analytics must be enabled for anomaly detection")

    return issues


def save_config_to_file(config: AgentHealthMonitoringConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'system_name': config.system_name,
        'version': config.version,
        'environment': config.environment,
        'log_level': config.log_level,
        'monitoring_interval_seconds': config.monitoring_interval_seconds,
        'enable_real_time_monitoring': config.enable_real_time_monitoring,
        'enable_historical_analysis': config.enable_historical_analysis,
        'max_health_history_per_instance': config.max_health_history_per_instance,
        'max_metrics_history_per_instance': config.max_metrics_history_per_instance,
        'data_cleanup_interval_hours': config.data_cleanup_interval_hours,
        'agent_registry_integration': config.agent_registry_integration,
        'agent_registry_endpoint': config.agent_registry_endpoint,
        'enable_authentication': config.enable_authentication,
        'enable_encryption': config.enable_encryption,
        'enable_audit_logging': config.enable_audit_logging,
        'audit_log_retention_days': config.audit_log_retention_days,
        'features': config.features,

        # Health check configuration
        'health_check': {
            'enabled': config.health_check.enabled,
            'monitoring_mode': config.health_check.monitoring_mode.value,
            'check_interval_seconds': config.health_check.check_interval_seconds,
            'timeout_seconds': config.health_check.timeout_seconds,
            'max_concurrent_checks': config.health_check.max_concurrent_checks,
            'healthy_threshold': config.health_check.healthy_threshold,
            'unhealthy_threshold': config.health_check.unhealthy_threshold,
            'degraded_threshold': config.health_check.degraded_threshold,
            'max_retry_attempts': config.health_check.max_retry_attempts,
            'retry_delay_seconds': config.health_check.retry_delay_seconds,
            'exponential_backoff': config.health_check.exponential_backoff,
            'agent_configs': config.health_check.agent_configs,
            'default_configs': config.health_check.default_configs
        },

        # Recovery configuration
        'recovery': {
            'enabled': config.recovery.enabled,
            'auto_recovery': config.recovery.auto_recovery,
            'max_concurrent_recoveries': config.recovery.max_concurrent_recoveries,
            'global_max_retry_attempts': config.recovery.global_max_retry_attempts,
            'global_retry_delay_seconds': config.recovery.global_retry_delay_seconds,
            'global_escalation_timeout_seconds': config.recovery.global_escalation_timeout_seconds,
            'enable_circuit_breaker': config.recovery.enable_circuit_breaker,
            'circuit_breaker_failure_threshold': config.recovery.circuit_breaker_failure_threshold,
            'circuit_breaker_recovery_timeout': config.recovery.circuit_breaker_recovery_timeout,
            'circuit_breaker_monitoring_window': config.recovery.circuit_breaker_monitoring_window,
            'enable_auto_scaling': config.recovery.enable_auto_scaling,
            'scale_up_cooldown_seconds': config.recovery.scale_up_cooldown_seconds,
            'scale_down_cooldown_seconds': config.recovery.scale_down_cooldown_seconds,
            'min_instances_per_agent': config.recovery.min_instances_per_agent,
            'max_instances_per_agent': config.recovery.max_instances_per_agent,
            'agent_strategies': config.recovery.agent_strategies
        },

        # Alert configuration
        'alerting': {
            'enabled': config.alerting.enabled,
            'max_active_alerts': config.alerting.max_active_alerts,
            'alert_retention_days': config.alerting.alert_retention_days,
            'alert_aggregation': config.alerting.alert_aggregation.value,
            'aggregation_window_seconds': config.alerting.aggregation_window_seconds,
            'notification_channels': config.alerting.notification_channels,
            'notification_cooldown_seconds': config.alerting.notification_cooldown_seconds,
            'emergency_channels': config.alerting.emergency_channels,
            'email_enabled': config.alerting.email_enabled,
            'smtp_server': config.alerting.smtp_server,
            'smtp_port': config.alerting.smtp_port,
            'email_from': config.alerting.email_from,
            'email_recipients': config.alerting.email_recipients,
            'slack_enabled': config.alerting.slack_enabled,
            'slack_channel': config.alerting.slack_channel,
            'slack_username': config.alerting.slack_username,
            'sms_enabled': config.alerting.sms_enabled,
            'sms_provider': config.alerting.sms_provider,
            'sms_from_number': config.alerting.sms_from_number,
            'sms_recipients': config.alerting.sms_recipients,
            'webhook_enabled': config.alerting.webhook_enabled,
            'webhook_timeout_seconds': config.alerting.webhook_timeout_seconds,
            'alert_rules': config.alerting.alert_rules
        },

        # Performance configuration
        'performance': {
            'enabled': config.performance.enabled,
            'metrics_collection_interval_seconds': config.performance.metrics_collection_interval_seconds,
            'metrics_retention_days': config.performance.metrics_retention_days,
            'collect_health_metrics': config.performance.collect_health_metrics,
            'collect_performance_metrics': config.performance.collect_performance_metrics,
            'collect_usage_metrics': config.performance.collect_usage_metrics,
            'collect_error_metrics': config.performance.collect_error_metrics,
            'collect_custom_metrics': config.performance.collect_custom_metrics,
            'response_time_warning_threshold': config.performance.response_time_warning_threshold,
            'response_time_critical_threshold': config.performance.response_time_critical_threshold,
            'error_rate_warning_threshold': config.performance.error_rate_warning_threshold,
            'error_rate_critical_threshold': config.performance.error_rate_critical_threshold,
            'memory_usage_warning_threshold': config.performance.memory_usage_warning_threshold,
            'memory_usage_critical_threshold': config.performance.memory_usage_critical_threshold,
            'cpu_usage_warning_threshold': config.performance.cpu_usage_warning_threshold,
            'cpu_usage_critical_threshold': config.performance.cpu_usage_critical_threshold,
            'enable_predictive_monitoring': config.performance.enable_predictive_monitoring,
            'prediction_window_minutes': config.performance.prediction_window_minutes,
            'failure_prediction_threshold': config.performance.failure_prediction_threshold,
            'trend_analysis_window_hours': config.performance.trend_analysis_window_hours,
            'enable_system_resource_monitoring': config.performance.enable_system_resource_monitoring,
            'resource_check_interval_seconds': config.performance.resource_check_interval_seconds,
            'enable_container_monitoring': config.performance.enable_container_monitoring,
            'enable_database_monitoring': config.performance.enable_database_monitoring,
            'database_metrics_interval_seconds': config.performance.database_metrics_interval_seconds,
            'slow_query_threshold_seconds': config.performance.slow_query_threshold_seconds,
            'enable_cache_monitoring': config.performance.enable_cache_monitoring,
            'cache_metrics_interval_seconds': config.performance.cache_metrics_interval_seconds,
            'cache_hit_rate_warning_threshold': config.performance.cache_hit_rate_warning_threshold
        },

        # Dashboard configuration
        'dashboard': {
            'enabled': config.dashboard.enabled,
            'dashboard_refresh_interval_seconds': config.dashboard.dashboard_refresh_interval_seconds,
            'dashboard_retention_days': config.dashboard.dashboard_retention_days,
            'enable_health_overview': config.dashboard.enable_health_overview,
            'enable_performance_charts': config.dashboard.enable_performance_charts,
            'enable_alert_timeline': config.dashboard.enable_alert_timeline,
            'enable_topology_view': config.dashboard.enable_topology_view,
            'enable_trend_analysis': config.dashboard.enable_trend_analysis,
            'web_dashboard_enabled': config.dashboard.web_dashboard_enabled,
            'web_dashboard_port': config.dashboard.web_dashboard_port,
            'web_dashboard_host': config.dashboard.web_dashboard_host,
            'web_dashboard_auth_required': config.dashboard.web_dashboard_auth_required,
            'api_enabled': config.dashboard.api_enabled,
            'api_port': config.dashboard.api_port,
            'api_host': config.dashboard.api_host,
            'api_cors_origins': config.dashboard.api_cors_origins,
            'enable_metrics_export': config.dashboard.enable_metrics_export,
            'export_formats': config.dashboard.export_formats,
            'export_interval_minutes': config.dashboard.export_interval_minutes,
            'enable_cloudwatch_integration': config.dashboard.enable_cloudwatch_integration,
            'cloudwatch_namespace': config.dashboard.cloudwatch_namespace,
            'cloudwatch_region': config.dashboard.cloudwatch_region,
            'enable_datadog_integration': config.dashboard.enable_datadog_integration,
            'enable_new_relic_integration': config.dashboard.enable_new_relic_integration,
            'new_relic_app_name': config.dashboard.new_relic_app_name
        }
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: AgentHealthMonitoringConfig):
    """Print a summary of the configuration"""
    print("=== Agent Health Monitoring System Configuration ===")
    print(f"System: {config.system_name} v{config.version}")
    print(f"Environment: {config.environment}")
    print(f"Monitoring Mode: {config.monitoring_mode.value}")
    print(f"Monitoring Interval: {config.monitoring_interval_seconds}s")
    print(f"Real-time Monitoring: {'Enabled' if config.enable_real_time_monitoring else 'Disabled'}")
    print(f"Health Checks: {'Enabled' if config.health_check.enabled else 'Disabled'}")
    print(f"Auto Recovery: {'Enabled' if config.recovery.auto_recovery else 'Disabled'}")
    print(f"Alerting: {'Enabled' if config.alerting.enabled else 'Disabled'}")
    print(f"Performance Monitoring: {'Enabled' if config.performance.enabled else 'Disabled'}")
    print(f"Dashboard: {'Enabled' if config.dashboard.enabled else 'Disabled'}")
    print(f"Security: {'Enabled' if config.enable_authentication else 'Disabled'}")
    print(f"Audit Logging: {'Enabled' if config.enable_audit_logging else 'Disabled'}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 60)


# Configuration utilities
def create_development_config() -> AgentHealthMonitoringConfig:
    """Create development configuration"""
    config = get_default_config()

    # Development-specific overrides
    config.environment = "development"
    config.log_level = "DEBUG"
    config.monitoring_interval_seconds = 60  # Less frequent checks in development

    # Enable development-friendly features
    config.alerting.notification_channels = ["email"]  # Only email in development
    config.dashboard.web_dashboard_auth_required = False
    config.dashboard.enable_cloudwatch_integration = False

    # Relax limits for development
    config.health_check.max_concurrent_checks = 10
    config.recovery.max_concurrent_recoveries = 3
    config.performance.response_time_warning_threshold = 5.0
    config.performance.error_rate_warning_threshold = 0.1

    return config


def create_staging_config() -> AgentHealthMonitoringConfig:
    """Create staging configuration"""
    config = get_production_config()

    # Staging-specific overrides
    config.environment = "staging"
    config.monitoring_interval_seconds = 45  # Medium frequency

    # Enable staging features
    config.alerting.alert_aggregation = AlertAggregation.TIME_WINDOW
    config.alerting.emergency_channels = ["email", "slack"]
    config.dashboard.enable_cloudwatch_integration = True

    # Relax some limits for staging
    config.performance.response_time_warning_threshold = 3.0
    config.performance.error_rate_warning_threshold = 0.08

    return config


def create_production_config() -> AgentHealthMonitoringConfig:
    """Create production configuration"""
    config = get_production_config()

    # Production-specific overrides
    config.environment = "production"
    config.log_level = "INFO"
    config.monitoring_interval_seconds = 30  # Frequent checks in production

    # Enable all production features and strict monitoring
    config.alerting.alert_aggregation = AlertAggregation.AGENT_LEVEL
    config.alerting.emergency_channels = ["email", "slack", "sms"]
    config.alerting.notification_cooldown_seconds = 180  # Less frequent notifications

    # Strict thresholds for production
    config.performance.response_time_warning_threshold = 2.0
    config.performance.response_time_critical_threshold = 5.0
    config.performance.error_rate_warning_threshold = 0.05
    config.performance.error_rate_critical_threshold = 0.1
    config.performance.memory_usage_warning_threshold = 80.0
    config.performance.memory_usage_critical_threshold = 90.0
    config.performance.cpu_usage_warning_threshold = 80.0
    config.performance.cpu_usage_critical_threshold = 95.0

    # Enable all monitoring and integrations
    config.dashboard.enable_cloudwatch_integration = True
    config.dashboard.enable_datadog_integration = False  # Enable if using Datadog
    config.dashboard.enable_new_relic_integration = False  # Enable if using New Relic

    # Enable advanced features in production
    config.features['predictive_analytics'] = True
    config.features['anomaly_detection'] = True
    config.features['automated_scaling'] = True
    config.features['cloud_integrations'] = True

    return config


def create_config_from_environment() -> AgentHealthMonitoringConfig:
    """Create configuration from environment variables"""
    environment = os.getenv("HEALTH_MONITOR_ENV", "development")

    if environment == "production":
        config = create_production_config()
    elif environment == "staging":
        config = create_staging_config()
    else:
        config = create_development_config()

    # Override with environment variables
    return load_config_from_env()


# Global configuration instance
_current_config: Optional[AgentHealthMonitoringConfig] = None


def get_config() -> AgentHealthMonitoringConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = create_config_from_environment()

        # Override with file if it exists
        config_file = os.getenv("HEALTH_MONITOR_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: AgentHealthMonitoringConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Agent Health Monitoring System configuration...")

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
