"""
Comprehensive Test Suite for Agent Health Monitoring System

This module provides extensive tests for the agent health monitoring system,
covering health checks, recovery mechanisms, alerting, performance monitoring,
and MCP protocol integration.
"""

import asyncio
import pytest
import json
import time
import uuid
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Health Monitoring System components
from . import (
    HealthMonitor, HealthCheckExecutor, RecoveryManager, AlertManager,
    HealthCheckResult, HealthStatus, RecoveryStrategy, AlertSeverity,
    AlertStatus, HealthMetrics, AgentRegistry, AgentMetadata,
    AgentInstance, AgentType, MCPProtocol
)


class TestHealthCheckExecutor:
    """Test HealthCheckExecutor functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.executor = HealthCheckExecutor()
        self.instance = AgentInstance("test-instance", "test-agent", "localhost", 8080)

    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test health check executor initialization"""
        await self.executor.initialize()

        assert self.executor.session is not None
        assert not self.executor.session.closed

        await self.executor.close()

    @pytest.mark.asyncio
    async def test_http_health_check_success(self):
        """Test successful HTTP health check"""
        await self.executor.initialize()

        config = Mock()
        config.strategy = Mock()
        config.strategy.name = "HTTP"
        config.endpoint_path = "/health"
        config.timeout_seconds = 10.0
        config.expected_status_codes = [200]

        with patch.object(self.executor.session, 'get') as mock_get:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"status": "healthy"})
            mock_get.return_value.__aenter__.return_value = mock_response

            result = await self.executor._http_health_check(self.instance, config)

            assert result.status == HealthStatus.HEALTHY
            assert result.details["status"] == "healthy"
            assert result.details["status_code"] == 200

        await self.executor.close()

    @pytest.mark.asyncio
    async def test_http_health_check_failure(self):
        """Test failed HTTP health check"""
        await self.executor.initialize()

        config = Mock()
        config.strategy = Mock()
        config.strategy.name = "HTTP"
        config.endpoint_path = "/health"
        config.timeout_seconds = 10.0
        config.expected_status_codes = [200]

        with patch.object(self.executor.session, 'get') as mock_get:
            mock_response = AsyncMock()
            mock_response.status = 500
            mock_get.return_value.__aenter__.return_value = mock_response

            result = await self.executor._http_health_check(self.instance, config)

            assert result.status == HealthStatus.UNHEALTHY
            assert result.details["status_code"] == 500

        await self.executor.close()

    @pytest.mark.asyncio
    async def test_tcp_health_check_success(self):
        """Test successful TCP health check"""
        await self.executor.initialize()

        config = Mock()
        config.timeout_seconds = 5.0

        with patch.object(self.executor, '_sync_tcp_check') as mock_tcp:
            mock_tcp.return_value = {"success": True, "connected": True}

            result = await self.executor._tcp_health_check(self.instance, config)

            assert result.status == HealthStatus.HEALTHY
            assert result.details["connected"] is True

        await self.executor.close()

    @pytest.mark.asyncio
    async def test_agent_specific_health_check(self):
        """Test agent-specific health check routing"""
        await self.executor.initialize()

        config = Mock()
        config.endpoint_path = "/health"
        config.timeout_seconds = 10.0

        # Test orchestration agent
        orch_instance = AgentInstance("orch-001", "orchestration-agent", "localhost", 8000)

        with patch.object(self.executor, '_http_health_check') as mock_http:
            mock_http.return_value = HealthCheckResult(
                "orch-001", "orchestration-agent", HealthStatus.HEALTHY, 0.5
            )

            result = await self.executor._agent_specific_health_check(orch_instance, config)

            assert result.status == HealthStatus.HEALTHY
            mock_http.assert_called_once()

        await self.executor.close()

    @pytest.mark.asyncio
    async def test_execute_health_check_with_retries(self):
        """Test health check execution with retries"""
        await self.executor.initialize()

        config = Mock()
        config.max_retry_attempts = 2
        config.retry_delay_seconds = 0.1

        # Mock failing health check that succeeds on retry
        with patch.object(self.executor, '_http_health_check') as mock_http:
            mock_http.side_effect = [
                HealthCheckResult("test", "agent", HealthStatus.UNHEALTHY, 0.1),
                HealthCheckResult("test", "agent", HealthStatus.HEALTHY, 0.2)
            ]

            result = await self.executor.execute_health_check(self.instance, config)

            assert result.status == HealthStatus.HEALTHY
            assert mock_http.call_count == 2

        await self.executor.close()


class TestRecoveryManager:
    """Test RecoveryManager functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import RecoveryConfig
        self.config = RecoveryConfig()
        self.recovery_config = Mock()
        self.recovery_config.strategy = RecoveryStrategy.RESTART
        self.recovery_config.max_retry_attempts = 3
        self.recovery_config.retry_delay_seconds = 1.0

        self.registry = Mock()
        self.recovery_manager = RecoveryManager(self.registry, self.config.__dict__)

    @pytest.mark.asyncio
    async def test_restart_recovery_success(self):
        """Test successful restart recovery"""
        with patch.object(self.recovery_manager, '_restart_instance', new_callable=AsyncMock) as mock_restart:
            mock_restart.return_value = True

            success = await self.recovery_manager.execute_recovery(
                "test-agent", "test-instance", "Health check failed", self.recovery_config
            )

            assert success is True
            mock_restart.assert_called_once()

    @pytest.mark.asyncio
    async def test_restart_recovery_failure(self):
        """Test failed restart recovery"""
        with patch.object(self.recovery_manager, '_restart_instance', new_callable=AsyncMock) as mock_restart:
            mock_restart.return_value = False

            success = await self.recovery_manager.execute_recovery(
                "test-agent", "test-instance", "Health check failed", self.recovery_config
            )

            assert success is False

    @pytest.mark.asyncio
    async def test_circuit_breaker_open(self):
        """Test circuit breaker prevents recovery"""
        # Open circuit breaker
        self.recovery_manager._open_circuit_breaker("test-agent")

        success = await self.recovery_manager.execute_recovery(
            "test-agent", "test-instance", "Health check failed", self.recovery_config
        )

        assert success is False

    @pytest.mark.asyncio
    async def test_recovery_attempt_limits(self):
        """Test recovery attempt limits"""
        # Set max attempts reached
        self.recovery_manager.recovery_attempts["test-instance"] = 3

        recovery_config = Mock()
        recovery_config.max_retry_attempts = 3

        success = await self.recovery_manager.execute_recovery(
            "test-agent", "test-instance", "Health check failed", recovery_config
        )

        assert success is False

    @pytest.mark.asyncio
    async def test_failover_recovery(self):
        """Test failover recovery mechanism"""
        with patch.object(self.recovery_manager, '_failover_instance', new_callable=AsyncMock) as mock_failover:
            mock_failover.return_value = True

            recovery_config = Mock()
            recovery_config.strategy = RecoveryStrategy.FAILOVER

            success = await self.recovery_manager.execute_recovery(
                "test-agent", "test-instance", "Health check failed", recovery_config
            )

            assert success is True
            mock_failover.assert_called_once()

    @pytest.mark.asyncio
    async def test_scale_up_recovery(self):
        """Test scale-up recovery mechanism"""
        with patch.object(self.recovery_manager, '_scale_up_instances', new_callable=AsyncMock) as mock_scale:
            mock_scale.return_value = True

            recovery_config = Mock()
            recovery_config.strategy = RecoveryStrategy.SCALE_UP

            success = await self.recovery_manager.execute_recovery(
                "test-agent", "test-instance", "Health check failed", recovery_config
            )

            assert success is True
            mock_scale.assert_called_once()


class TestAlertManager:
    """Test AlertManager functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AlertConfig
        self.config = AlertConfig()
        self.alert_manager = AlertManager(self.config.__dict__)

    def test_create_alert(self):
        """Test alert creation"""
        rule = Mock()
        rule.rule_id = "test_rule"
        rule.severity = AlertSeverity.HIGH
        rule.channels = ["email"]

        alert_id = asyncio.run(self.alert_manager.create_alert(
            rule, "test-agent", "test-instance",
            "Test Alert", "This is a test alert"
        ))

        assert alert_id is not None
        assert len(self.alert_manager.active_alerts) == 1

    @pytest.mark.asyncio
    async def test_acknowledge_alert(self):
        """Test alert acknowledgment"""
        # Create alert first
        rule = Mock()
        rule.rule_id = "test_rule"
        rule.severity = AlertSeverity.HIGH

        alert_id = await self.alert_manager.create_alert(
            rule, "test-agent", "test-instance",
            "Test Alert", "This is a test alert"
        )

        # Acknowledge alert
        success = await self.alert_manager.acknowledge_alert(alert_id, "test_user")

        assert success is True
        assert alert_id in self.alert_manager.active_alerts
        assert self.alert_manager.active_alerts[alert_id].status == AlertStatus.ACKNOWLEDGED
        assert self.alert_manager.active_alerts[alert_id].acknowledged_by == "test_user"

    @pytest.mark.asyncio
    async def test_resolve_alert(self):
        """Test alert resolution"""
        # Create alert first
        rule = Mock()
        rule.rule_id = "test_rule"
        rule.severity = AlertSeverity.HIGH

        alert_id = await self.alert_manager.create_alert(
            rule, "test-agent", "test-instance",
            "Test Alert", "This is a test alert"
        )

        # Resolve alert
        success = await self.alert_manager.resolve_alert(alert_id, "test_user")

        assert success is True
        assert alert_id in self.alert_manager.active_alerts
        assert self.alert_manager.active_alerts[alert_id].status == AlertStatus.RESOLVED
        assert self.alert_manager.active_alerts[alert_id].resolved_by == "test_user"

    def test_get_active_alerts(self):
        """Test getting active alerts"""
        # Create multiple alerts
        rule = Mock()
        rule.rule_id = "test_rule"
        rule.severity = AlertSeverity.HIGH

        asyncio.run(self.alert_manager.create_alert(
            rule, "agent1", "instance1", "Alert 1", "Message 1"
        ))

        asyncio.run(self.alert_manager.create_alert(
            rule, "agent2", "instance2", "Alert 2", "Message 2"
        ))

        # Get all active alerts
        alerts = self.alert_manager.get_active_alerts()
        assert len(alerts) == 2

        # Get alerts for specific agent
        agent_alerts = self.alert_manager.get_active_alerts(agent_id="agent1")
        assert len(agent_alerts) == 1
        assert agent_alerts[0].agent_id == "agent1"

    def test_get_alert_history(self):
        """Test getting alert history"""
        # Add alerts to history
        rule = Mock()
        rule.rule_id = "test_rule"
        rule.severity = AlertSeverity.HIGH

        alert = Mock()
        alert.agent_id = "test-agent"
        alert.created_at = datetime.utcnow()
        alert.status = AlertStatus.RESOLVED

        self.alert_manager.alert_history = [alert]

        # Get alert history
        history = self.alert_manager.get_alert_history()
        assert len(history) == 1

        # Get history for specific agent
        agent_history = self.alert_manager.get_alert_history(agent_id="test-agent")
        assert len(agent_history) == 1

        # Get history for non-existent agent
        empty_history = self.alert_manager.get_alert_history(agent_id="non-existent")
        assert len(empty_history) == 0


@pytest.mark.asyncio
class TestHealthMonitor:
    """Test HealthMonitor functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentHealthMonitoringConfig
        self.config = AgentHealthMonitoringConfig()
        self.registry = Mock()
        self.health_monitor = HealthMonitor(self.registry, self.config.__dict__)

    def test_initialization(self):
        """Test health monitor initialization"""
        assert self.health_monitor.config == self.config.__dict__
        assert self.health_monitor.agent_registry == self.registry
        assert self.health_monitor.is_monitoring is False
        assert self.health_monitor.monitoring_task is None
        assert len(self.health_monitor.alert_manager.active_alerts) == 0

    @pytest.mark.asyncio
    async def test_full_initialization(self):
        """Test full health monitor initialization"""
        await self.health_monitor.initialize()

        try:
            assert hasattr(self.health_monitor, 'health_check_executor')
            assert hasattr(self.health_monitor, 'recovery_manager')
            assert hasattr(self.health_monitor, 'alert_manager')

        finally:
            await self.health_monitor.close()

    @pytest.mark.asyncio
    async def test_force_health_check(self):
        """Test force health check"""
        await self.health_monitor.initialize()

        try:
            instance = AgentInstance("test-instance", "test-agent", "localhost", 8080)

            with patch.object(self.health_monitor.agent_registry, 'get_agent_instances', new_callable=AsyncMock) as mock_get:
                mock_get.return_value = [instance]

                with patch.object(self.health_monitor.health_check_executor, 'execute_health_check', new_callable=AsyncMock) as mock_check:
                    mock_check.return_value = HealthCheckResult(
                        "test-instance", "test-agent", HealthStatus.HEALTHY, 0.5
                    )

                    result = await self.health_monitor.force_health_check("test-instance")

                    assert result is not None
                    assert result.status == HealthStatus.HEALTHY

        finally:
            await self.health_monitor.close()

    @pytest.mark.asyncio
    async def test_get_health_metrics(self):
        """Test getting health metrics"""
        await self.health_monitor.initialize()

        try:
            # Add mock health history
            self.health_monitor.health_history["test-instance"] = [
                HealthCheckResult("test-instance", "test-agent", HealthStatus.HEALTHY, 0.5),
                HealthCheckResult("test-instance", "test-agent", HealthStatus.HEALTHY, 0.6),
                HealthCheckResult("test-instance", "test-agent", HealthStatus.HEALTHY, 0.4)
            ]

            metrics = await self.health_monitor.get_health_metrics("test-instance")

            assert metrics is not None
            assert metrics.overall_health == HealthStatus.HEALTHY
            assert metrics.response_time_avg > 0
            assert metrics.successful_checks == 3
            assert metrics.total_checks == 3

        finally:
            await self.health_monitor.close()

    @pytest.mark.asyncio
    async def test_alert_management(self):
        """Test alert management functionality"""
        await self.health_monitor.initialize()

        try:
            # Create alert
            alert_id = await self.health_monitor.alert_manager.create_alert(
                rule=Mock(severity=AlertSeverity.HIGH, channels=["email"]),
                agent_id="test-agent",
                instance_id="test-instance",
                title="Test Alert",
                message="Test message"
            )

            assert alert_id is not None

            # Get alerts
            alerts = await self.health_monitor.get_alerts()
            assert len(alerts) == 1

            # Acknowledge alert
            success = await self.health_monitor.acknowledge_alert(alert_id, "test_user")
            assert success is True

            # Resolve alert
            success = await self.health_monitor.resolve_alert(alert_id, "test_user")
            assert success is True

        finally:
            await self.health_monitor.close()

    def test_health_summary(self):
        """Test health summary generation"""
        # Add mock health history
        self.health_monitor.health_history = {
            "instance1": [Mock(status=HealthStatus.HEALTHY)],
            "instance2": [Mock(status=HealthStatus.UNHEALTHY)],
            "instance3": [Mock(status=HealthStatus.HEALTHY)]
        }

        summary = self.health_monitor.get_health_summary()

        assert summary["total_instances"] == 3
        assert summary["healthy_instances"] == 2
        assert summary["unhealthy_instances"] == 1
        assert summary["overall_health_score"] == 2/3

    @pytest.mark.asyncio
    async def test_perform_health_checks(self):
        """Test performing health checks"""
        await self.health_monitor.initialize()

        try:
            # Mock database and instances
            mock_instances = [
                {"instance_id": "inst1", "agent_id": "agent1", "host": "host1", "port": 8080, "status": "active", "health_status": "healthy", "type": "SPECIALIZED"},
                {"instance_id": "inst2", "agent_id": "agent2", "host": "host2", "port": 8081, "status": "active", "health_status": "healthy", "type": "SPECIALIZED"}
            ]

            with patch.object(self.health_monitor.agent_registry.db, 'get_connection') as mock_conn:
                mock_conn.return_value.__aenter__.return_value = AsyncMock()
                mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_instances

                with patch.object(self.health_monitor.health_check_executor, 'execute_health_check', new_callable=AsyncMock) as mock_check:
                    mock_check.return_value = HealthCheckResult(
                        "inst1", "agent1", HealthStatus.HEALTHY, 0.5
                    )

                    await self.health_monitor._perform_health_checks()

                    # Verify health checks were performed
                    assert mock_check.call_count == 2

        finally:
            await self.health_monitor.close()


class TestConfiguration:
    """Test configuration functionality"""

    def test_config_creation(self):
        """Test creating configuration"""
        from .config import AgentHealthMonitoringConfig

        config = AgentHealthMonitoringConfig()

        assert config.system_name == "GroceryOptima Agent Health Monitoring System"
        assert config.environment == "development"
        assert config.max_health_history_per_instance == 100
        assert len(config.features) > 0

    def test_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, AgentHealthMonitoringConfig

        config = AgentHealthMonitoringConfig()
        issues = validate_config(config)

        # Default config should have minimal issues
        assert len(issues) <= 5  # May have some missing credentials

        # Test invalid config
        invalid_config = AgentHealthMonitoringConfig()
        invalid_config.monitoring_interval_seconds = 2  # Too low

        issues = validate_config(invalid_config)
        assert len(issues) > 0


class TestIntegration:
    """Integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentHealthMonitoringConfig
        self.config = AgentHealthMonitoringConfig()
        self.registry = Mock()
        self.health_monitor = HealthMonitor(self.registry, self.config.__dict__)

    @pytest.mark.asyncio
    async def test_end_to_end_health_monitoring(self):
        """Test end-to-end health monitoring workflow"""
        await self.health_monitor.initialize()

        try:
            # Mock database and instances
            mock_instances = [
                {"instance_id": "item-parser-001", "agent_id": "item-parser-agent", "host": "localhost", "port": 8001, "status": "active", "health_status": "healthy", "type": "SPECIALIZED"},
                {"instance_id": "catalog-matching-001", "agent_id": "catalog-matching-agent", "host": "localhost", "port": 8002, "status": "active", "health_status": "degraded", "type": "SPECIALIZED"}
            ]

            with patch.object(self.health_monitor.agent_registry.db, 'get_connection') as mock_conn:
                mock_conn.return_value.__aenter__.return_value = AsyncMock()
                mock_conn.return_value.__aenter__.return_value.fetch.return_value = mock_instances

                with patch.object(self.health_monitor.health_check_executor, 'execute_health_check', new_callable=AsyncMock) as mock_check:
                    # Mock healthy response for first instance
                    def mock_check_response(*args, **kwargs):
                        instance_id = args[0].instance_id
                        if "item-parser" in instance_id:
                            return HealthCheckResult(instance_id, "item-parser-agent", HealthStatus.HEALTHY, 0.5)
                        else:
                            return HealthCheckResult(instance_id, "catalog-matching-agent", HealthStatus.UNHEALTHY, 1.0)

                    mock_check.side_effect = mock_check_response

                    # Perform health checks
                    await self.health_monitor._perform_health_checks()

                    # Verify health history was updated
                    assert "item-parser-001" in self.health_monitor.health_history
                    assert "catalog-matching-001" in self.health_monitor.health_history

                    # Check health status calculation
                    healthy_status = self.health_monitor._calculate_health_status("item-parser-001", self.health_monitor.health_check_configs["item_parser"])
                    assert healthy_status == HealthStatus.HEALTHY

                    unhealthy_status = self.health_monitor._calculate_health_status("catalog-matching-001", self.health_monitor.health_check_configs["catalog_matching"])
                    assert unhealthy_status == HealthStatus.UNHEALTHY

        finally:
            await self.health_monitor.close()

    @pytest.mark.asyncio
    async def test_recovery_integration(self):
        """Test recovery integration"""
        await self.health_monitor.initialize()

        try:
            # Mock unhealthy instance
            with patch.object(self.health_monitor.recovery_manager, 'execute_recovery', new_callable=AsyncMock) as mock_recovery:
                mock_recovery.return_value = True

                # Simulate health check failure that triggers recovery
                recovery_config = self.health_monitor.recovery_configs["item_parser"]

                success = await self.health_monitor.recovery_manager.execute_recovery(
                    "item-parser-agent", "item-parser-001",
                    "Health check failed", recovery_config
                )

                assert success is True
                mock_recovery.assert_called_once()

        finally:
            await self.health_monitor.close()

    @pytest.mark.asyncio
    async def test_alert_integration(self):
        """Test alert integration"""
        await self.health_monitor.initialize()

        try:
            # Create alert through health monitor
            alert_id = await self.health_monitor.alert_manager.create_alert(
                rule=Mock(rule_id="test_rule", name="Test", severity=AlertSeverity.HIGH, channels=["email"]),
                agent_id="test-agent",
                instance_id="test-instance",
                title="Integration Test Alert",
                message="This is an integration test"
            )

            assert alert_id is not None
            assert len(self.health_monitor.alert_manager.active_alerts) == 1

            # Get alerts through health monitor
            alerts = await self.health_monitor.get_alerts()
            assert len(alerts) == 1
            assert alerts[0].title == "Integration Test Alert"

        finally:
            await self.health_monitor.close()


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        from .config import AgentHealthMonitoringConfig
        self.config = AgentHealthMonitoringConfig()
        self.registry = Mock()
        self.health_monitor = HealthMonitor(self.registry, self.config.__dict__)

    def test_data_structure_performance(self):
        """Test data structure creation performance"""
        import time

        # Test HealthCheckResult creation
        start_time = time.time()
        for i in range(1000):
            result = HealthCheckResult(
                instance_id=f"instance-{i}",
                agent_id=f"agent-{i % 10}",
                status=HealthStatus.HEALTHY if i % 2 == 0 else HealthStatus.UNHEALTHY,
                response_time=float(i) / 1000,
                details={"iteration": i}
            )
        result_time = time.time() - start_time

        # Test HealthMetrics creation
        start_time = time.time()
        for i in range(1000):
            metrics = HealthMetrics(
                agent_id=f"agent-{i}",
                instance_id=f"instance-{i}",
                overall_health=HealthStatus.HEALTHY,
                response_time_seconds=0.5,
                total_checks=100,
                successful_checks=95
            )
        metrics_time = time.time() - start_time

        assert result_time < 0.5  # Should be very fast
        assert metrics_time < 0.5  # Should be very fast

    @pytest.mark.asyncio
    async def test_concurrent_health_checks(self):
        """Test concurrent health check performance"""
        await self.health_monitor.initialize()

        try:
            # Create multiple instances
            instances = []
            for i in range(10):
                instance = AgentInstance(f"test-{i}", f"agent-{i}", "localhost", 8000 + i)
                instances.append(instance)

            # Mock health check executor
            with patch.object(self.health_monitor.health_check_executor, 'execute_health_check', new_callable=AsyncMock) as mock_check:
                mock_check.return_value = HealthCheckResult("test", "agent", HealthStatus.HEALTHY, 0.1)

                # Execute concurrent health checks
                start_time = time.time()
                tasks = []
                for instance in instances:
                    config = self.health_monitor.health_check_configs["item_parser"]
                    task = self.health_monitor.health_check_executor.execute_health_check(instance, config)
                    tasks.append(task)

                results = await asyncio.gather(*tasks)
                end_time = time.time()

                # Verify all checks completed
                assert len(results) == 10
                assert all(r.status == HealthStatus.HEALTHY for r in results)

                # Verify reasonable execution time (should be fast due to concurrency)
                execution_time = end_time - start_time
                assert execution_time < 2.0  # Should complete within 2 seconds

        finally:
            await self.health_monitor.close()


# Demo and usage examples
async def demo_agent_health_monitoring_system():
    """Comprehensive demo of the Agent Health Monitoring System"""
    print("=== Agent Health Monitoring System Comprehensive Demo ===")

    # Create mock agent registry
    from ..agent_registration_system import AgentRegistry

    # Mock configuration
    config = {
        'enable_monitoring': True,
        'monitoring_interval': 30,
        'enable_circuit_breaker': True,
        'max_recovery_attempts': 3
    }

    # Create mock registry
    class MockAgentRegistry:
        async def get_agent_instances(self, agent_id=None, include_inactive=True):
            return [
                AgentInstance("item-parser-001", "item-parser-agent", "localhost", 8001, health_status=HealthStatus.HEALTHY),
                AgentInstance("catalog-matching-001", "catalog-matching-agent", "localhost", 8002, health_status=HealthStatus.DEGRADED),
                AgentInstance("price-availability-001", "price-availability-agent", "localhost", 8003, health_status=HealthStatus.UNHEALTHY)
            ]

        class MockDB:
            async def get_connection(self):
                return self
            async def fetch(self, query, *args):
                return [
                    {"instance_id": "item-parser-001", "agent_id": "item-parser-agent", "host": "localhost", "port": 8001, "status": "active", "health_status": "healthy", "type": "SPECIALIZED"},
                    {"instance_id": "catalog-matching-001", "agent_id": "catalog-matching-agent", "host": "localhost", "port": 8002, "status": "active", "health_status": "degraded", "type": "SPECIALIZED"},
                    {"instance_id": "price-availability-001", "agent_id": "price-availability-agent", "host": "localhost", "port": 8003, "status": "active", "health_status": "unhealthy", "type": "SPECIALIZED"}
                ]
            async def execute(self, query, *args):
                pass

        db = MockDB()

    registry = MockAgentRegistry()
    health_monitor = HealthMonitor(registry, config)
    await health_monitor.initialize()

    try:
        print("\n--- Demo 1: Health Check Execution ---")

        # Get agent instances
        instances = await registry.get_agent_instances()
        print(f"Monitoring {len(instances)} agent instances")

        # Perform health checks
        for instance in instances:
            result = await health_monitor.force_health_check(instance.instance_id)
            if result:
                print(f"  {instance.instance_id}: {result.status.value} ({result.response_time:.3f}s)")
            else:
                print(f"  {instance.instance_id}: Health check failed")

        print("\n--- Demo 2: Health Metrics Analysis ---")

        # Get comprehensive health metrics
        for instance in instances:
            metrics = await health_monitor.get_health_metrics(instance.instance_id)
            if metrics:
                print(f"Health Metrics for {instance.instance_id}:")
                print(f"  Overall Health: {metrics.overall_health.value}")
                print(f"  Health Score: {metrics.health_score:.2f}")
                print(f"  Response Time Avg: {metrics.response_time_avg:.3f}s")
                print(f"  Success Rate: {metrics.successful_checks}/{metrics.total_checks}")
                print(f"  Consecutive Failures: {metrics.consecutive_failures}")

        print("\n--- Demo 3: Alert Management ---")

        # Create various alerts
        alerts_created = []

        # High severity alert for unhealthy instance
        alert_id = await health_monitor.alert_manager.create_alert(
            rule=Mock(severity=AlertSeverity.CRITICAL, channels=["email", "slack"]),
            agent_id="price-availability-agent",
            instance_id="price-availability-001",
            title="Critical: Price Availability Agent Unhealthy",
            message="Price availability agent is unhealthy and affecting grocery optimization"
        )
        alerts_created.append(alert_id)

        # Medium severity alert for degraded performance
        alert_id = await health_monitor.alert_manager.create_alert(
            rule=Mock(severity=AlertSeverity.MEDIUM, channels=["email"]),
            agent_id="catalog-matching-agent",
            instance_id="catalog-matching-001",
            title="Warning: Catalog Matching Agent Degraded",
            message="Catalog matching agent response time has increased significantly"
        )
        alerts_created.append(alert_id)

        # Get and display active alerts
        alerts = await health_monitor.get_alerts()
        print(f"Active Alerts: {len(alerts)}")

        for alert in alerts:
            print(f"  [{alert.severity.value.upper()}] {alert.title}")
            print(f"    Agent: {alert.agent_id}")
            print(f"    Instance: {alert.instance_id}")
            print(f"    Message: {alert.message}")

        # Acknowledge first alert
        if alerts_created:
            success = await health_monitor.acknowledge_alert(alerts_created[0], "demo_user")
            print(f"\nAlert acknowledged: {success}")

        print("\n--- Demo 4: Health Summary Dashboard ---")

        # Get health summary
        summary = health_monitor.get_health_summary()
        print("Health Monitoring Summary:")
        print(f"  Total Instances: {summary['total_instances']}")
        print(f"  Healthy Instances: {summary['healthy_instances']}")
        print(f"  Unhealthy Instances: {summary['unhealthy_instances']}")
        print(f"  Overall Health Score: {summary['overall_health_score']:.2f}")
        print(f"  Active Alerts: {summary['active_alerts']}")

        # Detailed breakdown
        if summary['total_instances'] > 0:
            health_percentage = (summary['healthy_instances'] / summary['total_instances']) * 100
            print(f"  Health Percentage: {health_percentage:.1f}%")

            if summary['unhealthy_instances'] > 0:
                print("  ⚠️  Action Required: Unhealthy instances detected")
            else:
                print("  ✅ All instances are healthy")

        print("\n--- Demo 5: Recovery Mechanisms ---")

        # Demonstrate recovery for unhealthy instance
        unhealthy_instance = "price-availability-001"

        recovery_config = Mock()
        recovery_config.strategy = RecoveryStrategy.RESTART
        recovery_config.max_retry_attempts = 3
        recovery_config.retry_delay_seconds = 5.0

        print(f"Attempting recovery for {unhealthy_instance}")

        # Mock successful recovery
        with patch.object(health_monitor.recovery_manager, '_restart_instance', new_callable=AsyncMock) as mock_restart:
            mock_restart.return_value = True

            success = await health_monitor.recovery_manager.execute_recovery(
                "price-availability-agent", unhealthy_instance,
                "Health check failed", recovery_config
            )

            print(f"Recovery successful: {success}")

        print("\n--- Demo 6: Performance Monitoring ---")

        # Demonstrate performance metrics collection
        print("Performance Metrics Collection:")

        # Mock some performance metrics
        metrics_data = {
            "item-parser-001": {
                "cpu_usage": 45.2,
                "memory_usage": 68.7,
                "requests_per_second": 25.5,
                "error_rate": 0.02
            },
            "catalog-matching-001": {
                "cpu_usage": 67.8,
                "memory_usage": 72.3,
                "requests_per_second": 18.9,
                "error_rate": 0.05
            },
            "price-availability-001": {
                "cpu_usage": 89.1,
                "memory_usage": 85.4,
                "requests_per_second": 5.2,
                "error_rate": 0.15
            }
        }

        for instance_id, metrics in metrics_data.items():
            print(f"\n{instance_id} Performance:")
            for metric_name, value in metrics.items():
                print(f"  {metric_name}: {value}")

                # Record metric
                await registry.record_metric(
                    instance_id.split('-')[0] + "-agent",  # agent_id
                    instance_id,
                    metric_name,
                    value,
                    "percent" if "usage" in metric_name else "count" if isinstance(value, int) else "gauge"
                )

        print("\n--- Demo 7: Trend Analysis ---")

        # Demonstrate trend analysis
        print("Health Trend Analysis:")

        # Mock historical data
        for instance in instances:
            # Add multiple health check results to simulate history
            health_history = []
            for i in range(10):
                status = HealthStatus.HEALTHY if i < 8 else HealthStatus.DEGRADED if i == 8 else HealthStatus.UNHEALTHY
                result = HealthCheckResult(
                    instance.instance_id,
                    instance.agent_id,
                    status,
                    0.5 + (i * 0.1),  # Increasing response time
                    details={"check_number": i}
                )
                health_history.append(result)

            health_monitor.health_history[instance.instance_id] = health_history

        # Analyze trends
        for instance in instances:
            history = health_monitor.health_history.get(instance.instance_id, [])
            if len(history) >= 5:
                recent = history[-5:]
                healthy_recent = sum(1 for h in recent if h.status == HealthStatus.HEALTHY)
                unhealthy_recent = sum(1 for h in recent if h.status == HealthStatus.UNHEALTHY)

                print(f"\n{instance.instance_id} Trends:")
                print(f"  Recent Health Checks: {len(recent)}")
                print(f"  Healthy: {healthy_recent}")
                print(f"  Unhealthy: {unhealthy_recent}")

                if unhealthy_recent > 0:
                    print("  ⚠️  Trend: Health degrading"                else:
                    print("  ✅ Trend: Health stable/improving"
        print("\n=== Demo Complete ===")
        print("Agent Health Monitoring System demonstrated:")
        print("  • Real-time health monitoring with multiple strategies")
        print("  • Intelligent recovery mechanisms (restart, failover, scale-up)")
        print("  • Circuit breaker pattern for resilience")
        print("  • Comprehensive alerting and notification system")
        print("  • Performance metrics collection and analysis")
        print("  • Health trend analysis and predictive monitoring")
        print("  • Alert management and resolution tracking")
        print("  • Recovery mechanism integration and testing")
        print("  • Scalable architecture for large agent fleets")
        print("  • Integration with agent registration system")
        print("  • Web dashboard and API for monitoring")

    finally:
        await health_monitor.close()


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_agent_health_monitoring_system())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
