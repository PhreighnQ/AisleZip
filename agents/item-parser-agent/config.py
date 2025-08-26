"""
Configuration for Item Parser Agent

This module provides configuration settings for the Item Parser Agent,
including NLP parameters, parsing rules, and performance settings.
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ItemParserConfig:
    """Configuration for the Item Parser Agent"""

    # NLP Configuration
    nlp_model: str = "spacy"
    spacy_model: str = "en_core_web_sm"
    use_gpu: bool = False

    # Parsing Configuration
    min_item_confidence: float = 0.3
    max_items_per_list: int = 100
    enable_fuzzy_matching: bool = True
    enable_auto_categorization: bool = True
    enable_learning: bool = True

    # Quantity and Unit Configuration
    supported_units: List[str] = field(default_factory=lambda: [
        'cup', 'cups', 'tbsp', 'tsp', 'oz', 'ounce', 'ounces',
        'lb', 'pound', 'pounds', 'kg', 'g', 'gram', 'grams',
        'liter', 'liters', 'ml', 'milliliter', 'milliliters',
        'dozen', 'dozens', 'pack', 'packs', 'box', 'boxes',
        'bottle', 'bottles', 'can', 'cans', 'jar', 'jars'
    ])

    unit_conversions: Dict[str, Dict[str, float]] = field(default_factory=lambda: {
        'cup_to_ml': {'cup': 236.588, 'cups': 236.588},
        'oz_to_g': {'oz': 28.3495, 'ounce': 28.3495, 'ounces': 28.3495},
        'lb_to_g': {'lb': 453.592, 'pound': 453.592, 'pounds': 453.592},
        'liter_to_ml': {'liter': 1000, 'liters': 1000}
    })

    # Category Configuration
    item_categories: Dict[str, List[str]] = field(default_factory=lambda: {
        'dairy': [
            'milk', 'cheese', 'yogurt', 'butter', 'cream', 'eggs',
            'sour cream', 'cottage cheese', 'ice cream', 'whipped cream'
        ],
        'produce': [
            'apple', 'apples', 'banana', 'bananas', 'orange', 'oranges',
            'lettuce', 'tomato', 'tomatoes', 'onion', 'onions', 'potato', 'potatoes',
            'carrot', 'carrots', 'broccoli', 'spinach', 'cucumber', 'cucumbers',
            'bell pepper', 'bell peppers', 'garlic', 'ginger', 'lemon', 'lemons',
            'lime', 'limes', 'avocado', 'avocados', 'strawberry', 'strawberries'
        ],
        'meat': [
            'chicken', 'beef', 'pork', 'fish', 'turkey', 'bacon', 'sausage',
            'ground beef', 'chicken breast', 'chicken thighs', 'pork chops',
            'salmon', 'tuna', 'ham', 'pepperoni', 'hot dogs'
        ],
        'bakery': [
            'bread', 'roll', 'rolls', 'bagel', 'bagels', 'cake', 'cookie', 'cookies',
            'pie', 'muffin', 'muffins', 'croissant', 'croissants', 'donut', 'donuts',
            'tortilla', 'tortillas', 'pita', 'pitas'
        ],
        'pantry': [
            'rice', 'pasta', 'flour', 'sugar', 'salt', 'pepper', 'oil', 'vinegar',
            'spices', 'herbs', 'canned goods', 'beans', 'soup', 'cereal',
            'oats', 'quinoa', 'couscous', 'noodles', 'pasta sauce', 'mayonnaise'
        ],
        'beverages': [
            'coffee', 'tea', 'juice', 'soda', 'water', 'wine', 'beer',
            'milk', 'orange juice', 'apple juice', 'soda', 'coke', 'pepsi',
            'bottled water', 'energy drink', 'sports drink'
        ],
        'frozen': [
            'ice cream', 'frozen pizza', 'frozen vegetables', 'frozen fruit',
            'frozen meals', 'frozen fish', 'frozen chicken', 'ice cubes'
        ],
        'snacks': [
            'chips', 'crackers', 'nuts', 'candy', 'popcorn', 'pretzels',
            'cookies', 'chocolate', 'trail mix', 'granola bars', 'yogurt'
        ],
        'cleaning': [
            'soap', 'detergent', 'cleaner', 'paper towels', 'toilet paper',
            'dish soap', 'laundry detergent', 'all-purpose cleaner', 'bleach'
        ],
        'personal': [
            'shampoo', 'conditioner', 'toothpaste', 'deodorant', 'soap',
            'lotion', 'razor', 'shaving cream', 'feminine products'
        ],
        'baby': [
            'diapers', 'baby food', 'baby formula', 'wipes', 'baby lotion',
            'bottles', 'pacifiers', 'baby shampoo'
        ],
        'pet': [
            'dog food', 'cat food', 'pet treats', 'litter', 'pet toys',
            'dog treats', 'cat treats', 'bird food', 'fish food'
        ]
    })

    # Performance Configuration
    max_processing_time: float = 30.0  # seconds
    batch_size: int = 10
    cache_ttl: int = 3600  # seconds
    enable_caching: bool = True

    # Learning Configuration
    learning_enabled: bool = True
    max_learning_samples: int = 10000
    min_learning_confidence: float = 0.8

    # External Services Configuration
    enable_external_nlp: bool = False
    external_nlp_endpoint: Optional[str] = None
    external_nlp_api_key: Optional[str] = None

    # Logging Configuration
    log_level: str = "INFO"
    enable_structured_logging: bool = True
    log_to_file: bool = False
    log_file_path: str = "logs/item_parser.log"

    # Metrics Configuration
    enable_metrics: bool = True
    metrics_namespace: str = "GroceryOptima/ItemParser"
    metrics_interval: int = 60  # seconds

    # Feature Flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        'quantity_extraction': True,
        'unit_normalization': True,
        'item_categorization': True,
        'fuzzy_matching': True,
        'confidence_scoring': True,
        'alternative_suggestions': True,
        'batch_processing': True,
        'learning_from_corrections': True,
        'external_service_integration': False
    })


def load_config_from_env() -> ItemParserConfig:
    """Load configuration from environment variables"""
    config = ItemParserConfig()

    # NLP Configuration
    config.nlp_model = os.getenv("ITEM_PARSER_NLP_MODEL", config.nlp_model)
    config.spacy_model = os.getenv("ITEM_PARSER_SPACY_MODEL", config.spacy_model)
    config.use_gpu = os.getenv("ITEM_PARSER_USE_GPU", str(config.use_gpu)).lower() == "true"

    # Parsing Configuration
    config.min_item_confidence = float(os.getenv("ITEM_PARSER_MIN_CONFIDENCE", config.min_item_confidence))
    config.max_items_per_list = int(os.getenv("ITEM_PARSER_MAX_ITEMS", config.max_items_per_list))
    config.enable_fuzzy_matching = os.getenv("ITEM_PARSER_FUZZY_MATCHING", str(config.enable_fuzzy_matching)).lower() == "true"
    config.enable_auto_categorization = os.getenv("ITEM_PARSER_AUTO_CATEGORIZE", str(config.enable_auto_categorization)).lower() == "true"
    config.enable_learning = os.getenv("ITEM_PARSER_LEARNING", str(config.enable_learning)).lower() == "true"

    # Performance Configuration
    config.max_processing_time = float(os.getenv("ITEM_PARSER_MAX_TIME", config.max_processing_time))
    config.batch_size = int(os.getenv("ITEM_PARSER_BATCH_SIZE", config.batch_size))
    config.cache_ttl = int(os.getenv("ITEM_PARSER_CACHE_TTL", config.cache_ttl))
    config.enable_caching = os.getenv("ITEM_PARSER_CACHING", str(config.enable_caching)).lower() == "true"

    # Learning Configuration
    config.learning_enabled = os.getenv("ITEM_PARSER_LEARNING_ENABLED", str(config.learning_enabled)).lower() == "true"
    config.max_learning_samples = int(os.getenv("ITEM_PARSER_MAX_SAMPLES", config.max_learning_samples))
    config.min_learning_confidence = float(os.getenv("ITEM_PARSER_MIN_LEARN_CONFIDENCE", config.min_learning_confidence))

    # External Services
    config.enable_external_nlp = os.getenv("ITEM_PARSER_EXTERNAL_NLP", str(config.enable_external_nlp)).lower() == "true"
    config.external_nlp_endpoint = os.getenv("ITEM_PARSER_EXTERNAL_ENDPOINT")
    config.external_nlp_api_key = os.getenv("ITEM_PARSER_EXTERNAL_API_KEY")

    # Logging Configuration
    config.log_level = os.getenv("ITEM_PARSER_LOG_LEVEL", config.log_level)
    config.enable_structured_logging = os.getenv("ITEM_PARSER_STRUCTURED_LOG", str(config.enable_structured_logging)).lower() == "true"
    config.log_to_file = os.getenv("ITEM_PARSER_LOG_TO_FILE", str(config.log_to_file)).lower() == "true"
    config.log_file_path = os.getenv("ITEM_PARSER_LOG_FILE", config.log_file_path)

    # Metrics Configuration
    config.enable_metrics = os.getenv("ITEM_PARSER_METRICS", str(config.enable_metrics)).lower() == "true"
    config.metrics_namespace = os.getenv("ITEM_PARSER_METRICS_NS", config.metrics_namespace)
    config.metrics_interval = int(os.getenv("ITEM_PARSER_METRICS_INTERVAL", config.metrics_interval))

    return config


def load_config_from_file(file_path: str) -> ItemParserConfig:
    """Load configuration from a JSON file"""
    import json

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        config = ItemParserConfig()

        # Update config with file values
        for key, value in data.items():
            if hasattr(config, key):
                setattr(config, key, value)

        return config

    except Exception as e:
        print(f"Error loading config from file {file_path}: {e}")
        return ItemParserConfig()


def get_default_config() -> ItemParserConfig:
    """Get default configuration"""
    return ItemParserConfig()


def create_development_config() -> ItemParserConfig:
    """Create development configuration"""
    config = ItemParserConfig()

    # Development-specific settings
    config.log_level = "DEBUG"
    config.enable_structured_logging = False
    config.log_to_file = True
    config.log_file_path = "logs/item_parser_dev.log"

    config.enable_metrics = False
    config.enable_external_nlp = False
    config.learning_enabled = False

    return config


def create_production_config() -> ItemParserConfig:
    """Create production configuration"""
    config = ItemParserConfig()

    # Production-specific settings
    config.log_level = "INFO"
    config.enable_structured_logging = True
    config.log_to_file = True
    config.log_file_path = "/var/log/groceryoptima/item_parser.log"

    config.enable_metrics = True
    config.enable_external_nlp = True
    config.learning_enabled = True

    # Performance optimizations
    config.batch_size = 50
    config.max_items_per_list = 200
    config.cache_ttl = 7200  # 2 hours

    return config


# Global configuration instance
_current_config: Optional[ItemParserConfig] = None


def get_config() -> ItemParserConfig:
    """Get the current configuration"""
    global _current_config

    if _current_config is None:
        # Try to load from environment
        _current_config = load_config_from_env()

        # Override with file if it exists
        config_file = os.getenv("ITEM_PARSER_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            _current_config = load_config_from_file(config_file)

    return _current_config


def set_config(config: ItemParserConfig):
    """Set the current configuration"""
    global _current_config
    _current_config = config


def reset_config():
    """Reset configuration to default"""
    global _current_config
    _current_config = None


# Configuration validation
def validate_config(config: ItemParserConfig) -> List[str]:
    """Validate configuration and return list of issues"""
    issues = []

    # Validate confidence thresholds
    if not 0.0 <= config.min_item_confidence <= 1.0:
        issues.append("min_item_confidence must be between 0.0 and 1.0")

    if not 0.0 <= config.min_learning_confidence <= 1.0:
        issues.append("min_learning_confidence must be between 0.0 and 1.0")

    # Validate performance settings
    if config.max_processing_time <= 0:
        issues.append("max_processing_time must be positive")

    if config.batch_size <= 0:
        issues.append("batch_size must be positive")

    if config.max_items_per_list <= 0:
        issues.append("max_items_per_list must be positive")

    # Validate cache settings
    if config.cache_ttl <= 0:
        issues.append("cache_ttl must be positive")

    # Validate external services
    if config.enable_external_nlp:
        if not config.external_nlp_endpoint:
            issues.append("external_nlp_endpoint required when external_nlp is enabled")
        if not config.external_nlp_api_key:
            issues.append("external_nlp_api_key required when external_nlp is enabled")

    # Validate log file path
    if config.log_to_file and not config.log_file_path:
        issues.append("log_file_path required when log_to_file is enabled")

    # Validate metrics settings
    if config.enable_metrics and config.metrics_interval <= 0:
        issues.append("metrics_interval must be positive when metrics are enabled")

    return issues


# Configuration utilities
def save_config_to_file(config: ItemParserConfig, file_path: str):
    """Save configuration to a JSON file"""
    import json

    # Convert config to dictionary
    config_dict = {}
    for key, value in config.__dict__.items():
        if not key.startswith('_'):
            config_dict[key] = value

    try:
        with open(file_path, 'w') as f:
            json.dump(config_dict, f, indent=2, default=str)
        print(f"Configuration saved to {file_path}")
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")


def print_config_summary(config: ItemParserConfig):
    """Print a summary of the configuration"""
    print("=== Item Parser Agent Configuration ===")
    print(f"NLP Model: {config.nlp_model}")
    print(f"Minimum Confidence: {config.min_item_confidence}")
    print(f"Max Items per List: {config.max_items_per_list}")
    print(f"Fuzzy Matching: {config.enable_fuzzy_matching}")
    print(f"Auto Categorization: {config.enable_auto_categorization}")
    print(f"Learning: {config.enable_learning}")
    print(f"External NLP: {config.enable_external_nlp}")
    print(f"Caching: {config.enable_caching}")
    print(f"Metrics: {config.enable_metrics}")
    print(f"Log Level: {config.log_level}")
    print(f"Max Processing Time: {config.max_processing_time}s")
    print(f"Batch Size: {config.batch_size}")
    print("=" * 40)


if __name__ == "__main__":
    # Test configuration loading
    print("Testing configuration...")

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
