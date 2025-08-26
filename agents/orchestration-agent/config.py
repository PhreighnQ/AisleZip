"""
Configuration for Orchestration Agent

This module provides configuration settings for the Orchestration Agent,
including agent endpoints, workflow management, communication settings,
and performance parameters.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class ExecutionMode(Enum):
    """Workflow execution modes"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    HYBRID = "hybrid"


class LoadBalancingStrategy(Enum):
    """Load balancing strategies for agent communication"""
    ROUND_ROBIN = "round_robin"
    LEAST_LOADED = "least_loaded"
    ADAPTIVE = "adaptive"
    RANDOM = "random"


class CircuitBreakerState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class WorkflowConfig:
    """Configuration for workflow execution"""

    # Execution settings
    default_execution_mode: ExecutionMode = ExecutionMode.PARALLEL
    max_concurrent_workflows: int = 50
    max_concurrent_steps: int = 10
    default_timeout_seconds: int = 300

    # Retry and recovery
    default_retry_count: int = 3
    default_retry_delay: float = 1.0
    exponential_backoff: bool = True
    max_retry_delay: float = 60.0

    # Queue management
    workflow_queue_size: int = 1000
    step_queue_size: int = 5000
    enable_priority_queuing: bool = True

    # Persistence
    enable_workflow_persistence: bool = True
    persistence_interval_seconds: int = 30
    max_persisted_workflows: int = 10000

    # Monitoring
    enable_workflow_monitoring: bool = True
    monitoring_interval_seconds: int = 5
    enable_performance_tracking: bool = True
    track_step_dependencies: bool = True

    # Error handling
    enable_circuit_breaker: bool = True
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_recovery_timeout: int = 60
    enable_fallback_workflows: bool = True

    # Resource limits
    max_memory_usage_mb: int = 512
    max_cpu_usage_percent: int = 80
    enable_resource_monitoring: bool = True


@dataclass
class CommunicationConfig:
    """Configuration for inter-agent communication"""

    # Connection settings
    default_timeout_seconds: int = 30
    connection_pool_size: int = 20
    max_connections_per_host: int = 10
    connection_timeout_seconds: int = 10

    # Load balancing
    enable_load_balancing: bool = True
    load_balancing_strategy: LoadBalancingStrategy = LoadBalancingStrategy.ADAPTIVE
    health_check_interval_seconds: int = 30
    unhealthy_threshold: int = 3

    # Retry and circuit breaker
    enable_circuit_breaker: bool = True
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_recovery_timeout_seconds: int = 60
    circuit_breaker_monitoring_interval_seconds: int = 10

    # Authentication
    enable_agent_authentication: bool = True
    jwt_secret_key: Optional[str] = None
    token_expiry_seconds: int = 3600
    refresh_token_enabled: bool = True

    # Encryption
    enable_encryption: bool = True
    encryption_algorithm: str = "AES256"
    encryption_key: Optional[str] = None

    # Compression
    enable_compression: bool = True
    compression_algorithm: str = "gzip"
    compression_threshold_bytes: int = 1024

    # Monitoring
    enable_communication_metrics: bool = True
    metrics_interval_seconds: int = 60
    track_request_latencies: bool = True
    track_error_rates: bool = True


@dataclass
class AgentEndpointConfig:
    """Configuration for individual agent endpoints"""

    agent_id: str
    role: str
    endpoint_url: str
    health_check_url: Optional[str] = None

    # Connection settings
    timeout_seconds: int = 30
    retry_count: int = 3
    retry_delay_seconds: float = 1.0

    # Authentication
    api_key: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None

    # Circuit breaker
    enable_circuit_breaker: bool = True
    failure_threshold: int = 5
    recovery_timeout_seconds: int = 60

    # Load balancing
    weight: int = 1  # For weighted load balancing
    max_requests_per_second: int = 100

    # Monitoring
    enable_health_monitoring: bool = True
    health_check_interval_seconds: int = 30

    # Business rules
    enable_business_rules: bool = True
    priority: int = 1  # Higher number = higher priority
    backup_endpoints: List[str] = field(default_factory=list)


@dataclass
class TemplateConfig:
    """Configuration for workflow templates"""

    # Template management
    enable_template_caching: bool = True
    template_cache_ttl_seconds: int = 3600
    max_cached_templates: int = 100

    # Template validation
    enable_template_validation: bool = True
    validate_step_dependencies: bool = True
    validate_agent_endpoints: bool = True

    # Template versioning
    enable_template_versioning: bool = True
    max_template_versions: int = 10
    template_backup_enabled: bool = True

    # Dynamic templates
    enable_dynamic_templates: bool = True
    template_generation_timeout_seconds: int = 30
    max_dynamic_template_steps: int = 20

    # Template metrics
    track_template_usage: bool = True
    template_performance_tracking: bool = True
    usage_report_interval_hours: int = 24


@dataclass
class MonitoringConfig:
    """Configuration for monitoring and observability"""

    enabled: bool = True
    metrics_namespace: str = "GroceryOptima/Orchestration"
    metrics_interval_seconds: int = 60

    # Metrics to track
    track_workflow_metrics: bool = True
    track_agent_metrics: bool = True
    track_performance_metrics: bool = True
    track_error_metrics: bool = True
    track_resource_metrics: bool = True

    # CloudWatch configuration
    cloudwatch_enabled: bool = True
    cloudwatch_region: str = "us-east-1"
    cloudwatch_log_group: str = "/aws/groceryoptima/orchestration"

    # Alert thresholds
    alert_on_workflow_failure_rate: float = 0.1  # 10% failure rate
    alert_on_high_latency: float = 10.0  # 10 second average latency
    alert_on_agent_unhealthy: bool = True
    alert_on_resource_exhaustion: bool = True

    # Logging
    log_level: str = "INFO"
    log_workflow_execution: bool = True
    log_agent_communication: bool = False  # Set to True for debugging
    log_performance_metrics: bool = True
    log_error_details: bool = True

    # Audit logging
    enable_audit_logging: bool = True
    audit_log_retention_days: int = 90
    audit_sensitive_data_masking: bool = True

    # Tracing
    enable_distributed_tracing: bool = False
    tracing_sample_rate: float = 0.1
    trace_agent_communication: bool = False

    # Dashboards
    enable_cloudwatch_dashboards: bool = True
    dashboard_refresh_interval_minutes: int = 5


@dataclass
class OrchestrationConfig:
    """Main configuration for Orchestration Agent"""

    # Component configurations
    workflow: WorkflowConfig = field(default_factory=WorkflowConfig)
    communication: CommunicationConfig = field(default_factory=CommunicationConfig)
    template: TemplateConfig = field(default_factory=TemplateConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)

    # Agent settings
    agent_name: str = "orchestration-agent"
    version: str = "1.0.0"
    description: str = "Master orchestration agent for grocery shopping optimization"

    # Core settings
    supported_agents: List[str] = field(default_factory=lambda: [
        "item-parser-agent", "catalog-matching-agent", "price-availability-agent",
        "routing-cost-agent", "multi-store-optimization-agent", "store-integration-agent"
    ])

    agent_endpoints: Dict[str, AgentEndpointConfig] = field(default_factory=dict)

    # Performance settings
    max_concurrent_requests: int = 100
    request_queue_size: int = 1000
    enable_request_throttling: bool = True
    throttling_rate_per_second: int = 50

    # Resource management
    enable_resource_management: bool = True
    memory_limit_mb: int = 1024
    cpu_limit_percent: int = 80
    thread_pool_size: int = 20

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'workflow_orchestration': True,
        'parallel_execution': True,
        'error_recovery': True,
        'load_balancing': True,
        'circuit_breaker': True,
        'template_engine': True,
        'real_time_monitoring': True,
        'distributed_tracing': False,  # Coming soon
        'ai_workflow_optimization': False,  # Coming soon
        'predictive_scaling': False,  # Coming soon
        'cross_region_support': False,  # Coming soon
        'multi_tenant_isolation': True,
        'rate_limiting': True,
        'audit_trailing': True,
        'performance_analytics': True,
        'cost_optimization': False  # Coming soon
    })


def load_config_from_env() -> OrchestrationConfig:
    """Load configuration from environment variables"""
    config = OrchestrationConfig()

    # Agent endpoints
    for agent_id in config.supported_agents:
        env_prefix = f"ORCHESTRATION_{agent_id.upper().replace('-', '_')}_"

        if endpoint_url := os.getenv(env_prefix + "ENDPOINT_URL"):
            if agent_id not in config.agent_endpoints:
                config.agent_endpoints[agent_id] = AgentEndpointConfig(
                    agent_id=agent_id,
                    role=agent_id.replace('-agent', '').replace('-', '_'),
                    endpoint_url=endpoint_url
                )
            else:
                config.agent_endpoints[agent_id].endpoint_url = endpoint_url

        if api_key := os.getenv(env_prefix + "API_KEY"):
            if agent_id in config.agent_endpoints:
                config.agent_endpoints[agent_id].api_key = api_key

        if timeout := os.getenv(env_prefix + "TIMEOUT"):
            if agent_id in config.agent_endpoints:
                config.agent_endpoints[agent_id].timeout_seconds = int(timeout)

    # Workflow configuration
    config.workflow.max_concurrent_workflows = int(os.getenv("ORCHESTRATION_MAX_WORKFLOWS", config.workflow.max_concurrent_workflows))
    config.workflow.default_timeout_seconds = int(os.getenv("ORCHESTRATION_WORKFLOW_TIMEOUT", config.workflow.default_timeout_seconds))

    # Communication configuration
    config.communication.default_timeout_seconds = int(os.getenv("ORCHESTRATION_COMM_TIMEOUT", config.communication.default_timeout_seconds))
    config.communication.connection_pool_size = int(os.getenv("ORCHESTRATION_CONNECTION_POOL", config.communication.connection_pool_size))

    # Monitoring configuration
    config.monitoring.enabled = os.getenv("ORCHESTRATION_MONITORING", str(config.monitoring.enabled)).lower() == "true"
    config.monitoring.log_level = os.getenv("ORCHESTRATION_LOG_LEVEL", config.monitoring.log_level)

    # Performance settings
    config.max_concurrent_requests = int(os.getenv("ORCHESTRATION_MAX_REQUESTS", config.max_concurrent_requests))

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"ORCHESTRATION_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> OrchestrationConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = OrchestrationConfig()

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
        return OrchestrationConfig()


def get_default_config() -> OrchestrationConfig:
    """Get default configuration"""
    config = OrchestrationConfig()

    # Set up default agent endpoints
    config.agent_endpoints = {
        "item-parser-agent": AgentEndpointConfig(
            agent_id="item-parser-agent",
            role="item_parser",
            endpoint_url="http://localhost:8001",
            health_check_url="http://localhost:8001/health",
            timeout_seconds=15
        ),
        "catalog-matching-agent": AgentEndpointConfig(
            agent_id="catalog-matching-agent",
            role="catalog_matching",
            endpoint_url="http://localhost:8002",
            health_check_url="http://localhost:8002/health",
            timeout_seconds=30
        ),
        "price-availability-agent": AgentEndpointConfig(
            agent_id="price-availability-agent",
            role="price_availability",
            endpoint_url="http://localhost:8003",
            health_check_url="http://localhost:8003/health",
            timeout_seconds=45
        ),
        "routing-cost-agent": AgentEndpointConfig(
            agent_id="routing-cost-agent",
            role="routing_cost",
            endpoint_url="http://localhost:8004",
            health_check_url="http://localhost:8004/health",
            timeout_seconds=60
        ),
        "multi-store-optimization-agent": AgentEndpointConfig(
            agent_id="multi-store-optimization-agent",
            role="multi_store_optimization",
            endpoint_url="http://localhost:8005",
            health_check_url="http://localhost:8005/health",
            timeout_seconds=60
        ),
        "store-integration-agent": AgentEndpointConfig(
            agent_id="store-integration-agent",
            role="store_integration",
            endpoint_url="http://localhost:8006",
            health_check_url="http://localhost:8006/health",
            timeout_seconds=30
        )
    }

    return config


def create_development_config() -> OrchestrationConfig:
    """Create development configuration"""
    config = get_default_config()

    # Development-specific settings
    config.monitoring.log_level = "DEBUG"
    config.monitoring.log_agent_communication = True
    config.monitoring.log_workflow_execution = True

    config.workflow.max_concurrent_workflows = 10
    config.workflow.default_timeout_seconds = 120  # Shorter timeouts for development
    config.workflow.enable_workflow_persistence = False  # Disable for faster development

    config.communication.default_timeout_seconds = 20
    config.communication.enable_encryption = False  # Disable for easier debugging

    # Enable all features for development testing
    for feature in config.features.keys():
        config.features[feature] = True

    # Relax limits for development
    config.max_concurrent_requests = 20
    config.memory_limit_mb = 256

    return config


def create_production_config() -> OrchestrationConfig:
    """Create production configuration"""
    config = get_default_config()

    # Production-specific settings
    config.monitoring.log_level = "INFO"
    config.monitoring.log_agent_communication = False
    config.monitoring.log_workflow_execution = True

    config.workflow.max_concurrent_workflows = 100
    config.workflow.default_timeout_seconds = 300
    config.workflow.enable_workflow_persistence = True

    config.communication.default_timeout_seconds = 30
    config.communication.enable_encryption = True
    config.communication.enable_compression = True

    # Enable production features
    config.features['distributed_tracing'] = False  # Not yet implemented
    config.features['ai_workflow_optimization'] = False  # Not yet implemented
    config.features['predictive_scaling'] = False  # Not yet implemented
    config.features['cross_region_support'] = False  # Not yet implemented
    config.features['cost_optimization'] = False  # Not yet implemented

    # Strict limits for production
    config.max_concurrent_requests = 1000
    config.memory_limit_mb = 2048
    config.thread_pool_size = 50

    # Enable security features
    config.communication.enable_agent_authentication = True
    config.communication.enable_encryption = True
    config.monitoring.enable_audit_logging = True

    return config


# Global configuration instance
_current_config: Optional[OrchestrationConfig] = None


def get_config() -> OrchestrationConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("ORCHESTRATION_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: OrchestrationConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: OrchestrationConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate agent endpoints
    for agent_id, endpoint in config.agent_endpoints.items():
        if not endpoint.endpoint_url:
            issues.append(f"Agent {agent_id} missing endpoint URL")

        if endpoint.timeout_seconds <= 0:
            issues.append(f"Agent {agent_id} timeout must be positive")

        if endpoint.retry_count < 0:
            issues.append(f"Agent {agent_id} retry count cannot be negative")

    # Validate workflow configuration
    if config.workflow.max_concurrent_workflows <= 0:
        issues.append("Max concurrent workflows must be positive")

    if config.workflow.default_timeout_seconds <= 0:
        issues.append("Default workflow timeout must be positive")

    if config.workflow.max_concurrent_steps <= 0:
        issues.append("Max concurrent steps must be positive")

    # Validate communication configuration
    if config.communication.default_timeout_seconds <= 0:
        issues.append("Communication timeout must be positive")

    if config.communication.connection_pool_size <= 0:
        issues.append("Connection pool size must be positive")

    # Validate monitoring configuration
    if config.monitoring.enabled:
        if config.monitoring.metrics_interval_seconds <= 0:
            issues.append("Metrics interval must be positive")

    # Validate performance settings
    if config.max_concurrent_requests <= 0:
        issues.append("Max concurrent requests must be positive")

    if config.memory_limit_mb <= 0:
        issues.append("Memory limit must be positive")

    if config.thread_pool_size <= 0:
        issues.append("Thread pool size must be positive")

    return issues


# Configuration utilities
def save_config_to_file(config: OrchestrationConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'agent_name': config.agent_name,
        'version': config.version,
        'description': config.description,
        'supported_agents': config.supported_agents,
        'max_concurrent_requests': config.max_concurrent_requests,
        'request_queue_size': config.request_queue_size,
        'enable_request_throttling': config.enable_request_throttling,
        'throttling_rate_per_second': config.throttling_rate_per_second,
        'enable_resource_management': config.enable_resource_management,
        'memory_limit_mb': config.memory_limit_mb,
        'cpu_limit_percent': config.cpu_limit_percent,
        'thread_pool_size': config.thread_pool_size,
        'features': config.features,

        # Agent endpoints
        'agent_endpoints': {
            agent_id: {
                'agent_id': endpoint.agent_id,
                'role': endpoint.role,
                'endpoint_url': endpoint.endpoint_url,
                'health_check_url': endpoint.health_check_url,
                'timeout_seconds': endpoint.timeout_seconds,
                'retry_count': endpoint.retry_count,
                'enable_circuit_breaker': endpoint.enable_circuit_breaker,
                'enable_health_monitoring': endpoint.enable_health_monitoring,
                'priority': endpoint.priority,
                'weight': endpoint.weight
            }
            for agent_id, endpoint in config.agent_endpoints.items()
        },

        # Workflow configuration
        'workflow': {
            'default_execution_mode': config.workflow.default_execution_mode.value,
            'max_concurrent_workflows': config.workflow.max_concurrent_workflows,
            'max_concurrent_steps': config.workflow.max_concurrent_steps,
            'default_timeout_seconds': config.workflow.default_timeout_seconds,
            'default_retry_count': config.workflow.default_retry_count,
            'default_retry_delay': config.workflow.default_retry_delay,
            'exponential_backoff': config.workflow.exponential_backoff,
            'workflow_queue_size': config.workflow.workflow_queue_size,
            'enable_workflow_persistence': config.workflow.enable_workflow_persistence,
            'enable_workflow_monitoring': config.workflow.enable_workflow_monitoring,
            'enable_circuit_breaker': config.workflow.enable_circuit_breaker
        },

        # Communication configuration
        'communication': {
            'default_timeout_seconds': config.communication.default_timeout_seconds,
            'connection_pool_size': config.communication.connection_pool_size,
            'max_connections_per_host': config.communication.max_connections_per_host,
            'enable_load_balancing': config.communication.enable_load_balancing,
            'load_balancing_strategy': config.communication.load_balancing_strategy.value,
            'enable_circuit_breaker': config.communication.enable_circuit_breaker,
            'enable_agent_authentication': config.communication.enable_agent_authentication,
            'enable_encryption': config.communication.enable_encryption,
            'enable_compression': config.communication.enable_compression,
            'enable_communication_metrics': config.communication.enable_communication_metrics
        },

        # Template configuration
        'template': {
            'enable_template_caching': config.template.enable_template_caching,
            'template_cache_ttl_seconds': config.template.template_cache_ttl_seconds,
            'enable_template_validation': config.template.enable_template_validation,
            'enable_template_versioning': config.template.enable_template_versioning,
            'enable_dynamic_templates': config.template.enable_dynamic_templates,
            'track_template_usage': config.template.track_template_usage
        },

        # Monitoring configuration
        'monitoring': {
            'enabled': config.monitoring.enabled,
            'metrics_namespace': config.monitoring.metrics_namespace,
            'metrics_interval_seconds': config.monitoring.metrics_interval_seconds,
            'cloudwatch_enabled': config.monitoring.cloudwatch_enabled,
            'cloudwatch_region': config.monitoring.cloudwatch_region,
            'cloudwatch_log_group': config.monitoring.cloudwatch_log_group,
            'log_level': config.monitoring.log_level,
            'enable_audit_logging': config.monitoring.enable_audit_logging,
            'enable_distributed_tracing': config.monitoring.enable_distributed_tracing,
            'enable_cloudwatch_dashboards': config.monitoring.enable_cloudwatch_dashboards
        }
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: OrchestrationConfig):
    """Print a summary of the configuration"""
    print("=== Orchestration Agent Configuration ===")
    print(f"Agent: {config.agent_name} v{config.version}")
    print(f"Supported Agents: {len(config.supported_agents)}")
    print(f"Max Concurrent Requests: {config.max_concurrent_requests}")
    print(f"Max Concurrent Workflows: {config.workflow.max_concurrent_workflows}")
    print(f"Workflow Timeout: {config.workflow.default_timeout_seconds}s")
    print(f"Communication Timeout: {config.communication.default_timeout_seconds}s")
    print(f"Load Balancing: {config.communication.enable_load_balancing}")
    print(f"Circuit Breaker: {config.communication.enable_circuit_breaker}")
    print(f"Template Engine: {config.template.enable_template_caching}")
    print(f"Monitoring: {config.monitoring.enabled}")
    print(f"Audit Logging: {config.monitoring.enable_audit_logging}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 60)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Orchestration Agent configuration...")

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
