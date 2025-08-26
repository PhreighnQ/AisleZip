"""
Configuration for Store Integration Agent

This module provides configuration settings for the Store Integration Agent,
including store API endpoints, authentication, session management, and cart handling.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class AuthenticationMethod(Enum):
    """Authentication methods for store APIs"""
    OAUTH2 = "oauth2"
    JWT = "jwt"
    API_KEY = "api_key"
    BASIC_AUTH = "basic_auth"
    SESSION_COOKIE = "session_cookie"


class SessionStorage(Enum):
    """Session storage backends"""
    MEMORY = "memory"
    REDIS = "redis"
    DATABASE = "database"
    FILE = "file"


class CartStorage(Enum):
    """Cart storage backends"""
    MEMORY = "memory"
    REDIS = "redis"
    DATABASE = "database"
    DISTRIBUTED_CACHE = "distributed_cache"


@dataclass
class StoreConfig:
    """Configuration for individual store APIs"""

    store_id: str
    store_name: str
    api_base_url: str
    authentication_method: AuthenticationMethod = AuthenticationMethod.OAUTH2
    api_key: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    timeout_seconds: int = 30
    retry_attempts: int = 3
    retry_backoff: float = 1.0
    enabled: bool = True

    # Endpoints
    endpoints: Dict[str, str] = field(default_factory=lambda: {
        "auth_token": "/auth/token",
        "auth_refresh": "/auth/refresh",
        "user_profile": "/user/profile",
        "cart": "/cart",
        "cart_items": "/cart/items",
        "checkout": "/checkout",
        "orders": "/orders",
        "order_status": "/orders/{order_id}/status",
        "order_history": "/orders/history",
        "products": "/products",
        "stores": "/stores"
    })

    # Rate limiting
    rate_limit_per_minute: int = 60
    burst_limit: int = 10

    # Features
    supports_cart: bool = True
    supports_guest_checkout: bool = True
    supports_delivery: bool = True
    supports_pickup: bool = True
    supports_loyalty: bool = True
    supports_coupons: bool = True
    supports_substitutions: bool = True

    # Business rules
    minimum_order_amount: float = 0.0
    maximum_order_amount: float = 10000.0
    delivery_fee: float = 0.0
    pickup_fee: float = 0.0
    tax_rate: float = 0.08  # 8% default

    # Operational hours
    operational_hours: Dict[str, str] = field(default_factory=lambda: {
        "monday": "06:00-23:00",
        "tuesday": "06:00-23:00",
        "wednesday": "06:00-23:00",
        "thursday": "06:00-23:00",
        "friday": "06:00-23:00",
        "saturday": "06:00-23:00",
        "sunday": "06:00-23:00"
    })

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthenticationConfig:
    """Configuration for authentication and session management"""

    # Session management
    session_storage: SessionStorage = SessionStorage.MEMORY
    session_timeout_minutes: int = 480  # 8 hours
    session_cleanup_interval_minutes: int = 60
    max_sessions_per_user: int = 5
    session_renewal_threshold_minutes: int = 60

    # Redis configuration (if using Redis)
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    redis_key_prefix: str = "groceryoptima:store_integration:sessions:"

    # Database configuration (if using database)
    database_url: str = "postgresql://user:password@localhost/groceryoptima"
    database_connection_pool_size: int = 10

    # File storage configuration (if using file)
    session_file_path: str = "sessions/store_sessions.json"
    session_backup_interval_minutes: int = 60

    # Security
    encrypt_session_data: bool = False
    session_encryption_key: Optional[str] = None
    validate_session_ip: bool = True
    validate_user_agent: bool = False

    # Multi-factor authentication
    enable_mfa: bool = False
    mfa_methods: List[str] = field(default_factory=lambda: ["sms", "email", "app"])

    # Auto-login features
    enable_auto_login: bool = False
    auto_login_expiry_days: int = 30
    remember_me_enabled: bool = True


@dataclass
class CartConfig:
    """Configuration for cart management"""

    # Storage
    cart_storage: CartStorage = CartStorage.MEMORY
    cart_timeout_minutes: int = 1440  # 24 hours
    cart_cleanup_interval_minutes: int = 60
    max_items_per_cart: int = 100
    max_quantity_per_item: int = 99

    # Redis configuration (if using Redis)
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    redis_key_prefix: str = "groceryoptima:store_integration:carts:"

    # Database configuration (if using database)
    database_url: str = "postgresql://user:password@localhost/groceryoptima"
    database_connection_pool_size: int = 10

    # Persistence
    persist_cart_data: bool = False
    cart_backup_interval_minutes: int = 60
    cart_file_path: str = "carts/user_carts.json"

    # Features
    enable_cart_sharing: bool = False
    enable_cart_templates: bool = False
    enable_cart_wishlist: bool = False
    enable_cart_recommendations: bool = False

    # Business rules
    minimum_cart_value: float = 0.0
    maximum_cart_value: float = 50000.0
    apply_coupon_automatically: bool = True
    calculate_tax_automatically: bool = True

    # Analytics
    track_cart_analytics: bool = True
    track_abandonment_rate: bool = True
    abandonment_timeout_minutes: int = 30


@dataclass
class OrderConfig:
    """Configuration for order management"""

    # Order processing
    order_timeout_minutes: int = 30
    order_confirmation_timeout_seconds: int = 300
    max_orders_per_user_per_day: int = 10
    max_order_value: float = 10000.0

    # Order tracking
    enable_order_tracking: bool = True
    tracking_update_interval_minutes: int = 5
    tracking_expiry_days: int = 90

    # Order modifications
    allow_order_modifications: bool = True
    modification_deadline_hours: int = 2
    cancellation_deadline_hours: int = 24
    refund_eligibility_days: int = 30

    # Notifications
    enable_order_notifications: bool = True
    notification_methods: List[str] = field(default_factory=lambda: ["email", "sms", "push"])
    notification_templates: Dict[str, str] = field(default_factory=lambda: {
        "order_confirmed": "Your order has been confirmed",
        "order_ready": "Your order is ready for pickup",
        "order_out_for_delivery": "Your order is out for delivery",
        "order_delivered": "Your order has been delivered"
    })

    # Receipt management
    enable_receipt_storage: bool = True
    receipt_retention_days: int = 365
    enable_receipt_email: bool = True
    enable_receipt_download: bool = True

    # Loyalty programs
    enable_loyalty_integration: bool = True
    loyalty_programs: Dict[str, Dict[str, Any]] = field(default_factory=lambda: {
        "walmart": {"points_per_dollar": 1, "redemption_rate": 100},
        "target": {"points_per_dollar": 1, "redemption_rate": 100},
        "safeway": {"points_per_dollar": 2, "redemption_rate": 200}
    })

    # Analytics
    track_order_analytics: bool = True
    track_delivery_performance: bool = True
    track_customer_satisfaction: bool = False


@dataclass
class PaymentConfig:
    """Configuration for payment processing"""

    # Supported payment methods
    supported_payment_methods: List[str] = field(default_factory=lambda: [
        "credit_card", "debit_card", "digital_wallet", "store_credit",
        "loyalty_points", "cash", "check"
    ])

    # Payment processing
    payment_timeout_seconds: int = 300
    enable_payment_retry: bool = True
    max_payment_attempts: int = 3

    # Security
    enable_payment_encryption: bool = True
    pci_compliance_enabled: bool = True
    tokenize_card_data: bool = True

    # Digital wallets
    supported_digital_wallets: List[str] = field(default_factory=lambda: [
        "apple_pay", "google_pay", "paypal", "venmo"
    ])

    # Store credit
    enable_store_credit: bool = True
    store_credit_expiry_months: int = 24

    # Loyalty points
    enable_loyalty_points: bool = True
    loyalty_points_per_dollar: float = 1.0
    minimum_points_redemption: int = 100

    # Tax calculation
    enable_tax_calculation: bool = True
    tax_included_in_price: bool = False
    default_tax_rate: float = 0.08

    # Discounts and coupons
    enable_coupon_system: bool = True
    coupon_validation_required: bool = True
    maximum_discount_percent: float = 50.0

    # Refunds
    enable_refund_processing: bool = True
    refund_processing_time_days: int = 5
    partial_refund_allowed: bool = True


@dataclass
class DeliveryConfig:
    """Configuration for delivery and pickup"""

    # Delivery options
    supported_delivery_methods: List[str] = field(default_factory=lambda: [
        "delivery", "pickup", "curbside", "ship_to_home"
    ])

    # Delivery time windows
    delivery_time_windows: List[str] = field(default_factory=lambda: [
        "09:00-12:00", "12:00-15:00", "15:00-18:00", "18:00-21:00"
    ])

    # Delivery fees
    base_delivery_fee: float = 4.99
    delivery_fee_per_mile: float = 0.50
    free_delivery_threshold: float = 35.0

    # Delivery time estimates
    average_delivery_time_minutes: int = 45
    delivery_time_variance_percent: float = 25

    # Pickup options
    pickup_prep_time_minutes: int = 15
    pickup_locations: Dict[str, str] = field(default_factory=dict)

    # Service areas
    delivery_radius_miles: float = 10.0
    enable_service_area_validation: bool = True

    # Scheduling
    advance_booking_hours: int = 24
    same_day_delivery_cutoff: str = "14:00"
    next_day_delivery_cutoff: str = "18:00"

    # Special handling
    enable_express_delivery: bool = False
    express_delivery_fee: float = 9.99
    express_delivery_time_minutes: int = 30

    # Customer preferences
    enable_delivery_instructions: bool = True
    enable_contactless_delivery: bool = True
    enable_delivery_notifications: bool = True


@dataclass
class MonitoringConfig:
    """Configuration for monitoring and metrics"""

    enabled: bool = True
    metrics_namespace: str = "GroceryOptima/StoreIntegration"
    metrics_interval_seconds: int = 60

    # Metrics to track
    track_authentication_metrics: bool = True
    track_cart_metrics: bool = True
    track_order_metrics: bool = True
    track_payment_metrics: bool = True
    track_delivery_metrics: bool = True
    track_performance_metrics: bool = True
    track_error_metrics: bool = True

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
    alert_on_auth_failure_rate: float = 0.1  # 10% auth failure rate
    alert_on_checkout_failure_rate: float = 0.05  # 5% checkout failure rate
    alert_on_high_latency: float = 5.0  # 5 second average latency
    alert_on_low_success_rate: float = 0.95  # 95% success rate threshold

    # Logging
    log_level: str = "INFO"
    log_authentication: bool = False  # Set to True for debugging
    log_cart_operations: bool = False  # Set to True for debugging
    log_order_operations: bool = True
    log_payment_operations: bool = False  # Sensitive data
    log_errors: bool = True
    log_performance: bool = True

    # Audit logging
    enable_audit_logging: bool = True
    audit_log_retention_days: int = 90
    audit_sensitive_data_masking: bool = True


@dataclass
class StoreIntegrationConfig:
    """Main configuration for Store Integration Agent"""

    # Component configurations
    store_configs: Dict[str, StoreConfig] = field(default_factory=dict)
    authentication: AuthenticationConfig = field(default_factory=AuthenticationConfig)
    cart: CartConfig = field(default_factory=CartConfig)
    order: OrderConfig = field(default_factory=OrderConfig)
    payment: PaymentConfig = field(default_factory=PaymentConfig)
    delivery: DeliveryConfig = field(default_factory=DeliveryConfig)
    monitoring: MonitoringConfig = field(default_factory=MonitoringConfig)

    # Agent settings
    agent_name: str = "store-integration-agent"
    version: str = "1.0.0"
    description: str = "Store integration and order management agent"

    # Core settings
    supported_stores: List[str] = field(default_factory=lambda: [
        "walmart", "target", "safeway", "whole_foods", "costco",
        "kroger", "publix", "amazon_fresh", "instacart"
    ])

    max_concurrent_users: int = 1000
    max_concurrent_orders: int = 100
    max_cart_size_mb: int = 10
    max_order_history_items: int = 100

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'multi_store_cart': True,
        'guest_checkout': True,
        'order_tracking': True,
        'receipt_management': True,
        'loyalty_integration': True,
        'payment_processing': True,
        'delivery_scheduling': True,
        'order_modification': True,
        'cart_persistence': True,
        'user_analytics': True,
        'real_time_notifications': False,  # Coming soon
        'ai_powered_recommendations': False,  # Coming soon
        'voice_ordering': False,  # Coming soon
        'mobile_wallet_integration': True,
        'fraud_detection': False,  # Coming soon
        'inventory_integration': False  # Coming soon
    })


def load_config_from_env() -> StoreIntegrationConfig:
    """Load configuration from environment variables"""
    config = StoreIntegrationConfig()

    # Store configurations
    for store_id in config.supported_stores:
        env_prefix = f"STORE_INTEGRATION_{store_id.upper()}_"

        if api_url := os.getenv(env_prefix + "API_URL"):
            if store_id not in config.store_configs:
                config.store_configs[store_id] = StoreConfig(
                    store_id=store_id,
                    store_name=store_id.replace('_', ' ').title(),
                    api_base_url=api_url
                )
            else:
                config.store_configs[store_id].api_base_url = api_url

        if api_key := os.getenv(env_prefix + "API_KEY"):
            if store_id in config.store_configs:
                config.store_configs[store_id].api_key = api_key

        if client_id := os.getenv(env_prefix + "CLIENT_ID"):
            if store_id in config.store_configs:
                config.store_configs[store_id].client_id = client_id

        if username := os.getenv(env_prefix + "USERNAME"):
            if store_id in config.store_configs:
                config.store_configs[store_id].username = username

    # Authentication configuration
    config.authentication.session_timeout_minutes = int(os.getenv("STORE_INTEGRATION_SESSION_TIMEOUT", config.authentication.session_timeout_minutes))

    # Cart configuration
    config.cart.max_items_per_cart = int(os.getenv("STORE_INTEGRATION_MAX_CART_ITEMS", config.cart.max_items_per_cart))

    # Order configuration
    config.order.max_orders_per_user_per_day = int(os.getenv("STORE_INTEGRATION_MAX_ORDERS_PER_DAY", config.order.max_orders_per_user_per_day))

    # Payment configuration
    config.payment.payment_timeout_seconds = int(os.getenv("STORE_INTEGRATION_PAYMENT_TIMEOUT", config.payment.payment_timeout_seconds))

    # Delivery configuration
    config.delivery.delivery_radius_miles = float(os.getenv("STORE_INTEGRATION_DELIVERY_RADIUS", config.delivery.delivery_radius_miles))

    # Monitoring configuration
    config.monitoring.enabled = os.getenv("STORE_INTEGRATION_MONITORING", str(config.monitoring.enabled)).lower() == "true"
    config.monitoring.log_level = os.getenv("STORE_INTEGRATION_LOG_LEVEL", config.monitoring.log_level)

    # Core settings
    config.max_concurrent_users = int(os.getenv("STORE_INTEGRATION_MAX_CONCURRENT_USERS", config.max_concurrent_users))

    # Feature flags
    for feature_name in config.features.keys():
        env_var = f"STORE_INTEGRATION_ENABLE_{feature_name.upper()}"
        if env_value := os.getenv(env_var):
            config.features[feature_name] = env_value.lower() == "true"

    return config


def load_config_from_file(file_path: str) -> StoreIntegrationConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = StoreIntegrationConfig()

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
        return StoreIntegrationConfig()


def get_default_config() -> StoreIntegrationConfig:
    """Get default configuration"""
    return StoreIntegrationConfig()


def create_development_config() -> StoreIntegrationConfig:
    """Create development configuration"""
    config = StoreIntegrationConfig()

    # Development-specific settings
    config.monitoring.log_level = "DEBUG"
    config.monitoring.log_authentication = True
    config.monitoring.log_cart_operations = True
    config.monitoring.log_payment_operations = True

    config.authentication.session_timeout_minutes = 1440  # 24 hours for development
    config.cart.cart_timeout_minutes = 2880  # 48 hours for development

    # Enable all features in development for testing
    for feature in config.features.keys():
        config.features[feature] = True

    # Relax limits for development
    config.max_concurrent_users = 100
    config.max_concurrent_orders = 50
    config.cart.max_items_per_cart = 50

    # Disable strict validation in development
    config.order.max_orders_per_user_per_day = 50
    config.payment.max_payment_attempts = 5

    return config


def create_production_config() -> StoreIntegrationConfig:
    """Create production configuration"""
    config = StoreIntegrationConfig()

    # Production-specific settings
    config.monitoring.log_level = "INFO"
    config.monitoring.log_authentication = False
    config.monitoring.log_cart_operations = False
    config.monitoring.log_payment_operations = False

    config.authentication.session_timeout_minutes = 480  # 8 hours
    config.cart.cart_timeout_minutes = 1440  # 24 hours

    # Enable production features
    config.features['real_time_notifications'] = False  # Not yet implemented
    config.features['ai_powered_recommendations'] = False  # Not yet implemented
    config.features['voice_ordering'] = False  # Not yet implemented
    config.features['fraud_detection'] = False  # Not yet implemented
    config.features['inventory_integration'] = False  # Not yet implemented

    # Strict limits for production
    config.max_concurrent_users = 10000
    config.max_concurrent_orders = 1000
    config.cart.max_items_per_cart = 200

    # Enable security features
    config.authentication.encrypt_session_data = True
    config.payment.enable_payment_encryption = True
    config.payment.pci_compliance_enabled = True

    # Enable monitoring and health checks
    config.monitoring.enable_audit_logging = True
    config.order.enable_order_notifications = True

    return config


# Global configuration instance
_current_config: Optional[StoreIntegrationConfig] = None


def get_config() -> StoreIntegrationConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("STORE_INTEGRATION_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: StoreIntegrationConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: StoreIntegrationConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate store configurations
    for store_id, store_config in config.store_configs.items():
        if not store_config.api_base_url:
            issues.append(f"Store {store_id} missing API base URL")

        if store_config.authentication_method == AuthenticationMethod.OAUTH2:
            if not store_config.client_id or not store_config.client_secret:
                issues.append(f"Store {store_id} missing OAuth2 credentials")

        if store_config.authentication_method == AuthenticationMethod.API_KEY:
            if not store_config.api_key:
                issues.append(f"Store {store_id} missing API key")

        if store_config.timeout_seconds <= 0:
            issues.append(f"Store {store_id} timeout must be positive")

    # Validate authentication configuration
    if config.authentication.session_timeout_minutes <= 0:
        issues.append("Session timeout must be positive")

    if config.authentication.max_sessions_per_user <= 0:
        issues.append("Max sessions per user must be positive")

    # Validate cart configuration
    if config.cart.max_items_per_cart <= 0:
        issues.append("Max items per cart must be positive")

    if config.cart.cart_timeout_minutes <= 0:
        issues.append("Cart timeout must be positive")

    # Validate order configuration
    if config.order.order_timeout_minutes <= 0:
        issues.append("Order timeout must be positive")

    if config.order.max_orders_per_user_per_day <= 0:
        issues.append("Max orders per user per day must be positive")

    # Validate payment configuration
    if config.payment.payment_timeout_seconds <= 0:
        issues.append("Payment timeout must be positive")

    if config.payment.max_payment_attempts <= 0:
        issues.append("Max payment attempts must be positive")

    # Validate delivery configuration
    if config.delivery.delivery_radius_miles <= 0:
        issues.append("Delivery radius must be positive")

    if config.delivery.average_delivery_time_minutes <= 0:
        issues.append("Average delivery time must be positive")

    # Validate monitoring configuration
    if config.monitoring.enabled:
        if config.monitoring.metrics_interval_seconds <= 0:
            issues.append("Metrics interval must be positive")

    # Validate core settings
    if config.max_concurrent_users <= 0:
        issues.append("Max concurrent users must be positive")

    if config.max_concurrent_orders <= 0:
        issues.append("Max concurrent orders must be positive")

    if not config.supported_stores:
        issues.append("Supported stores cannot be empty")

    return issues


# Configuration utilities
def save_config_to_file(config: StoreIntegrationConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary (simplified)
    config_dict = {
        'agent_name': config.agent_name,
        'version': config.version,
        'description': config.description,
        'supported_stores': config.supported_stores,
        'max_concurrent_users': config.max_concurrent_users,
        'max_concurrent_orders': config.max_concurrent_orders,
        'max_cart_size_mb': config.max_cart_size_mb,
        'max_order_history_items': config.max_order_history_items,
        'features': config.features,

        # Store configurations (sensitive data excluded)
        'store_configs': {
            store_id: {
                'store_id': store_config.store_id,
                'store_name': store_config.store_name,
                'api_base_url': store_config.api_base_url,
                'authentication_method': store_config.authentication_method.value,
                'timeout_seconds': store_config.timeout_seconds,
                'enabled': store_config.enabled,
                'supports_cart': store_config.supports_cart,
                'supports_delivery': store_config.supports_delivery,
                'supports_pickup': store_config.supports_pickup,
                'minimum_order_amount': store_config.minimum_order_amount,
                'delivery_fee': store_config.delivery_fee
            }
            for store_id, store_config in config.store_configs.items()
        },

        # Authentication
        'authentication': {
            'session_storage': config.authentication.session_storage.value,
            'session_timeout_minutes': config.authentication.session_timeout_minutes,
            'max_sessions_per_user': config.authentication.max_sessions_per_user,
            'encrypt_session_data': config.authentication.encrypt_session_data,
            'validate_session_ip': config.authentication.validate_session_ip
        },

        # Cart
        'cart': {
            'cart_storage': config.cart.cart_storage.value,
            'max_items_per_cart': config.cart.max_items_per_cart,
            'cart_timeout_minutes': config.cart.cart_timeout_minutes,
            'persist_cart_data': config.cart.persist_cart_data,
            'enable_cart_sharing': config.cart.enable_cart_sharing
        },

        # Order
        'order': {
            'order_timeout_minutes': config.order.order_timeout_minutes,
            'max_orders_per_user_per_day': config.order.max_orders_per_user_per_day,
            'allow_order_modifications': config.order.allow_order_modifications,
            'enable_order_tracking': config.order.enable_order_tracking,
            'enable_order_notifications': config.order.enable_order_notifications
        },

        # Payment
        'payment': {
            'supported_payment_methods': config.payment.supported_payment_methods,
            'payment_timeout_seconds': config.payment.payment_timeout_seconds,
            'enable_payment_retry': config.payment.enable_payment_retry,
            'max_payment_attempts': config.payment.max_payment_attempts,
            'enable_tax_calculation': config.payment.enable_tax_calculation,
            'default_tax_rate': config.payment.default_tax_rate
        },

        # Delivery
        'delivery': {
            'supported_delivery_methods': config.delivery.supported_delivery_methods,
            'delivery_time_windows': config.delivery.delivery_time_windows,
            'base_delivery_fee': config.delivery.base_delivery_fee,
            'delivery_radius_miles': config.delivery.delivery_radius_miles,
            'advance_booking_hours': config.delivery.advance_booking_hours
        },

        # Monitoring
        'monitoring': {
            'enabled': config.monitoring.enabled,
            'metrics_namespace': config.monitoring.metrics_namespace,
            'metrics_interval_seconds': config.monitoring.metrics_interval_seconds,
            'log_level': config.monitoring.log_level,
            'enable_audit_logging': config.monitoring.enable_audit_logging,
            'audit_log_retention_days': config.monitoring.audit_log_retention_days
        }
    }

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: StoreIntegrationConfig):
    """Print a summary of the configuration"""
    print("=== Store Integration Agent Configuration ===")
    print(f"Agent: {config.agent_name} v{config.version}")
    print(f"Supported Stores: {len(config.supported_stores)}")
    print(f"Max Concurrent Users: {config.max_concurrent_users}")
    print(f"Max Concurrent Orders: {config.max_concurrent_orders}")
    print(f"Session Timeout: {config.authentication.session_timeout_minutes} minutes")
    print(f"Cart Timeout: {config.cart.cart_timeout_minutes} minutes")
    print(f"Order Timeout: {config.order.order_timeout_minutes} minutes")
    print(f"Payment Timeout: {config.payment.payment_timeout_seconds} seconds")
    print(f"Delivery Radius: {config.delivery.delivery_radius_miles} miles")
    print(f"Monitoring: {config.monitoring.enabled}")
    print(f"Audit Logging: {config.monitoring.enable_audit_logging}")
    print(f"Features: {sum(config.features.values())}/{len(config.features)} enabled")
    print("=" * 60)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing Store Integration Agent configuration...")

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
