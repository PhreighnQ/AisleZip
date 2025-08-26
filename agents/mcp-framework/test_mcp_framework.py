"""
Test Suite for MCP Framework

This module provides comprehensive tests for the MCP Framework components,
including protocol validation, transport mechanisms, and agent functionality.
"""

import asyncio
import json
import pytest
from unittest.mock import Mock, AsyncMock
from datetime import datetime

# Import MCP Framework components
from .protocol import (
    MCPMessage, MCPProtocol, MCPAgent, MessageType, ErrorCode
)
from .framework import (
    AgentType, AgentStatus, AgentConfig, AgentMetrics,
    AgentRegistry, CacheManager, ConfigurationManager,
    MetricsCollector, BaseAgent
)
from .transports.base import AsyncMCPTransport
from .transports.redis_transport import RedisTransport
from .transports.http_transport import HTTPTransport
from .transports.websocket_transport import WebSocketTransport


class TestMCPProtocol:
    """Test MCP Protocol functionality"""

    def test_create_request(self):
        """Test request message creation"""
        request = MCPProtocol.create_request(
            method="test_method",
            params={"key": "value"},
            source_agent="test-agent",
            target_agent="target-agent"
        )

        assert request.type == MessageType.REQUEST
        assert request.method == "test_method"
        assert request.params == {"key": "value"}
        assert request.source_agent == "test-agent"
        assert request.target_agent == "target-agent"
        assert request.id is not None
        assert request.correlation_id is not None

    def test_create_response(self):
        """Test response message creation"""
        request_id = "test-request-id"
        response = MCPProtocol.create_response(
            request_id=request_id,
            result={"result": "success"},
            source_agent="responder",
            target_agent="requester"
        )

        assert response.type == MessageType.RESPONSE
        assert response.id == request_id
        assert response.result == {"result": "success"}
        assert response.source_agent == "responder"
        assert response.target_agent == "requester"

    def test_create_error(self):
        """Test error message creation"""
        request_id = "test-request-id"
        error = MCPProtocol.create_error(
            request_id=request_id,
            error_code=ErrorCode.METHOD_NOT_FOUND,
            message="Method not found",
            source_agent="agent",
            target_agent="client"
        )

        assert error.type == MessageType.ERROR
        assert error.id == request_id
        assert error.error["code"] == ErrorCode.METHOD_NOT_FOUND
        assert error.error["message"] == "Method not found"

    def test_message_serialization(self):
        """Test message serialization and deserialization"""
        original = MCPProtocol.create_request(
            method="serialize_test",
            params={"data": "test"},
            source_agent="serializer",
            target_agent="deserializer"
        )

        # Serialize to JSON
        json_str = original.to_json()

        # Deserialize from JSON
        deserialized = MCPMessage.from_json(json_str)

        assert deserialized.type == original.type
        assert deserialized.method == original.method
        assert deserialized.params == original.params
        assert deserialized.source_agent == original.source_agent
        assert deserialized.target_agent == original.target_agent
        assert deserialized.id == original.id


class TestMCPAgent:
    """Test MCP Agent functionality"""

    def test_agent_creation(self):
        """Test agent creation and configuration"""
        agent = MCPAgent("test-agent", ["test", "demo"])

        assert agent.name == "test-agent"
        assert "test" in agent.capabilities
        assert "demo" in agent.capabilities
        assert not agent.running

    def test_handler_registration(self):
        """Test message handler registration"""
        agent = MCPAgent("test-agent", [])

        async def test_handler(message):
            return {"handled": True}

        agent.register_handler("test_method", test_handler)

        assert "test_method" in agent.message_handlers
        assert agent.message_handlers["test_method"] == test_handler

    def test_default_handlers(self):
        """Test default message handlers"""
        agent = MCPAgent("test-agent", [])

        # Check that default handlers are registered
        assert "ping" in agent.message_handlers
        assert "capabilities" in agent.message_handlers
        assert "health" in agent.message_handlers

    def test_agent_status(self):
        """Test agent status reporting"""
        agent = MCPAgent("test-agent", ["test"])

        status = agent.get_status()

        assert status["name"] == "test-agent"
        assert status["running"] is False
        assert "test" in status["capabilities"]
        assert "supported_methods" in status


class TestAgentFramework:
    """Test Agent Framework components"""

    def test_agent_config(self):
        """Test agent configuration"""
        config = AgentConfig(
            name="test-agent",
            type=AgentType.ITEM_PARSER,
            capabilities=["parsing", "nlp"],
            version="1.0.0"
        )

        assert config.name == "test-agent"
        assert config.type == AgentType.ITEM_PARSER
        assert "parsing" in config.capabilities
        assert "nlp" in config.capabilities
        assert config.version == "1.0.0"

    def test_agent_metrics(self):
        """Test agent metrics collection"""
        metrics = AgentMetrics()

        assert metrics.requests_received == 0
        assert metrics.requests_completed == 0
        assert metrics.average_response_time == 0.0

        # Simulate some activity
        metrics.requests_received = 10
        metrics.requests_completed = 8
        metrics.average_response_time = 150.0

        assert metrics.requests_received == 10
        assert metrics.requests_completed == 8
        assert metrics.average_response_time == 150.0

        # Test dictionary conversion
        metrics_dict = metrics.to_dict()
        assert metrics_dict["requests_received"] == 10
        assert metrics_dict["success_rate"] == 80.0  # 8/10 * 100

    def test_metrics_collector(self):
        """Test metrics collector (mock AWS)"""
        collector = MetricsCollector("test-agent")

        # Mock the CloudWatch client
        collector.cloudwatch_client = Mock()

        # Record a metric
        collector.record_metric("TestMetric", 1.0, unit="Count")

        # Check that metric was queued
        assert len(collector.metrics_buffer) == 1
        assert collector.metrics_buffer[0]["MetricName"] == "TestMetric"

    def test_base_agent(self):
        """Test base agent functionality"""
        config = AgentConfig(
            name="test-agent",
            type=AgentType.ORCHESTRATION,
            capabilities=["test"]
        )

        agent = BaseAgent(config)

        assert agent.name == "test-agent"
        assert agent.config == config
        assert agent.status == AgentStatus.INITIALIZING

        # Test status reporting
        status = agent.get_status()
        assert status["agent_name"] == "test-agent"
        assert status["status"] == "initializing"
        assert "test" in status["capabilities"]


@pytest.mark.asyncio
class TestTransports:
    """Test transport mechanisms"""

    async def test_redis_transport_creation(self):
        """Test Redis transport creation"""
        transport = RedisTransport("test-agent", "redis://localhost:6379")

        assert transport.agent_name == "test-agent"
        assert transport.redis_url == "redis://localhost:6379"
        assert not transport.connected

    async def test_http_transport_creation(self):
        """Test HTTP transport creation"""
        transport = HTTPTransport("test-agent", "http://localhost:8000", 8000)

        assert transport.agent_name == "test-agent"
        assert transport.base_url == "http://localhost:8000"
        assert transport.port == 8000
        assert not transport.connected

    async def test_websocket_transport_creation(self):
        """Test WebSocket transport creation"""
        transport = WebSocketTransport("test-agent", "ws://localhost:8001")

        assert transport.agent_name == "test-agent"
        assert transport.ws_url == "ws://localhost:8001"
        assert not transport.connected

    async def test_message_serialization_in_transport(self):
        """Test message handling in transport context"""
        transport = RedisTransport("test-agent")

        # Create a test message
        message = MCPProtocol.create_request(
            method="test",
            params={"data": "test"},
            source_agent="test-agent",
            target_agent="other-agent"
        )

        # Test message serialization (this would normally be done by transport)
        message_json = message.to_json()
        deserialized = MCPMessage.from_json(message_json)

        assert deserialized.method == message.method
        assert deserialized.params == message.params


@pytest.mark.asyncio
class TestIntegration:
    """Integration tests for MCP Framework"""

    async def test_agent_communication_mock(self):
        """Test agent communication with mocked transport"""
        # Create two agents
        agent1 = MCPAgent("agent1", ["test"])
        agent2 = MCPAgent("agent2", ["test"])

        # Mock transport for agent1
        mock_transport = AsyncMock()
        mock_transport.send_message = AsyncMock(return_value=True)
        agent1.transport = mock_transport

        # Register a handler on agent2
        async def echo_handler(message):
            return {"echo": message.params}

        agent2.register_handler("echo", echo_handler)

        # This test demonstrates the communication pattern
        # In a real scenario, both agents would need to be running
        # with actual transport connections

        assert agent1.name == "agent1"
        assert agent2.name == "agent2"
        assert "echo" in agent2.message_handlers

    async def test_message_flow(self):
        """Test complete message flow"""
        # Create a request message
        request = MCPProtocol.create_request(
            method="test_operation",
            params={"input": "test_data"},
            source_agent="client-agent",
            target_agent="service-agent"
        )

        # Simulate message processing
        assert request.type == MessageType.REQUEST
        assert request.method == "test_operation"
        assert request.params["input"] == "test_data"

        # Create a response
        response = MCPProtocol.create_response(
            request_id=request.id,
            result={"output": "processed_data"},
            source_agent="service-agent",
            target_agent="client-agent"
        )

        # Verify response
        assert response.type == MessageType.RESPONSE
        assert response.id == request.id
        assert response.result["output"] == "processed_data"


class TestUtilities:
    """Test utility functions and helpers"""

    def test_agent_type_enum(self):
        """Test AgentType enum"""
        assert AgentType.ITEM_PARSER.value == "item_parser"
        assert AgentType.CATALOG_MATCHING.value == "catalog_matching"
        assert AgentType.ORCHESTRATION.value == "orchestration"

    def test_agent_status_enum(self):
        """Test AgentStatus enum"""
        assert AgentStatus.READY.value == "ready"
        assert AgentStatus.BUSY.value == "busy"
        assert AgentStatus.ERROR.value == "error"

    def test_error_code_enum(self):
        """Test ErrorCode enum"""
        assert ErrorCode.METHOD_NOT_FOUND.value == -32601
        assert ErrorCode.INTERNAL_ERROR.value == -32603
        assert ErrorCode.TIMEOUT_ERROR.value == -32001


# Demo and example functions
async def demo_basic_functionality():
    """Demonstrate basic MCP Framework functionality"""
    print("=== MCP Framework Demo ===")

    # Create an agent
    agent = MCPAgent("demo-agent", ["demo", "test"])
    print(f"Created agent: {agent.name}")

    # Register a demo handler
    @agent.register_handler("demo_method")
    async def demo_handler(message):
        return {
            "message": "Demo method executed successfully",
            "params": message.params,
            "timestamp": datetime.utcnow().isoformat()
        }

    print("Registered demo method handler")

    # Create a test message
    test_message = MCPProtocol.create_request(
        method="demo_method",
        params={"demo_param": "test_value"},
        source_agent="test-client",
        target_agent="demo-agent"
    )

    print(f"Created test message: {test_message.id}")

    # Process the message (simulating agent message handling)
    response = await agent.handle_message(test_message)

    if response:
        print(f"Response: {response.result}")
    else:
        print("No response generated")

    print("=== Demo Completed ===")


if __name__ == "__main__":
    # Run the demo
    asyncio.run(demo_basic_functionality())

    # Run tests if pytest is available
    try:
        import pytest
        print("Running test suite...")
        pytest.main([__file__, "-v"])
    except ImportError:
        print("pytest not available, skipping automated tests")
        print("Run 'pip install pytest pytest-asyncio' to enable automated testing")
