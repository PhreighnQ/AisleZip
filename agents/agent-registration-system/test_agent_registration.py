"""
Comprehensive Test Suite for Agent Registration System

This module provides extensive tests for the agent registration system,
covering database operations, agent registration, discovery, health monitoring,
load balancing, metrics collection, and MCP protocol integration.
"""

import asyncio
import pytest
import json
import uuid
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Agent Registration System components
from . import (
    AgentRegistry, AgentMetadata, AgentInstance, AgentStatus, HealthStatus,
    AgentCapability, HealthCheckResult, AgentMetrics, DatabaseConnection,
    MCPProtocol, MessageType, ErrorCode
)
from ..mcp_framework import AgentType


class TestDataStructures:
    """Test core data structures"""

    def test_agent_metadata_creation(self):
        """Test creating AgentMetadata"""
        metadata = AgentMetadata(
            agent_id="test-agent",
            name="Test Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="Test agent for unit testing",
            capabilities=["test", "mock"],
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 30, "retries": 3},
            tags=["testing", "mock"],
            registered_by="test_system"
        )

        assert metadata.agent_id == "test-agent"
        assert metadata.name == "Test Agent"
        assert metadata.type == AgentType.SPECIALIZED
        assert metadata.version == "1.0.0"
        assert "test" in metadata.capabilities
        assert metadata.endpoints["api"] == "/api/v1"
        assert metadata.configuration["timeout"] == 30
        assert "testing" in metadata.tags
        assert metadata.registered_by == "test_system"

    def test_agent_instance_creation(self):
        """Test creating AgentInstance"""
        instance = AgentInstance(
            instance_id="test-instance-001",
            agent_id="test-agent",
            host="localhost",
            port=8080,
            status=AgentStatus.ACTIVE,
            health_status=HealthStatus.HEALTHY,
            load_score=0.3,
            protocol="http",
            api_key="test_key_123",
            total_requests=150,
            successful_requests=145
        )

        assert instance.instance_id == "test-instance-001"
        assert instance.agent_id == "test-agent"
        assert instance.host == "localhost"
        assert instance.port == 8080
        assert instance.status == AgentStatus.ACTIVE
        assert instance.health_status == HealthStatus.HEALTHY
        assert instance.load_score == 0.3
        assert instance.base_url == "http://localhost:8080"
        assert instance.success_rate == 145 / 150

    def test_health_check_result_creation(self):
        """Test creating HealthCheckResult"""
        result = HealthCheckResult(
            instance_id="test-instance-001",
            agent_id="test-agent",
            status=HealthStatus.HEALTHY,
            response_time=0.5,
            details={"version": "1.0.0", "uptime": "2h 30m"}
        )

        assert result.instance_id == "test-instance-001"
        assert result.agent_id == "test-agent"
        assert result.status == HealthStatus.HEALTHY
        assert result.response_time == 0.5
        assert result.details["version"] == "1.0.0"

    def test_agent_metrics_creation(self):
        """Test creating AgentMetrics"""
        metrics = AgentMetrics(
            agent_id="test-agent",
            instance_id="test-instance-001",
            metric_name="requests_per_second",
            metric_value=25.5,
            unit="requests/second",
            labels={"endpoint": "/api/v1"}
        )

        assert metrics.agent_id == "test-agent"
        assert metrics.instance_id == "test-instance-001"
        assert metrics.metric_name == "requests_per_second"
        assert metrics.metric_value == 25.5
        assert metrics.unit == "requests/second"
        assert metrics.labels["endpoint"] == "/api/v1"


class TestDatabaseConnection:
    """Test database connection functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import DatabaseConfig
        self.config = DatabaseConfig(
            db_host="localhost",
            db_name="test_db",
            db_user="test_user",
            db_password="test_pass"
        )
        self.db = DatabaseConnection(self.config)

    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test database connection initialization"""
        with patch('asyncpg.create_pool', new_callable=AsyncMock) as mock_pool:
            mock_pool.return_value = AsyncMock()

            await self.db.initialize()

            assert self.db.pool is not None
            mock_pool.assert_called_once()

    @pytest.mark.asyncio
    async def test_connection_context_manager(self):
        """Test database connection context manager"""
        mock_connection = AsyncMock()
        mock_pool = AsyncMock()
        mock_pool.acquire.return_value.__aenter__.return_value = mock_connection
        self.db.pool = mock_pool

        async with self.db.get_connection() as conn:
            assert conn == mock_connection

        mock_pool.acquire.assert_called_once()


@pytest.mark.asyncio
class TestAgentRegistry:
    """Test AgentRegistry functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentRegistrationConfig
        self.config = AgentRegistrationConfig()
        self.registry = AgentRegistry(self.config)

    def test_registry_initialization(self):
        """Test registry initialization"""
        assert self.registry.config == self.config
        assert self.registry.db is not None
        assert self.registry.cache == {}
        assert self.registry.health_monitor_task is None
        assert len(self.registry.message_handlers) > 0

        # Check required message handlers
        required_handlers = [
            'register_agent', 'unregister_agent', 'update_agent_status',
            'discover_agents', 'get_agent_health', 'get_agent_metrics',
            'report_health', 'report_metrics'
        ]

        for handler in required_handlers:
            assert handler in self.registry.message_handlers

    @pytest.mark.asyncio
    async def test_agent_registration_success(self):
        """Test successful agent registration"""
        metadata = AgentMetadata(
            agent_id="test-agent",
            name="Test Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="Test agent",
            capabilities=["test"],
            endpoints={"api": "/api/v1"},
            configuration={}
        )

        instance = AgentInstance(
            instance_id="test-instance-001",
            agent_id="test-agent",
            host="localhost",
            port=8080
        )

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            result = await self.registry.register_agent(metadata, instance)

            assert result is True

    @pytest.mark.asyncio
    async def test_agent_registration_failure(self):
        """Test agent registration failure"""
        metadata = AgentMetadata(
            agent_id="test-agent",
            name="Test Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="Test agent",
            capabilities=["test"],
            endpoints={"api": "/api/v1"},
            configuration={}
        )

        instance = AgentInstance(
            instance_id="test-instance-001",
            agent_id="test-agent",
            host="localhost",
            port=8080
        )

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.execute.side_effect = Exception("DB Error")

            result = await self.registry.register_agent(metadata, instance)

            assert result is False

    @pytest.mark.asyncio
    async def test_agent_discovery(self):
        """Test agent discovery"""
        mock_rows = [
            {
                'agent_id': 'test-agent',
                'name': 'Test Agent',
                'type': 'SPECIALIZED',
                'version': '1.0.0',
                'description': 'Test agent',
                'capabilities': '["test", "mock"]',
                'endpoints': '{"api": "/api/v1"}',
                'configuration': '{}',
                'tags': '["testing"]',
                'metadata': '{}',
                'registered_at': datetime.utcnow().isoformat(),
                'last_updated': datetime.utcnow().isoformat(),
                'registered_by': 'test_system',
                'instance_id': 'instance-001',
                'host': 'localhost',
                'port': 8080,
                'instance_status': 'active',
                'health_status': 'healthy',
                'load_score': 0.2,
                'protocol': 'http',
                'last_health_check': datetime.utcnow().isoformat(),
                'total_requests': 100,
                'successful_requests': 98
            }
        ]

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_rows

            agents = await self.registry.discover_agents()

            assert len(agents) == 1
            assert agents[0]['metadata']['agent_id'] == 'test-agent'
            assert len(agents[0]['instances']) == 1

    @pytest.mark.asyncio
    async def test_agent_discovery_with_filters(self):
        """Test agent discovery with filters"""
        mock_rows = [
            {
                'agent_id': 'item-parser',
                'name': 'Item Parser',
                'type': 'SPECIALIZED',
                'version': '1.0.0',
                'capabilities': '["item_parsing"]',
                'endpoints': '{"api": "/api/v1"}',
                'configuration': '{}',
                'tags': '["nlp"]',
                'instance_id': 'parser-001',
                'host': 'localhost',
                'port': 8001,
                'instance_status': 'active',
                'health_status': 'healthy'
            }
        ]

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_rows

            # Test capability filter
            agents = await self.registry.discover_agents(
                capability_filter=["item_parsing"]
            )
            assert len(agents) == 1

            # Test type filter
            agents = await self.registry.discover_agents(
                type_filter=AgentType.SPECIALIZED
            )
            assert len(agents) == 1

    @pytest.mark.asyncio
    async def test_get_agent_instances(self):
        """Test getting agent instances"""
        mock_rows = [
            {
                'instance_id': 'instance-001',
                'agent_id': 'test-agent',
                'host': 'localhost',
                'port': 8080,
                'status': 'active',
                'health_status': 'healthy',
                'load_score': 0.3,
                'protocol': 'http',
                'api_key': 'key123',
                'jwt_token': 'token123',
                'last_health_check': datetime.utcnow().isoformat(),
                'consecutive_failures': 0,
                'total_requests': 100,
                'successful_requests': 95,
                'registered_at': datetime.utcnow().isoformat(),
                'last_updated': datetime.utcnow().isoformat()
            }
        ]

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_rows

            instances = await self.registry.get_agent_instances("test-agent")

            assert len(instances) == 1
            assert instances[0].instance_id == "instance-001"
            assert instances[0].host == "localhost"
            assert instances[0].port == 8080
            assert instances[0].success_rate == 0.95

    @pytest.mark.asyncio
    async def test_select_best_instance(self):
        """Test selecting best instance"""
        instances = [
            AgentInstance("inst1", "agent1", "host1", 8080, load_score=0.1, health_status=HealthStatus.HEALTHY),
            AgentInstance("inst2", "agent1", "host2", 8080, load_score=0.8, health_status=HealthStatus.HEALTHY),
            AgentInstance("inst3", "agent1", "host3", 8080, load_score=0.2, health_status=HealthStatus.DEGRADED)
        ]

        with patch.object(self.registry, 'get_agent_instances', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = instances

            best_instance = await self.registry.select_best_instance("agent1")

            assert best_instance is not None
            assert best_instance.instance_id == "inst1"  # Lowest load score

    @pytest.mark.asyncio
    async def test_perform_health_check_success(self):
        """Test successful health check"""
        instance = AgentInstance("test-instance", "test-agent", "localhost", 8080)

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            with patch.object(self.registry, '_check_instance_health', new_callable=AsyncMock) as mock_check:
                mock_check.return_value = (HealthStatus.HEALTHY, None, {"version": "1.0.0"})

                result = await self.registry.perform_health_check("test-instance")

                assert result is not None
                assert result.status == HealthStatus.HEALTHY
                assert result.details["version"] == "1.0.0"

    @pytest.mark.asyncio
    async def test_perform_health_check_failure(self):
        """Test failed health check"""
        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetchrow.return_value = None

            result = await self.registry.perform_health_check("nonexistent-instance")

            assert result is None

    @pytest.mark.asyncio
    async def test_record_metric(self):
        """Test recording metrics"""
        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            await self.registry.record_metric(
                agent_id="test-agent",
                instance_id="test-instance",
                metric_name="test_metric",
                metric_value=42.0,
                unit="count"
            )

            # Verify the execute was called
            mock_conn.return_value.__aenter__.return_value.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_metrics(self):
        """Test getting metrics"""
        mock_rows = [
            {
                'agent_id': 'test-agent',
                'instance_id': 'test-instance',
                'metric_name': 'requests_per_second',
                'metric_value': 25.5,
                'unit': 'requests/second',
                'timestamp': datetime.utcnow(),
                'labels': '{"endpoint": "/api/v1"}'
            }
        ]

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_rows

            metrics = await self.registry.get_metrics("test-agent")

            assert len(metrics) == 1
            assert metrics[0].metric_name == "requests_per_second"
            assert metrics[0].metric_value == 25.5

    # MCP Message Handler Tests

    @pytest.mark.asyncio
    async def test_register_agent_handler_success(self):
        """Test register_agent MCP handler success"""
        message = {
            "method": "register_agent",
            "params": {
                "agent_id": "test-agent",
                "name": "Test Agent",
                "type": "SPECIALIZED",
                "version": "1.0.0",
                "description": "Test agent",
                "capabilities": ["test"],
                "endpoints": {"api": "/api/v1"},
                "host": "localhost",
                "port": 8080
            }
        }

        with patch.object(self.registry, 'register_agent', new_callable=AsyncMock) as mock_register:
            mock_register.return_value = True

            response = await self.registry.register_agent_handler(message)

            assert response["success"] is True
            assert "agent_id" in response
            assert "instance_id" in response

    @pytest.mark.asyncio
    async def test_register_agent_handler_failure(self):
        """Test register_agent MCP handler failure"""
        message = {
            "method": "register_agent",
            "params": {
                "agent_id": "test-agent",
                "name": "Test Agent",
                "type": "SPECIALIZED",
                "version": "1.0.0",
                "description": "Test agent",
                "capabilities": ["test"],
                "endpoints": {"api": "/api/v1"},
                "host": "localhost",
                "port": 8080
            }
        }

        with patch.object(self.registry, 'register_agent', new_callable=AsyncMock) as mock_register:
            mock_register.return_value = False

            response = await self.registry.register_agent_handler(message)

            assert response["success"] is False

    @pytest.mark.asyncio
    async def test_discover_agents_handler(self):
        """Test discover_agents MCP handler"""
        message = {
            "method": "discover_agents",
            "params": {
                "capability_filter": ["test"],
                "include_inactive": False
            }
        }

        with patch.object(self.registry, 'discover_agents', new_callable=AsyncMock) as mock_discover:
            mock_discover.return_value = [
                {
                    "metadata": {"agent_id": "test-agent", "name": "Test Agent"},
                    "instances": []
                }
            ]

            response = await self.registry.discover_agents_handler(message)

            assert "agents" in response
            assert len(response["agents"]) == 1

    @pytest.mark.asyncio
    async def test_get_agent_health_handler(self):
        """Test get_agent_health MCP handler"""
        message = {
            "method": "get_agent_health",
            "params": {"instance_id": "test-instance"}
        }

        with patch.object(self.registry, 'perform_health_check', new_callable=AsyncMock) as mock_check:
            mock_check.return_value = HealthCheckResult(
                "test-instance", "test-agent", HealthStatus.HEALTHY, 0.5
            )

            response = await self.registry.get_agent_health_handler(message)

            assert "health_check" in response

    @pytest.mark.asyncio
    async def test_report_health_handler(self):
        """Test report_health MCP handler"""
        message = {
            "method": "report_health",
            "params": {
                "instance_id": "test-instance",
                "status": "healthy",
                "details": {"uptime": "1h 30m"}
            }
        }

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            response = await self.registry.report_health_handler(message)

            assert response["success"] is True

    @pytest.mark.asyncio
    async def test_report_metrics_handler(self):
        """Test report_metrics MCP handler"""
        message = {
            "method": "report_metrics",
            "params": {
                "agent_id": "test-agent",
                "instance_id": "test-instance",
                "metrics": [
                    {"name": "requests", "value": 100, "unit": "count"}
                ]
            }
        }

        with patch.object(self.registry, 'record_metric', new_callable=AsyncMock) as mock_record:
            response = await self.registry.report_metrics_handler(message)

            assert response["success"] is True
            mock_record.assert_called_once()


class TestConfiguration:
    """Test configuration functionality"""

    def test_config_creation(self):
        """Test creating configuration"""
        from .config import AgentRegistrationConfig

        config = AgentRegistrationConfig()

        assert config.system_name == "GroceryOptima Agent Registration System"
        assert config.environment == "development"
        assert config.max_agents_per_type == 10
        assert len(config.features) > 0

    def test_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, AgentRegistrationConfig

        config = AgentRegistrationConfig()
        issues = validate_config(config)

        # Default config should have minimal issues
        assert len(issues) <= 2  # May have some missing credentials

        # Test invalid config
        invalid_config = AgentRegistrationConfig()
        invalid_config.database.pool_min_size = 10
        invalid_config.database.pool_max_size = 5  # Invalid: min > max

        issues = validate_config(invalid_config)
        assert len(issues) > 0


class TestIntegration:
    """Integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentRegistrationConfig
        self.config = AgentRegistrationConfig()
        self.registry = AgentRegistry(self.config)

    @pytest.mark.asyncio
    async def test_full_registration_flow(self):
        """Test complete agent registration flow"""
        # Create agent metadata and instance
        metadata = AgentMetadata(
            agent_id="integration-test-agent",
            name="Integration Test Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="Agent for integration testing",
            capabilities=["integration_test"],
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 30},
            tags=["integration", "test"]
        )

        instance = AgentInstance(
            instance_id="integration-instance-001",
            agent_id="integration-test-agent",
            host="localhost",
            port=9001,
            status=AgentStatus.ACTIVE,
            api_key="integration_key_123"
        )

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            # Register agent
            success = await self.registry.register_agent(metadata, instance)
            assert success is True

            # Verify registration via MCP
            register_message = {
                "method": "register_agent",
                "params": {
                    "agent_id": "integration-test-agent-2",
                    "name": "Integration Test Agent 2",
                    "type": "SPECIALIZED",
                    "version": "1.0.0",
                    "description": "Second integration test agent",
                    "capabilities": ["integration_test"],
                    "endpoints": {"api": "/api/v1"},
                    "host": "localhost",
                    "port": 9002
                }
            }

            response = await self.registry.register_agent_handler(register_message)
            assert response["success"] is True

    @pytest.mark.asyncio
    async def test_discovery_and_selection_flow(self):
        """Test agent discovery and selection flow"""
        # Mock database responses
        mock_agents = [
            {
                'agent_id': 'item-parser',
                'name': 'Item Parser',
                'type': 'SPECIALIZED',
                'version': '1.0.0',
                'capabilities': '["item_parsing"]',
                'endpoints': '{"api": "/api/v1"}',
                'configuration': '{}',
                'tags': '["nlp"]',
                'instance_id': 'parser-001',
                'host': 'localhost',
                'port': 8001,
                'instance_status': 'active',
                'health_status': 'healthy',
                'load_score': 0.2,
                'total_requests': 100,
                'successful_requests': 98
            },
            {
                'agent_id': 'item-parser',
                'name': 'Item Parser',
                'type': 'SPECIALIZED',
                'version': '1.0.0',
                'capabilities': '["item_parsing"]',
                'endpoints': '{"api": "/api/v1"}',
                'configuration': '{}',
                'tags': '["nlp"]',
                'instance_id': 'parser-002',
                'host': 'localhost',
                'port': 8002,
                'instance_status': 'active',
                'health_status': 'healthy',
                'load_score': 0.5,
                'total_requests': 200,
                'successful_requests': 190
            }
        ]

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_agents
            mock_conn.return_value.__aenter__.return_value.fetchrow.return_value = mock_agents[0]

            # Discover agents
            agents = await self.registry.discover_agents(capability_filter=["item_parsing"])
            assert len(agents) == 1
            assert agents[0]['metadata']['agent_id'] == 'item-parser'
            assert len(agents[0]['instances']) == 2

            # Get instances
            instances = await self.registry.get_agent_instances('item-parser')
            assert len(instances) == 2

            # Select best instance (should be parser-001 with lower load)
            best_instance = await self.registry.select_best_instance('item-parser')
            assert best_instance is not None
            assert best_instance.instance_id == 'parser-001'

    @pytest.mark.asyncio
    async def test_health_monitoring_flow(self):
        """Test health monitoring flow"""
        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            # Mock instance data
            instance_data = {
                'instance_id': 'monitor-test',
                'agent_id': 'monitor-agent',
                'host': 'localhost',
                'port': 8080,
                'status': 'active',
                'health_status': 'healthy',
                'protocol': 'http'
            }
            mock_conn.return_value.__aenter__.return_value.fetchrow.return_value = instance_data

            with patch.object(self.registry, '_check_instance_health', new_callable=AsyncMock) as mock_check:
                mock_check.return_value = (HealthStatus.HEALTHY, None, {"status": "ok"})

                # Perform health check
                result = await self.registry.perform_health_check('monitor-test')

                assert result is not None
                assert result.status == HealthStatus.HEALTHY
                assert result.details["status"] == "ok"

    @pytest.mark.asyncio
    async def test_metrics_collection_flow(self):
        """Test metrics collection flow"""
        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            # Record metrics
            await self.registry.record_metric(
                agent_id="metrics-test-agent",
                instance_id="metrics-instance-001",
                metric_name="response_time",
                metric_value=0.5,
                unit="seconds",
                labels={"endpoint": "/api/v1/parse"}
            )

            # Get metrics
            mock_metrics = [{
                'agent_id': 'metrics-test-agent',
                'instance_id': 'metrics-instance-001',
                'metric_name': 'response_time',
                'metric_value': 0.5,
                'unit': 'seconds',
                'timestamp': datetime.utcnow(),
                'labels': '{"endpoint": "/api/v1/parse"}'
            }]

            mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_metrics

            metrics = await self.registry.get_metrics("metrics-test-agent")

            assert len(metrics) == 1
            assert metrics[0].metric_name == "response_time"
            assert metrics[0].metric_value == 0.5
            assert metrics[0].labels["endpoint"] == "/api/v1/parse"


# Performance and scalability tests
class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentRegistrationConfig
        self.config = AgentRegistrationConfig()
        self.registry = AgentRegistry(self.config)

    def test_data_structure_performance(self):
        """Test data structure creation performance"""
        import time

        # Test AgentMetadata creation
        start_time = time.time()
        for i in range(1000):
            metadata = AgentMetadata(
                agent_id=f"perf-agent-{i}",
                name=f"Performance Agent {i}",
                type=AgentType.SPECIALIZED,
                version="1.0.0",
                description=f"Performance test agent {i}",
                capabilities=["perf_test"],
                endpoints={"api": "/api/v1"},
                configuration={"index": i}
            )
        metadata_time = time.time() - start_time

        # Test AgentInstance creation
        start_time = time.time()
        for i in range(1000):
            instance = AgentInstance(
                instance_id=f"perf-instance-{i}",
                agent_id=f"perf-agent-{i % 10}",
                host="localhost",
                port=8000 + i,
                load_score=float(i) / 1000
            )
        instance_time = time.time() - start_time

        assert metadata_time < 0.5  # Should be very fast
        assert instance_time < 0.5  # Should be very fast

    def test_json_serialization_performance(self):
        """Test JSON serialization performance"""
        import time
        import json

        # Create large metadata object
        metadata = AgentMetadata(
            agent_id="large-agent",
            name="Large Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="Large agent for performance testing",
            capabilities=[f"capability_{i}" for i in range(100)],
            endpoints={f"endpoint_{i}": f"/api/v{i}" for i in range(50)},
            configuration={f"config_{i}": f"value_{i}" for i in range(100)},
            tags=[f"tag_{i}" for i in range(50)],
            metadata={f"meta_{i}": f"data_{i}" for i in range(200)}
        )

        # Test serialization
        start_time = time.time()
        for _ in range(100):
            json_data = metadata.to_dict()
            json_string = json.dumps(json_data)
        serialization_time = time.time() - start_time

        assert serialization_time < 1.0  # Should be reasonably fast


# Error handling and edge cases
class TestErrorHandling:
    """Test error handling and edge cases"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentRegistrationConfig
        self.config = AgentRegistrationConfig()
        self.registry = AgentRegistry(self.config)

    @pytest.mark.asyncio
    async def test_database_connection_failure(self):
        """Test handling database connection failure"""
        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.side_effect = Exception("Database connection failed")

            # Test registration failure
            metadata = AgentMetadata("test", "Test", AgentType.SPECIALIZED, "1.0.0", "test", [], {}, {})
            instance = AgentInstance("inst1", "test", "localhost", 8080)

            result = await self.registry.register_agent(metadata, instance)
            assert result is False

    @pytest.mark.asyncio
    async def test_invalid_agent_data(self):
        """Test handling invalid agent data"""
        # Test with empty agent_id
        metadata = AgentMetadata("", "Test", AgentType.SPECIALIZED, "1.0.0", "test", [], {}, {})

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            result = await self.registry.register_agent(metadata, None)
            assert result is False

    @pytest.mark.asyncio
    async def test_duplicate_registration(self):
        """Test handling duplicate agent registration"""
        metadata = AgentMetadata("duplicate-agent", "Test", AgentType.SPECIALIZED, "1.0.0", "test", [], {}, {})
        instance = AgentInstance("inst1", "duplicate-agent", "localhost", 8080)

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            # First registration should succeed
            result1 = await self.registry.register_agent(metadata, instance)
            assert result1 is True

            # Second registration should also succeed (ON CONFLICT DO UPDATE)
            result2 = await self.registry.register_agent(metadata, instance)
            assert result2 is True

    @pytest.mark.asyncio
    async def test_health_check_network_error(self):
        """Test handling network errors during health checks"""
        instance = AgentInstance("test", "agent", "invalid-host", 8080)

        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()

            with patch('aiohttp.ClientSession') as mock_session:
                mock_session.return_value.__aenter__.return_value.get.side_effect = aiohttp.ClientError("Network error")

                result = await self.registry._check_instance_health(instance)
                status, error, details = result

                assert status == HealthStatus.UNHEALTHY
                assert error is not None
                assert "Network error" in error

    @pytest.mark.asyncio
    async def test_empty_discovery_results(self):
        """Test handling empty discovery results"""
        with patch.object(self.registry.db, 'get_connection') as mock_conn:
            mock_conn.return_value.__aenter__.return_value = AsyncMock()
            mock_conn.return_value.__aenter__.return_value.fetch.return_value = []

            agents = await self.registry.discover_agents()
            assert agents == []

    @pytest.mark.asyncio
    async def test_no_instances_available(self):
        """Test handling when no instances are available"""
        with patch.object(self.registry, 'get_agent_instances', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = []

            instance = await self.registry.select_best_instance("nonexistent-agent")
            assert instance is None


# Demo and usage examples
async def demo_agent_registration_system():
    """Comprehensive demo of Agent Registration System"""
    print("=== Agent Registration System Comprehensive Demo ===")

    from .config import AgentRegistrationConfig

    # Create configuration
    config = AgentRegistrationConfig()

    # Create registry
    registry = AgentRegistry(config)
    await registry.initialize()

    try:
        # Demo 1: Agent Registration
        print("\n--- Demo 1: Agent Registration ---")

        # Register Item Parser Agent
        item_parser_metadata = AgentMetadata(
            agent_id="item-parser-agent",
            name="Item Parser Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="NLP-powered grocery list parsing",
            capabilities=["item_parsing", "data_processing"],
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 30, "max_batch_size": 100},
            tags=["nlp", "text_processing"]
        )

        item_parser_instance = AgentInstance(
            instance_id="item-parser-001",
            agent_id="item-parser-agent",
            host="localhost",
            port=8001,
            status=AgentStatus.ACTIVE,
            protocol="http",
            api_key="item_parser_key_demo",
            total_requests=150,
            successful_requests=145
        )

        success = await registry.register_agent(item_parser_metadata, item_parser_instance)
        print(f"Item Parser Agent registered: {success}")
        print(f"  Agent ID: {item_parser_metadata.agent_id}")
        print(f"  Instance: {item_parser_instance.instance_id}")
        print(f"  Success Rate: {item_parser_instance.success_rate:.1%}")

        # Register Orchestration Agent
        orchestration_metadata = AgentMetadata(
            agent_id="orchestration-agent",
            name="Orchestration Agent",
            type=AgentType.ORCHESTRATION,
            version="1.0.0",
            description="Master workflow coordinator",
            capabilities=["orchestration", "workflow_management"],
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 300, "max_concurrent_workflows": 50},
            tags=["orchestrator", "coordinator"]
        )

        orchestration_instance = AgentInstance(
            instance_id="orchestration-001",
            agent_id="orchestration-agent",
            host="localhost",
            port=8000,
            status=AgentStatus.ACTIVE,
            protocol="http",
            api_key="orchestration_key_demo"
        )

        success = await registry.register_agent(orchestration_metadata, orchestration_instance)
        print(f"Orchestration Agent registered: {success}")

        # Demo 2: Agent Discovery
        print("\n--- Demo 2: Agent Discovery ---")

        # Discover all agents
        all_agents = await registry.discover_agents()
        print(f"Total registered agents: {len(all_agents)}")

        for agent in all_agents:
            metadata = agent['metadata']
            instances = agent['instances']
            print(f"  • {metadata['name']} ({metadata['agent_id']})")
            print(f"    Type: {metadata['type']}")
            print(f"    Version: {metadata['version']}")
            print(f"    Capabilities: {', '.join(metadata['capabilities'])}")
            print(f"    Instances: {len(instances)}")
            if instances:
                print(f"    First Instance: {instances[0]['host']}:{instances[0]['port']}")

        # Discover agents by capability
        parsing_agents = await registry.discover_agents(capability_filter=["item_parsing"])
        print(f"\nAgents with item_parsing capability: {len(parsing_agents)}")

        # Discover orchestration agents
        orchestration_agents = await registry.discover_agents(type_filter=AgentType.ORCHESTRATION)
        print(f"Orchestration agents: {len(orchestration_agents)}")

        # Demo 3: Instance Selection and Load Balancing
        print("\n--- Demo 3: Instance Selection and Load Balancing ---")

        # Get all instances of item parser
        instances = await registry.get_agent_instances("item-parser-agent")
        print(f"Item Parser instances: {len(instances)}")

        for instance in instances:
            print(f"  • {instance.instance_id}: {instance.host}:{instance.port}")
            print(f"    Status: {instance.status.value}")
            print(f"    Health: {instance.health_status.value}")
            print(f"    Load: {instance.load_score:.2f}")
            print(f"    Success Rate: {instance.success_rate:.1%}")

        # Select best instance
        best_instance = await registry.select_best_instance("item-parser-agent")
        if best_instance:
            print(f"\nBest Item Parser instance: {best_instance.instance_id}")
            print(f"  URL: {best_instance.base_url}")
            print(f"  Load Score: {best_instance.load_score:.2f}")
            print(f"  Health Score: {best_instance.health_score:.2f}")

        # Demo 4: Health Monitoring
        print("\n--- Demo 4: Health Monitoring ---")

        # Perform health check
        health_result = await registry.perform_health_check("item-parser-001")
        if health_result:
            print(f"Health check for item-parser-001:")
            print(f"  Status: {health_result.status.value}")
            print(f"  Response Time: {health_result.response_time:.3f}s")
            if health_result.details:
                print(f"  Details: {health_result.details}")

        # Demo 5: Metrics Collection
        print("\n--- Demo 5: Metrics Collection ---")

        # Record some metrics
        metrics_data = [
            ("requests_per_second", 25.5, "requests/second", {"endpoint": "/api/v1/parse"}),
            ("memory_usage", 68.2, "percent", {"type": "heap"}),
            ("cpu_usage", 45.1, "percent", {"core": "average"}),
            ("active_connections", 12, "count", {})
        ]

        for metric_name, value, unit, labels in metrics_data:
            await registry.record_metric(
                agent_id="item-parser-agent",
                instance_id="item-parser-001",
                metric_name=metric_name,
                metric_value=value,
                unit=unit,
                labels=labels
            )
            print(f"Recorded metric: {metric_name} = {value} {unit}")

        # Get metrics
        metrics = await registry.get_metrics("item-parser-agent")
        print(f"\nRetrieved {len(metrics)} metrics")

        # Demo 6: MCP Protocol Integration
        print("\n--- Demo 6: MCP Protocol Integration ---")

        # Register agent via MCP
        register_message = {
            "method": "register_agent",
            "params": {
                "agent_id": "demo-mcp-agent",
                "name": "Demo MCP Agent",
                "type": "SPECIALIZED",
                "version": "1.0.0",
                "description": "Agent registered via MCP protocol",
                "capabilities": ["demo", "mcp"],
                "endpoints": {"api": "/api/v1", "health": "/health"},
                "host": "localhost",
                "port": 9999,
                "protocol": "http",
                "api_key": "demo_key_123"
            }
        }

        response = await registry.register_agent_handler(register_message)
        print(f"MCP Register Response: {response}")

        # Discover agents via MCP
        discover_message = {
            "method": "discover_agents",
            "params": {"capability_filter": ["demo"]}
        }

        response = await registry.discover_agents_handler(discover_message)
        print(f"MCP Discover Response: Found {len(response['agents'])} agents")

        # Report health via MCP
        health_message = {
            "method": "report_health",
            "params": {
                "instance_id": "item-parser-001",
                "status": "healthy",
                "details": {"uptime": "2h 30m", "active_requests": 5}
            }
        }

        response = await registry.report_health_handler(health_message)
        print(f"MCP Health Report Response: {response}")

        # Demo 7: Error Handling and Recovery
        print("\n--- Demo 7: Error Handling and Recovery ---")

        # Test with invalid instance ID
        invalid_health = await registry.perform_health_check("nonexistent-instance")
        print(f"Health check for nonexistent instance: {invalid_health}")

        # Test discovery with no results
        empty_agents = await registry.discover_agents(capability_filter=["nonexistent"])
        print(f"Discovery with nonexistent capability: {len(empty_agents)} agents found")

        # Test selecting instance for nonexistent agent
        no_instance = await registry.select_best_instance("nonexistent-agent")
        print(f"Best instance for nonexistent agent: {no_instance}")

        # Demo 8: Cleanup
        print("\n--- Demo 8: Cleanup ---")

        # Unregister demo agent
        unregister_result = await registry.unregister_agent("demo-mcp-agent")
        print(f"Demo agent unregistered: {unregister_result}")

        print("\n=== Demo Complete ===")
        print("Agent Registration System demonstrated:")
        print("  • Agent registration and metadata management")
        print("  • Agent discovery with filtering capabilities")
        print("  • Instance management and load balancing")
        print("  • Health monitoring and status tracking")
        print("  • Metrics collection and performance monitoring")
        print("  • MCP protocol integration for agent communication")
        print("  • Error handling and recovery mechanisms")
        print("  • Database persistence and querying")
        print("  • Scalable architecture for large agent fleets")

    finally:
        await registry.close()


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_agent_registration_system())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
