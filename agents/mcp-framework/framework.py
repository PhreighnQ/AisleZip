"""
MCP Framework Utilities for GroceryOptima Agents

This module provides common utilities, base classes, and shared functionality
for all MCP-compatible agents in the GroceryOptima system.
"""

import asyncio
import json
import logging
import time
from typing import Dict, Any, Optional, List, Union
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
import redis.asyncio as redis
import aiohttp
import boto3
from botocore.exceptions import ClientError

from .protocol import MCPMessage, MCPProtocol, MCPAgent, MessageType, ErrorCode


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Types of agents in the system"""
    ITEM_PARSER = "item_parser"
    CATALOG_MATCHING = "catalog_matching"
    PRICE_AVAILABILITY = "price_availability"
    ROUTING_COST = "routing_cost"
    MULTI_STORE_OPTIMIZATION = "multi_store_optimization"
    STORE_INTEGRATION = "store_integration"
    ORCHESTRATION = "orchestration"


class AgentStatus(Enum):
    """Agent status states"""
    INITIALIZING = "initializing"
    READY = "ready"
    BUSY = "busy"
    ERROR = "error"
    MAINTENANCE = "maintenance"
    SHUTDOWN = "shutdown"


@dataclass
class AgentConfig:
    """Configuration for an MCP agent"""
    name: str
    type: AgentType
    capabilities: List[str] = field(default_factory=list)
    version: str = "1.0.0"
    description: str = ""
    timeout_seconds: int = 30
    retry_attempts: int = 3
    retry_delay: float = 1.0
    health_check_interval: int = 60
    max_concurrent_requests: int = 10
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentMetrics:
    """Metrics for agent performance monitoring"""
    requests_received: int = 0
    requests_completed: int = 0
    requests_failed: int = 0
    average_response_time: float = 0.0
    uptime_seconds: float = 0.0
    last_health_check: Optional[str] = None
    error_count: int = 0
    last_error: Optional[str] = None
    custom_metrics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary"""
        data = {
            "requests_received": self.requests_received,
            "requests_completed": self.requests_completed,
            "requests_failed": self.requests_failed,
            "success_rate": (self.requests_completed / max(self.requests_received, 1)) * 100,
            "average_response_time": round(self.average_response_time, 3),
            "uptime_seconds": round(self.uptime_seconds, 2),
            "error_rate": (self.error_count / max(self.requests_received, 1)) * 100,
            "last_health_check": self.last_health_check,
            "last_error": self.last_error,
            "custom_metrics": self.custom_metrics
        }
        return data


class AgentRegistry:
    """
    Registry for managing MCP agents

    Provides agent discovery, registration, and health monitoring.
    """

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis: Optional[redis.Redis] = None
        self.logger = logging.getLogger("AgentRegistry")
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.health_checks: Dict[str, Dict[str, Any]] = {}

    async def connect(self):
        """Connect to Redis"""
        try:
            self.redis = redis.from_url(self.redis_url, decode_responses=True)
            await self.redis.ping()
            self.logger.info("Connected to Redis for agent registry")
        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            raise

    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis:
            await self.redis.close()
            self.logger.info("Disconnected from Redis")

    async def register_agent(self, agent_name: str, agent_info: Dict[str, Any]):
        """Register an agent in the registry"""
        agent_info["registered_at"] = datetime.utcnow().isoformat() + 'Z'
        agent_info["last_seen"] = agent_info["registered_at"]
        agent_info["status"] = AgentStatus.READY.value

        # Store in Redis
        if self.redis:
            await self.redis.hset(f"agent:{agent_name}", mapping=agent_info)
            await self.redis.sadd("agents:active", agent_name)

        # Store locally
        self.agents[agent_name] = agent_info
        self.logger.info(f"Registered agent: {agent_name}")

    async def unregister_agent(self, agent_name: str):
        """Unregister an agent from the registry"""
        # Remove from Redis
        if self.redis:
            await self.redis.delete(f"agent:{agent_name}")
            await self.redis.srem("agents:active", agent_name)

        # Remove locally
        self.agents.pop(agent_name, None)
        self.logger.info(f"Unregistered agent: {agent_name}")

    async def update_agent_status(self, agent_name: str, status: AgentStatus):
        """Update agent status"""
        if self.redis:
            await self.redis.hset(f"agent:{agent_name}", "status", status.value)
            await self.redis.hset(f"agent:{agent_name}", "last_seen", datetime.utcnow().isoformat() + 'Z')

        if agent_name in self.agents:
            self.agents[agent_name]["status"] = status.value
            self.agents[agent_name]["last_seen"] = datetime.utcnow().isoformat() + 'Z'

    async def get_agent_info(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get information about an agent"""
        if self.redis:
            agent_info = await self.redis.hgetall(f"agent:{agent_name}")
            return agent_info if agent_info else None

        return self.agents.get(agent_name)

    async def list_agents(self, agent_type: Optional[AgentType] = None) -> List[Dict[str, Any]]:
        """List all registered agents"""
        agents = []

        if self.redis:
            agent_names = await self.redis.smembers("agents:active")
            for name in agent_names:
                agent_info = await self.get_agent_info(name)
                if agent_info and (agent_type is None or agent_info.get("type") == agent_type.value):
                    agents.append(agent_info)
        else:
            for name, info in self.agents.items():
                if agent_type is None or info.get("type") == agent_type.value:
                    agents.append(info)

        return agents

    async def check_agent_health(self, agent_name: str) -> Dict[str, Any]:
        """Check the health of an agent"""
        health_info = {
            "agent_name": agent_name,
            "status": "unknown",
            "last_check": datetime.utcnow().isoformat() + 'Z'
        }

        agent_info = await self.get_agent_info(agent_name)
        if agent_info:
            # Check if agent was seen recently
            last_seen = agent_info.get("last_seen")
            if last_seen:
                last_seen_dt = datetime.fromisoformat(last_seen.replace('Z', '+00:00'))
                time_diff = datetime.utcnow().replace(tzinfo=last_seen_dt.tzinfo) - last_seen_dt

                if time_diff < timedelta(minutes=5):
                    health_info["status"] = "healthy"
                else:
                    health_info["status"] = "stale"
            else:
                health_info["status"] = "no_last_seen"

        self.health_checks[agent_name] = health_info
        return health_info


class CacheManager:
    """
    Distributed cache manager using Redis

    Provides caching functionality for agent responses and shared data.
    """

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis: Optional[redis.Redis] = None
        self.logger = logging.getLogger("CacheManager")

    async def connect(self):
        """Connect to Redis"""
        try:
            self.redis = redis.from_url(self.redis_url, decode_responses=True)
            await self.redis.ping()
            self.logger.info("Connected to Redis for caching")
        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            raise

    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self.redis:
            return None

        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
        except Exception as e:
            self.logger.error(f"Error getting from cache: {e}")

        return None

    async def set(self, key: str, value: Any, ttl_seconds: int = 3600):
        """Set value in cache with TTL"""
        if not self.redis:
            return

        try:
            await self.redis.setex(key, ttl_seconds, json.dumps(value))
        except Exception as e:
            self.logger.error(f"Error setting cache: {e}")

    async def delete(self, key: str):
        """Delete value from cache"""
        if not self.redis:
            return

        try:
            await self.redis.delete(key)
        except Exception as e:
            self.logger.error(f"Error deleting from cache: {e}")

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if not self.redis:
            return False

        try:
            return await self.redis.exists(key) > 0
        except Exception as e:
            self.logger.error(f"Error checking cache existence: {e}")
            return False


class ConfigurationManager:
    """
    Configuration manager for agent settings

    Loads configuration from AWS Secrets Manager, environment variables, or local files.
    """

    def __init__(self, region_name: str = "us-east-1"):
        self.region_name = region_name
        self.secrets_client = None
        self.logger = logging.getLogger("ConfigurationManager")
        self.cache: Dict[str, Any] = {}

    def initialize_aws(self):
        """Initialize AWS clients"""
        try:
            self.secrets_client = boto3.client('secretsmanager', region_name=self.region_name)
        except Exception as e:
            self.logger.error(f"Failed to initialize AWS clients: {e}")

    async def get_secret(self, secret_name: str) -> Optional[Dict[str, Any]]:
        """Get secret from AWS Secrets Manager"""
        if secret_name in self.cache:
            return self.cache[secret_name]

        if not self.secrets_client:
            self.initialize_aws()

        try:
            response = self.secrets_client.get_secret_value(SecretId=secret_name)
            secret_value = response['SecretString']
            secret_data = json.loads(secret_value)
            self.cache[secret_name] = secret_data
            return secret_data
        except ClientError as e:
            self.logger.error(f"Error retrieving secret {secret_name}: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Error parsing secret {secret_name}: {e}")
            return None

    def get_environment_variable(self, key: str, default: Any = None) -> Any:
        """Get environment variable"""
        import os
        return os.getenv(key, default)

    async def load_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """Load configuration for a specific agent"""
        config = {}

        # Try to load from AWS Secrets Manager first
        secret_name = f"groceryoptima/agent-configurations-{agent_name}"
        secret_data = await self.get_secret(secret_name)

        if secret_data:
            config.update(secret_data)

        # Override with environment variables
        env_prefix = f"GROCERYOPTIMA_{agent_name.upper()}_"
        import os
        for key, value in os.environ.items():
            if key.startswith(env_prefix):
                config_key = key[len(env_prefix):].lower()
                config[config_key] = value

        return config


class MetricsCollector:
    """
    Metrics collection and reporting for agents

    Collects performance metrics and reports them to CloudWatch.
    """

    def __init__(self, agent_name: str, region_name: str = "us-east-1"):
        self.agent_name = agent_name
        self.region_name = region_name
        self.cloudwatch_client = None
        self.logger = logging.getLogger(f"MetricsCollector.{agent_name}")
        self.metrics_buffer: List[Dict[str, Any]] = []
        self.buffer_size = 20

    def initialize_aws(self):
        """Initialize AWS clients"""
        try:
            self.cloudwatch_client = boto3.client('cloudwatch', region_name=self.region_name)
        except Exception as e:
            self.logger.error(f"Failed to initialize AWS CloudWatch client: {e}")

    def record_metric(self, metric_name: str, value: float, unit: str = "Count",
                     dimensions: Optional[Dict[str, str]] = None):
        """Record a metric"""
        metric_data = {
            'MetricName': metric_name,
            'Value': value,
            'Unit': unit,
            'Timestamp': datetime.utcnow(),
            'Dimensions': [
                {'Name': 'AgentName', 'Value': self.agent_name}
            ]
        }

        if dimensions:
            for name, value in dimensions.items():
                metric_data['Dimensions'].append({'Name': name, 'Value': value})

        self.metrics_buffer.append(metric_data)

        # Flush if buffer is full
        if len(self.metrics_buffer) >= self.buffer_size:
            self.flush_metrics()

    def record_request(self, method: str, duration_ms: float, success: bool = True):
        """Record request metrics"""
        self.record_metric("RequestsTotal", 1, "Count", {"Method": method, "Status": "success" if success else "error"})
        if success:
            self.record_metric("RequestDuration", duration_ms, "Milliseconds", {"Method": method})
        else:
            self.record_metric("RequestErrors", 1, "Count", {"Method": method})

    def record_error(self, error_type: str, error_message: str):
        """Record error metrics"""
        self.record_metric("ErrorsTotal", 1, "Count", {"ErrorType": error_type})
        self.logger.error(f"Recorded error: {error_type} - {error_message}")

    def flush_metrics(self):
        """Flush metrics to CloudWatch"""
        if not self.metrics_buffer:
            return

        if not self.cloudwatch_client:
            self.initialize_aws()

        if self.cloudwatch_client:
            try:
                self.cloudwatch_client.put_metric_data(
                    Namespace='GroceryOptima/Agents',
                    MetricData=self.metrics_buffer
                )
                self.logger.debug(f"Flushed {len(self.metrics_buffer)} metrics to CloudWatch")
                self.metrics_buffer.clear()
            except Exception as e:
                self.logger.error(f"Failed to flush metrics to CloudWatch: {e}")


class BaseAgent(MCPAgent, ABC):
    """
    Base class for all GroceryOptima agents

    Provides common functionality like configuration management, metrics collection,
    caching, and health monitoring.
    """

    def __init__(self, config: AgentConfig):
        super().__init__(config.name, config.capabilities)
        self.config = config
        self.status = AgentStatus.INITIALIZING
        self.metrics = AgentMetrics()
        self.start_time = time.time()

        # Initialize components
        self.cache_manager = None
        self.config_manager = ConfigurationManager()
        self.metrics_collector = MetricsCollector(config.name)

        # Register additional handlers
        self.register_handler("metrics", self._handle_metrics)
        self.register_handler("status", self._handle_status)

    async def initialize(self):
        """Initialize the agent"""
        try:
            self.logger.info(f"Initializing agent {self.config.name}")

            # Load configuration
            agent_config = await self.config_manager.load_agent_config(self.config.name)
            if agent_config:
                self.logger.info(f"Loaded configuration for {self.config.name}")

            # Initialize cache manager if Redis URL is provided
            redis_url = agent_config.get("redis_url") if agent_config else None
            if redis_url:
                self.cache_manager = CacheManager(redis_url)
                await self.cache_manager.connect()

            self.status = AgentStatus.READY
            self.logger.info(f"Agent {self.config.name} initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize agent {self.config.name}: {e}")
            self.status = AgentStatus.ERROR
            raise

    async def _handle_metrics(self, message: MCPMessage) -> Any:
        """Handle metrics requests"""
        self.metrics.uptime_seconds = time.time() - self.start_time
        return self.metrics.to_dict()

    async def _handle_status(self, message: MCPMessage) -> Any:
        """Handle status requests"""
        return {
            "agent_name": self.config.name,
            "status": self.status.value,
            "version": self.config.version,
            "type": self.config.type.value,
            "capabilities": self.config.capabilities,
            "uptime_seconds": time.time() - self.start_time,
            "pending_requests": len(self.pending_requests)
        }

    async def handle_message(self, message: MCPMessage) -> Optional[MCPMessage]:
        """Override to add metrics collection"""
        start_time = time.time()

        try:
            self.metrics.requests_received += 1
            response = await super().handle_message(message)

            if response and response.type == MessageType.RESPONSE:
                self.metrics.requests_completed += 1
                duration_ms = (time.time() - start_time) * 1000
                self.metrics.average_response_time = (
                    (self.metrics.average_response_time * (self.metrics.requests_completed - 1)) +
                    duration_ms
                ) / self.metrics.requests_completed

                # Record metrics
                if hasattr(message, 'method') and message.method:
                    self.metrics_collector.record_request(message.method, duration_ms, True)

            return response

        except Exception as e:
            self.metrics.requests_failed += 1
            self.metrics.error_count += 1
            self.metrics.last_error = str(e)

            # Record error metrics
            if hasattr(message, 'method') and message.method:
                duration_ms = (time.time() - start_time) * 1000
                self.metrics_collector.record_request(message.method, duration_ms, False)
                self.metrics_collector.record_error(type(e).__name__, str(e))

            raise

    async def shutdown(self):
        """Shutdown the agent gracefully"""
        self.logger.info(f"Shutting down agent {self.config.name}")
        self.status = AgentStatus.SHUTDOWN

        if self.cache_manager:
            await self.cache_manager.disconnect()

        await super().stop()

    @abstractmethod
    async def process_request(self, method: str, params: Dict[str, Any]) -> Any:
        """Process a specific request - must be implemented by subclasses"""
        pass


# Utility functions
async def create_agent_registry(redis_url: str = "redis://localhost:6379") -> AgentRegistry:
    """Factory function to create and initialize agent registry"""
    registry = AgentRegistry(redis_url)
    await registry.connect()
    return registry


async def create_cache_manager(redis_url: str = "redis://localhost:6379") -> CacheManager:
    """Factory function to create and initialize cache manager"""
    cache = CacheManager(redis_url)
    await cache.connect()
    return cache


def create_agent_config(name: str, agent_type: AgentType, **kwargs) -> AgentConfig:
    """Factory function to create agent configuration"""
    return AgentConfig(name=name, type=agent_type, **kwargs)


# Example agent implementation
class ExampleAgent(BaseAgent):
    """Example implementation of a GroceryOptima agent"""

    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.register_handler("example_method", self.handle_example_method)

    async def process_request(self, method: str, params: Dict[str, Any]) -> Any:
        """Process agent-specific requests"""
        if method == "example_method":
            return await self.handle_example_method_internal(params)
        else:
            raise Exception(f"Unknown method: {method}")

    async def handle_example_method_internal(self, params: Dict[str, Any]) -> Any:
        """Handle example method implementation"""
        return {
            "message": "Example method executed successfully",
            "params": params,
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }


# Test function
async def test_framework():
    """Test the MCP framework components"""
    logger.info("Testing MCP Framework")

    # Test agent configuration
    config = create_agent_config(
        name="test-agent",
        agent_type=AgentType.ORCHESTRATION,
        capabilities=["test", "example"],
        description="Test agent for framework validation"
    )

    logger.info(f"Created agent config: {config}")

    # Test agent creation
    agent = ExampleAgent(config)
    logger.info(f"Created agent: {agent.get_status()}")

    logger.info("MCP Framework test completed successfully")


if __name__ == "__main__":
    # Run test when module is executed directly
    asyncio.run(test_framework())
