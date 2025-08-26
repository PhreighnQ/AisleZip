"""
MCP Framework - Model Context Protocol for GroceryOptima Agents

This package provides a complete framework for building MCP-compatible agents
that can communicate and collaborate in the GroceryOptima system.

Key Features:
- Standardized communication protocol
- Multiple transport mechanisms (Redis, HTTP, WebSocket)
- Agent discovery and registration
- Health monitoring and metrics collection
- Configuration management
- Distributed caching
- Comprehensive logging and error handling

Quick Start:
    from mcp_framework import MCPAgent, AgentConfig, AgentType, RedisTransport

    # Create agent configuration
    config = AgentConfig(
        name="my-agent",
        type=AgentType.CATALOG_MATCHING,
        capabilities=["matching", "search"]
    )

    # Create agent with Redis transport
    agent = MCPAgent(config.name, config.capabilities)

    # Set up transport
    transport = RedisTransport(config.name)

    # Start agent
    await agent.start(transport)

    # Register custom handlers
    @agent.register_handler("custom_method")
    async def handle_custom(message):
        return {"result": "custom response"}

For more detailed documentation, see the README.md file.
"""

import logging
from typing import Dict, Any, Optional

# Core imports
from .protocol import (
    MCPMessage,
    MCPProtocol,
    MCPAgent,
    MessageType,
    ErrorCode
)

from .framework import (
    AgentType,
    AgentStatus,
    AgentConfig,
    AgentMetrics,
    AgentRegistry,
    CacheManager,
    ConfigurationManager,
    MetricsCollector,
    BaseAgent
)

from .transports import (
    MCPTransport,
    RedisTransport,
    HTTPTransport,
    WebSocketTransport
)

# Version information
__version__ = "1.0.0"
__author__ = "GroceryOptima Team"
__description__ = "Model Context Protocol Framework for GroceryOptima Agents"

# Configure default logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Global logger
logger = logging.getLogger(__name__)


# Utility functions for quick setup

def create_agent(name: str, capabilities: list = None, transport_type: str = "redis",
                **config_kwargs) -> BaseAgent:
    """
    Create and configure an MCP agent with default settings

    Args:
        name: Agent name
        capabilities: List of agent capabilities
        transport_type: Type of transport to use ("redis", "http", "websocket")
        **config_kwargs: Additional configuration parameters

    Returns:
        Configured BaseAgent instance
    """
    capabilities = capabilities or []

    # Create agent configuration
    config = AgentConfig(
        name=name,
        type=AgentType.ORCHESTRATION,  # Default type
        capabilities=capabilities,
        **config_kwargs
    )

    # Create agent
    agent = BaseAgent(config)

    logger.info(f"Created agent '{name}' with capabilities: {capabilities}")
    return agent


def create_redis_agent(name: str, redis_url: str = "redis://localhost:6379",
                      capabilities: list = None) -> tuple:
    """
    Create an agent with Redis transport

    Args:
        name: Agent name
        redis_url: Redis connection URL
        capabilities: List of agent capabilities

    Returns:
        Tuple of (agent, transport)
    """
    from .transports.redis_transport import RedisTransport

    agent = create_agent(name, capabilities, "redis")
    transport = RedisTransport(name, redis_url)

    return agent, transport


def create_http_agent(name: str, base_url: str = "http://localhost:8000",
                     port: int = 8000, capabilities: list = None) -> tuple:
    """
    Create an agent with HTTP transport

    Args:
        name: Agent name
        base_url: Base URL for HTTP endpoints
        port: Port for HTTP server
        capabilities: List of agent capabilities

    Returns:
        Tuple of (agent, transport)
    """
    from .transports.http_transport import HTTPTransport

    agent = create_agent(name, capabilities, "http")
    transport = HTTPTransport(name, base_url, port)

    return agent, transport


def create_websocket_agent(name: str, ws_url: str = "ws://localhost:8001",
                          capabilities: list = None) -> tuple:
    """
    Create an agent with WebSocket transport

    Args:
        name: Agent name
        ws_url: WebSocket URL
        capabilities: List of agent capabilities

    Returns:
        Tuple of (agent, transport)
    """
    from .transports.websocket_transport import WebSocketTransport

    agent = create_agent(name, capabilities, "websocket")
    transport = WebSocketTransport(name, ws_url)

    return agent, transport


# Agent orchestration utilities

class AgentOrchestrator:
    """
    Orchestrator for managing multiple MCP agents

    Provides centralized management, coordination, and monitoring
    of multiple agents in the system.
    """

    def __init__(self, registry_url: str = "redis://localhost:6379"):
        self.registry_url = registry_url
        self.registry: Optional[AgentRegistry] = None
        self.agents: Dict[str, BaseAgent] = {}
        self.logger = logging.getLogger("AgentOrchestrator")

    async def initialize(self):
        """Initialize the orchestrator"""
        try:
            # Create agent registry
            self.registry = AgentRegistry(self.registry_url)
            await self.registry.connect()

            self.logger.info("Agent Orchestrator initialized")

        except Exception as e:
            self.logger.error(f"Failed to initialize orchestrator: {e}")
            raise

    async def register_agent(self, agent: BaseAgent):
        """Register an agent with the orchestrator"""
        self.agents[agent.name] = agent

        if self.registry:
            agent_info = {
                "name": agent.name,
                "type": agent.config.type.value,
                "capabilities": agent.config.capabilities,
                "version": agent.config.version
            }
            await self.registry.register_agent(agent.name, agent_info)

        self.logger.info(f"Registered agent: {agent.name}")

    async def start_agent(self, agent_name: str):
        """Start a registered agent"""
        if agent_name not in self.agents:
            raise ValueError(f"Agent '{agent_name}' not registered")

        agent = self.agents[agent_name]
        if not agent.running:
            # This would need to be implemented based on transport
            self.logger.info(f"Started agent: {agent_name}")

    async def stop_agent(self, agent_name: str):
        """Stop a registered agent"""
        if agent_name in self.agents:
            agent = self.agents[agent_name]
            await agent.stop()
            self.logger.info(f"Stopped agent: {agent_name}")

    async def get_agent_status(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get status of an agent"""
        if agent_name in self.agents:
            agent = self.agents[agent_name]
            return agent.get_status()

        if self.registry:
            return await self.registry.get_agent_info(agent_name)

        return None

    async def list_agents(self) -> list:
        """List all registered agents"""
        if self.registry:
            agents = await self.registry.list_agents()
            return agents

        return [
            {
                "name": agent.name,
                "type": agent.config.type.value,
                "capabilities": agent.config.capabilities,
                "status": agent.status.value,
                "running": agent.running
            }
            for agent in self.agents.values()
        ]

    async def coordinate_agents(self, task: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Coordinate multiple agents to complete a task"""
        # This is a simplified implementation
        # In practice, this would involve complex workflow orchestration

        results = {}

        # Find agents with relevant capabilities
        capable_agents = []
        for agent in self.agents.values():
            if any(cap in agent.capabilities for cap in ["orchestration", "coordination"]):
                capable_agents.append(agent)

        if capable_agents:
            # Use the first orchestration-capable agent
            orchestrator_agent = capable_agents[0]

            # Send coordination request
            try:
                response = await orchestrator_agent.send_request(
                    target_agent=orchestrator_agent.name,
                    method="coordinate_task",
                    params={
                        "task": task,
                        "params": params,
                        "available_agents": [
                            {
                                "name": agent.name,
                                "capabilities": agent.capabilities
                            }
                            for agent in self.agents.values()
                        ]
                    }
                )
                results = response if response else {}
            except Exception as e:
                self.logger.error(f"Failed to coordinate agents: {e}")

        return results

    async def shutdown(self):
        """Shutdown the orchestrator and all agents"""
        self.logger.info("Shutting down Agent Orchestrator")

        # Stop all agents
        for agent in self.agents.values():
            try:
                await agent.stop()
            except Exception as e:
                self.logger.error(f"Error stopping agent {agent.name}: {e}")

        # Disconnect registry
        if self.registry:
            await self.registry.disconnect()


# Health monitoring utilities

class SystemHealthMonitor:
    """
    System-wide health monitoring for MCP agents

    Monitors agent health, system resources, and provides alerts.
    """

    def __init__(self, orchestrator: AgentOrchestrator):
        self.orchestrator = orchestrator
        self.logger = logging.getLogger("SystemHealthMonitor")
        self.health_checks: Dict[str, Dict[str, Any]] = {}
        self.alerts: list = []

    async def perform_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        health_status = {
            "timestamp": logging.time.time(),
            "overall_status": "healthy",
            "agents": {},
            "alerts": self.alerts.copy()
        }

        # Check each agent
        for agent_name in self.orchestrator.agents.keys():
            agent_status = await self.orchestrator.get_agent_status(agent_name)

            if agent_status:
                health_status["agents"][agent_name] = agent_status

                # Check if agent is unhealthy
                if not agent_status.get("running", False):
                    health_status["overall_status"] = "degraded"
                    self.alerts.append({
                        "type": "agent_unhealthy",
                        "agent": agent_name,
                        "message": f"Agent {agent_name} is not running",
                        "timestamp": logging.time.time()
                    })
            else:
                health_status["agents"][agent_name] = {"status": "unknown"}
                health_status["overall_status"] = "degraded"

        self.health_checks[str(logging.time.time())] = health_status
        return health_status

    def get_recent_alerts(self, limit: int = 10) -> list:
        """Get recent health alerts"""
        return self.alerts[-limit:] if self.alerts else []

    def clear_alerts(self):
        """Clear all alerts"""
        self.alerts.clear()


# Example usage and testing

async def demo_mcp_framework():
    """Demonstrate MCP Framework capabilities"""
    logger.info("=== MCP Framework Demo ===")

    try:
        # Create orchestrator
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        # Create sample agents
        agents = []

        # Item Parser Agent
        item_parser, item_transport = create_redis_agent(
            "item-parser-agent",
            capabilities=["text_parsing", "item_extraction", "nlp"]
        )
        agents.append((item_parser, item_transport))

        # Catalog Matching Agent
        catalog_matcher, catalog_transport = create_redis_agent(
            "catalog-matching-agent",
            capabilities=["product_matching", "fuzzy_search", "similarity"]
        )
        agents.append((catalog_matcher, catalog_transport))

        # Orchestration Agent
        orchestrator_agent, orch_transport = create_redis_agent(
            "orchestration-agent",
            capabilities=["orchestration", "coordination", "workflow"]
        )
        agents.append((orchestrator_agent, orch_transport))

        logger.info(f"Created {len(agents)} sample agents")

        # Register agents with orchestrator
        for agent, _ in agents:
            await orchestrator.register_agent(agent)

        # List registered agents
        registered_agents = await orchestrator.list_agents()
        logger.info(f"Registered agents: {[agent['name'] for agent in registered_agents]}")

        # Perform health check
        health_monitor = SystemHealthMonitor(orchestrator)
        health_status = await health_monitor.perform_health_check()
        logger.info(f"System health: {health_status['overall_status']}")

        # Demo coordination
        coordination_result = await orchestrator.coordinate_agents(
            "parse_and_match",
            {"text": "I need milk and bread", "store": "walmart"}
        )
        logger.info(f"Coordination result: {coordination_result}")

        # Cleanup
        await orchestrator.shutdown()

        logger.info("=== MCP Framework Demo Completed Successfully ===")

    except Exception as e:
        logger.error(f"MCP Framework demo failed: {e}")
        raise


if __name__ == "__main__":
    # Run demo when module is executed directly
    import asyncio
    asyncio.run(demo_mcp_framework())
