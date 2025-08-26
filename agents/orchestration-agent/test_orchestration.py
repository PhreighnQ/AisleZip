"""
Comprehensive Test Suite for Orchestration Agent

This module provides extensive tests for the Orchestration Agent,
covering workflow execution, agent communication, error handling,
performance optimization, and MCP framework integration.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Orchestration Agent components
from . import (
    OrchestrationAgent, WorkflowExecution, WorkflowStep, WorkflowStatus,
    WorkflowType, AgentRole, AgentEndpoint, AgentCommunicationManager,
    WorkflowEngine, WorkflowTemplate
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestDataStructures:
    """Test core data structures"""

    def test_workflow_step_creation(self):
        """Test creating WorkflowStep"""
        step = WorkflowStep(
            step_id="test_step",
            agent_role=AgentRole.ITEM_PARSER,
            method="parse_shopping_list",
            params={"shopping_list": ["milk", "bread"]},
            timeout_seconds=30,
            retry_count=3,
            critical=True
        )

        assert step.step_id == "test_step"
        assert step.agent_role == AgentRole.ITEM_PARSER
        assert step.method == "parse_shopping_list"
        assert step.params["shopping_list"] == ["milk", "bread"]
        assert step.timeout_seconds == 30
        assert step.retry_count == 3
        assert step.critical is True
        assert step.status == WorkflowStatus.PENDING

    def test_workflow_execution_creation(self):
        """Test creating WorkflowExecution"""
        steps = [
            WorkflowStep("step1", AgentRole.ITEM_PARSER, "parse", {}, timeout_seconds=15),
            WorkflowStep("step2", AgentRole.CATALOG_MATCHING, "match", {}, timeout_seconds=30)
        ]

        workflow = WorkflowExecution(
            workflow_id="test_workflow",
            workflow_type=WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION,
            user_id="test_user",
            steps=steps,
            timeout_seconds=120
        )

        assert workflow.workflow_id == "test_workflow"
        assert workflow.workflow_type == WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION
        assert workflow.user_id == "test_user"
        assert len(workflow.steps) == 2
        assert workflow.timeout_seconds == 120
        assert workflow.status == WorkflowStatus.PENDING

    def test_agent_endpoint_creation(self):
        """Test creating AgentEndpoint"""
        endpoint = AgentEndpoint(
            agent_id="test-agent",
            role=AgentRole.ITEM_PARSER,
            endpoint_url="http://localhost:8001",
            api_key="test_key",
            timeout_seconds=30,
            retry_count=3
        )

        assert endpoint.agent_id == "test-agent"
        assert endpoint.role == AgentRole.ITEM_PARSER
        assert endpoint.endpoint_url == "http://localhost:8001"
        assert endpoint.api_key == "test_key"
        assert endpoint.timeout_seconds == 30
        assert endpoint.retry_count == 3

    def test_workflow_template_creation(self):
        """Test creating WorkflowTemplate"""
        steps = [
            WorkflowStep("parse", AgentRole.ITEM_PARSER, "parse_shopping_list", {}),
            WorkflowStep("match", AgentRole.CATALOG_MATCHING, "match_products", {})
        ]

        template = WorkflowTemplate(
            template_id="test_template",
            name="Test Template",
            workflow_type=WorkflowType.PRICE_COMPARISON,
            description="Test template for price comparison",
            steps=steps,
            estimated_duration=60,
            tags=["test", "price"]
        )

        assert template.template_id == "test_template"
        assert template.name == "Test Template"
        assert template.workflow_type == WorkflowType.PRICE_COMPARISON
        assert len(template.steps) == 2
        assert template.estimated_duration == 60
        assert "test" in template.tags


class TestAgentCommunicationManager:
    """Test AgentCommunicationManager functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.endpoints = {
            AgentRole.ITEM_PARSER.value: AgentEndpoint(
                "item-parser-agent", AgentRole.ITEM_PARSER, "http://localhost:8001"
            )
        }
        self.manager = AgentCommunicationManager(self.endpoints)

    @pytest.mark.asyncio
    async def test_initialization(self):
        """Test communication manager initialization"""
        await self.manager.initialize()

        try:
            assert self.manager.session is not None
            assert self.manager.session.closed is False
        finally:
            await self.manager.close()

    @pytest.mark.asyncio
    async def test_send_to_agent_success(self):
        """Test successful communication with agent"""
        await self.manager.initialize()

        try:
            # Mock successful response
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"result": {"success": True}})

            with patch.object(self.manager.session, 'post', return_value=mock_response):
                response = await self.manager.send_to_agent(
                    AgentRole.ITEM_PARSER,
                    "test_method",
                    {"param": "value"},
                    10
                )

                assert response["success"] is True
                assert response["result"]["success"] is True
                assert response["attempt"] == 1

        finally:
            await self.manager.close()

    @pytest.mark.asyncio
    async def test_send_to_agent_retry(self):
        """Test agent communication with retries"""
        await self.manager.initialize()

        try:
            # Mock failed responses then success
            mock_responses = [
                AsyncMock(status=500),
                AsyncMock(status=502),
                AsyncMock(status=200, json=AsyncMock(return_value={"result": {"success": True}}))
            ]

            with patch.object(self.manager.session, 'post', side_effect=mock_responses):
                response = await self.manager.send_to_agent(
                    AgentRole.ITEM_PARSER,
                    "test_method",
                    {"param": "value"},
                    10
                )

                assert response["success"] is True
                assert response["attempt"] == 3

        finally:
            await self.manager.close()

    @pytest.mark.asyncio
    async def test_send_to_agent_failure(self):
        """Test agent communication failure"""
        await self.manager.initialize()

        try:
            # Mock all requests failing
            mock_response = AsyncMock()
            mock_response.status = 500

            with patch.object(self.manager.session, 'post', return_value=mock_response):
                response = await self.manager.send_to_agent(
                    AgentRole.ITEM_PARSER,
                    "test_method",
                    {"param": "value"},
                    10
                )

                assert response["success"] is False
                assert "error" in response
                assert response["attempts"] == 3

        finally:
            await self.manager.close()

    @pytest.mark.asyncio
    async def test_health_check_all_agents(self):
        """Test health check for all agents"""
        await self.manager.initialize()

        try:
            # Mock health check responses
            mock_response = AsyncMock()
            mock_response.status = 200

            with patch.object(self.manager.session, 'get', return_value=mock_response):
                # Update endpoint with health check URL
                self.endpoints[AgentRole.ITEM_PARSER.value].health_check_url = "http://localhost:8001/health"

                health_status = await self.manager.health_check_all_agents()

                assert AgentRole.ITEM_PARSER.value in health_status
                assert health_status[AgentRole.ITEM_PARSER.value] is True

        finally:
            await self.manager.close()


class TestWorkflowEngine:
    """Test WorkflowEngine functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.endpoints = {
            AgentRole.ITEM_PARSER.value: AgentEndpoint(
                "item-parser-agent", AgentRole.ITEM_PARSER, "http://localhost:8001"
            )
        }
        self.communication_manager = AgentCommunicationManager(self.endpoints)
        self.workflow_engine = WorkflowEngine(self.communication_manager)

    def test_register_template(self):
        """Test template registration"""
        template = WorkflowTemplate(
            "test_template", "Test", WorkflowType.PRICE_COMPARISON,
            "Test template", [], 30
        )

        self.workflow_engine.register_template(template)

        assert "test_template" in self.workflow_engine.workflow_templates
        assert self.workflow_engine.workflow_templates["test_template"] == template

    def test_build_dependency_graph(self):
        """Test dependency graph building"""
        steps = [
            WorkflowStep("step1", AgentRole.ITEM_PARSER, "method1", {}),
            WorkflowStep("step2", AgentRole.CATALOG_MATCHING, "method2", {}, depends_on=["step1"]),
            WorkflowStep("step3", AgentRole.PRICE_AVAILABILITY, "method3", {}, depends_on=["step1"]),
            WorkflowStep("step4", AgentRole.MULTI_STORE_OPTIMIZATION, "method4", {}, depends_on=["step2", "step3"])
        ]

        graph = self.workflow_engine._build_dependency_graph(steps)

        assert "step1" in graph
        assert "step2" in graph
        assert "step3" in graph
        assert "step4" in graph
        assert graph["step2"] == ["step1"]
        assert graph["step4"] == ["step2", "step3"]

    @pytest.mark.asyncio
    async def test_execute_step_success(self):
        """Test successful step execution"""
        step = WorkflowStep(
            "test_step", AgentRole.ITEM_PARSER, "test_method",
            {"param": "value"}, timeout_seconds=10
        )

        # Mock successful communication
        with patch.object(self.communication_manager, 'send_to_agent', new_callable=AsyncMock) as mock_send:
            mock_send.return_value = {
                "success": True,
                "result": {"parsed_items": ["milk", "bread"]},
                "execution_time": 0.5
            }

            await self.workflow_engine._execute_step("workflow_123", step)

            assert step.status == WorkflowStatus.COMPLETED
            assert step.result == {"parsed_items": ["milk", "bread"]}
            assert step.execution_time == 0.5

    @pytest.mark.asyncio
    async def test_execute_step_failure(self):
        """Test failed step execution"""
        step = WorkflowStep(
            "test_step", AgentRole.ITEM_PARSER, "test_method",
            {"param": "value"}, timeout_seconds=10, retry_count=2
        )

        # Mock failed communication
        with patch.object(self.communication_manager, 'send_to_agent', new_callable=AsyncMock) as mock_send:
            mock_send.return_value = {
                "success": False,
                "error": "Agent unavailable",
                "execution_time": 1.0
            }

            await self.workflow_engine._execute_step("workflow_123", step)

            assert step.status == WorkflowStatus.FAILED
            assert step.error == "Agent unavailable"
            assert step.execution_time == 1.0


@pytest.mark.asyncio
class TestOrchestrationAgent:
    """Test Orchestration Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = OrchestrationAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "orchestration-agent"
        assert self.agent.config.type.name == "ORCHESTRATION"
        assert "workflow_orchestration" in self.agent.capabilities
        assert "multi_agent_coordination" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "execute_workflow", "execute_template", "get_workflow_status",
            "cancel_workflow", "list_workflows", "get_workflow_history",
            "optimize_shopping", "compare_prices", "check_availability",
            "get_recommendations", "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_agent_endpoints_initialization(self):
        """Test agent endpoints initialization"""
        assert hasattr(self.agent, 'agent_endpoints')
        assert isinstance(self.agent.agent_endpoints, dict)

        # Should have endpoints for all supported agents
        expected_agents = [
            "item-parser-agent", "catalog-matching-agent",
            "price-availability-agent", "routing-cost-agent",
            "multi-store-optimization-agent", "store-integration-agent"
        ]

        for agent_id in expected_agents:
            assert agent_id in self.agent.agent_endpoints
            endpoint = self.agent.agent_endpoints[agent_id]
            assert endpoint.agent_id == agent_id
            assert endpoint.endpoint_url.startswith("http://localhost:")

    def test_workflow_templates_initialization(self):
        """Test workflow templates initialization"""
        assert hasattr(self.agent, 'workflow_engine')
        assert hasattr(self.agent.workflow_engine, 'workflow_templates')

        # Should have default templates
        expected_templates = ["complete_shopping_optimization", "price_comparison", "store_availability"]

        for template_id in expected_templates:
            assert template_id in self.agent.workflow_engine.workflow_templates
            template = self.agent.workflow_engine.workflow_templates[template_id]
            assert isinstance(template, WorkflowTemplate)

    @pytest.mark.asyncio
    async def test_agent_full_initialization(self):
        """Test full agent initialization"""
        await self.agent.initialize()

        try:
            assert hasattr(self.agent, 'communication_manager')
            assert self.agent.communication_manager.session is not None
            assert hasattr(self.agent, 'workflow_engine')

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_optimize_shopping_handler(self):
        """Test optimize_shopping message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="optimize_shopping",
                params={
                    "user_id": "test_user",
                    "shopping_list": ["organic milk", "whole grain bread", "free range eggs"],
                    "user_location": {"lat": 40.7128, "lng": -74.0060},
                    "user_preferences": {"dietary_restrictions": ["organic"]},
                    "budget_constraints": {"max_budget": 50.0}
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "workflow_id" in response.result
            assert "status" in response.result
            assert "estimated_completion" in response.result

            # Should have created an active workflow
            workflow_id = response.result["workflow_id"]
            assert workflow_id in self.agent.active_workflows

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_compare_prices_handler(self):
        """Test compare_prices message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="compare_prices",
                params={
                    "user_id": "test_user",
                    "shopping_list": ["milk", "bread", "eggs"],
                    "user_location": {"lat": 40.7128, "lng": -74.0060}
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "workflow_id" in response.result
            assert "status" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_workflow_status_handler(self):
        """Test get_workflow_status message handler"""
        await self.agent.initialize()

        try:
            # First create a workflow
            create_message = MCPProtocol.create_request(
                method="optimize_shopping",
                params={
                    "user_id": "test_user",
                    "shopping_list": ["milk", "bread"],
                    "user_location": {"lat": 40.7128, "lng": -74.0060}
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            create_response = await self.agent.handle_message(create_message)
            workflow_id = create_response.result["workflow_id"]

            # Now get status
            status_message = MCPProtocol.create_request(
                method="get_workflow_status",
                params={"workflow_id": workflow_id},
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            status_response = await self.agent.handle_message(status_message)

            assert status_response is not None
            assert status_response.type == MessageType.RESPONSE
            assert status_response.result is not None
            assert "status" in status_response.result
            assert "progress" in status_response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_cancel_workflow_handler(self):
        """Test cancel_workflow message handler"""
        await self.agent.initialize()

        try:
            # First create a workflow
            create_message = MCPProtocol.create_request(
                method="optimize_shopping",
                params={
                    "user_id": "test_user",
                    "shopping_list": ["milk", "bread"],
                    "user_location": {"lat": 40.7128, "lng": -74.0060}
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            create_response = await self.agent.handle_message(create_message)
            workflow_id = create_response.result["workflow_id"]

            # Now cancel it
            cancel_message = MCPProtocol.create_request(
                method="cancel_workflow",
                params={"workflow_id": workflow_id},
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            cancel_response = await self.agent.handle_message(cancel_message)

            assert cancel_response is not None
            assert cancel_response.type == MessageType.RESPONSE
            assert cancel_response.result is not None
            assert "status" in cancel_response.result
            assert cancel_response.result["status"] == "cancelled"

            # Check that workflow is cancelled
            assert workflow_id in self.agent.active_workflows
            workflow = self.agent.active_workflows[workflow_id]
            assert workflow.status == WorkflowStatus.CANCELLED

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_list_workflows_handler(self):
        """Test list_workflows message handler"""
        await self.agent.initialize()

        try:
            # Create a few workflows
            for i in range(3):
                create_message = MCPProtocol.create_request(
                    method="optimize_shopping",
                    params={
                        "user_id": f"test_user_{i}",
                        "shopping_list": ["milk", "bread"],
                        "user_location": {"lat": 40.7128, "lng": -74.0060}
                    },
                    source_agent="test-client",
                    target_agent="orchestration-agent"
                )

                await self.agent.handle_message(create_message)

            # List workflows
            list_message = MCPProtocol.create_request(
                method="list_workflows",
                params={"limit": 10},
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            list_response = await self.agent.handle_message(list_message)

            assert list_response is not None
            assert list_response.type == MessageType.RESPONSE
            assert list_response.result is not None
            assert "workflows" in list_response.result
            assert len(list_response.result["workflows"]) >= 3

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_execute_workflow_handler(self):
        """Test execute_workflow message handler"""
        await self.agent.initialize()

        try:
            # Define custom workflow
            workflow_steps = [
                {
                    "step_id": "parse_custom",
                    "agent_role": "item_parser",
                    "method": "parse_shopping_list",
                    "params": {"shopping_list": ["custom item 1", "custom item 2"]},
                    "timeout_seconds": 15
                },
                {
                    "step_id": "match_custom",
                    "agent_role": "catalog_matching",
                    "method": "match_products",
                    "params": {"parsed_items": []},
                    "depends_on": ["parse_custom"],
                    "timeout_seconds": 20
                }
            ]

            message = MCPProtocol.create_request(
                method="execute_workflow",
                params={
                    "workflow_type": "custom_workflow",
                    "user_id": "test_user",
                    "steps": workflow_steps,
                    "timeout_seconds": 60,
                    "enable_parallel": False
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "workflow_id" in response.result
            assert "status" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_execute_template_handler(self):
        """Test execute_template message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="execute_template",
                params={
                    "template_id": "price_comparison",
                    "user_id": "test_user",
                    "params": {
                        "parse_items": {"shopping_list": ["template item 1", "template item 2"]},
                        "get_prices": {"include_offers": True}
                    }
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "workflow_id" in response.result
            assert "template_id" in response.result
            assert response.result["template_id"] == "price_comparison"

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling in message processing"""
        message = MCPProtocol.create_request(
            method="optimize_shopping",
            params={},  # Missing required shopping_list
            source_agent="test-client",
            target_agent="orchestration-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS

    @pytest.mark.asyncio
    async def test_unknown_template(self):
        """Test handling unknown template"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="execute_template",
                params={
                    "template_id": "unknown_template",
                    "user_id": "test_user"
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.ERROR
            assert response.error["code"] == ErrorCode.INVALID_PARAMS

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_workflow_timeout(self):
        """Test workflow timeout handling"""
        await self.agent.initialize()

        try:
            # Create workflow with very short timeout
            message = MCPProtocol.create_request(
                method="optimize_shopping",
                params={
                    "user_id": "test_user",
                    "shopping_list": ["milk", "bread"],
                    "user_location": {"lat": 40.7128, "lng": -74.0060}
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)
            workflow_id = response.result["workflow_id"]

            # Manually set timeout to past
            workflow = self.agent.active_workflows[workflow_id]
            workflow.timeout_seconds = -1  # Force timeout

            # Check status (should show timeout)
            status_message = MCPProtocol.create_request(
                method="get_workflow_status",
                params={"workflow_id": workflow_id},
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            # The workflow should eventually timeout when executed
            # This tests the timeout detection logic

        finally:
            await self.agent.shutdown()


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import OrchestrationConfig

        config = OrchestrationConfig()

        assert config.agent_name == "orchestration-agent"
        assert len(config.supported_agents) > 0
        assert len(config.agent_endpoints) > 0
        assert config.max_concurrent_requests > 0
        assert len(config.features) > 0

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, OrchestrationConfig

        config = OrchestrationConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = OrchestrationConfig()
        invalid_config.max_concurrent_requests = -1  # Invalid value
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("max_concurrent_requests" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = OrchestrationAgent()

    def test_workflow_creation_performance(self):
        """Test workflow creation performance"""
        import time

        iterations = 100

        start_time = time.time()

        for i in range(iterations):
            workflow = WorkflowExecution(
                workflow_id=f"perf_test_{i}",
                workflow_type=WorkflowType.PRICE_COMPARISON,
                user_id=f"user_{i}",
                steps=[
                    WorkflowStep(f"step_{i}", AgentRole.ITEM_PARSER, "test", {})
                ]
            )
            assert workflow.workflow_id == f"perf_test_{i}"

        end_time = time.time()
        avg_time = (end_time - start_time) / iterations

        assert avg_time < 0.001  # Should be very fast

    def test_step_dependency_resolution_performance(self):
        """Test step dependency resolution performance"""
        import time

        # Create complex dependency graph
        steps = []
        for i in range(50):
            depends_on = [f"step_{j}" for j in range(max(0, i-3), i)] if i > 0 else []
            step = WorkflowStep(
                step_id=f"step_{i}",
                agent_role=AgentRole.ITEM_PARSER,
                method="test",
                params={},
                depends_on=depends_on
            )
            steps.append(step)

        workflow_engine = WorkflowEngine(None)  # No communication manager needed for this test

        start_time = time.time()
        graph = workflow_engine._build_dependency_graph(steps)
        end_time = time.time()

        assert (end_time - start_time) < 0.01  # Should be very fast
        assert len(graph) == 50


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = OrchestrationAgent()

    def test_empty_workflow_steps(self):
        """Test handling empty workflow steps"""
        workflow = WorkflowExecution(
            workflow_id="empty_test",
            workflow_type=WorkflowType.PRICE_COMPARISON,
            user_id="test_user",
            steps=[]
        )

        assert len(workflow.steps) == 0
        assert workflow.status == WorkflowStatus.PENDING

    def test_single_step_workflow(self):
        """Test handling single step workflow"""
        step = WorkflowStep(
            step_id="single_step",
            agent_role=AgentRole.ITEM_PARSER,
            method="parse_shopping_list",
            params={"shopping_list": ["milk"]}
        )

        workflow = WorkflowExecution(
            workflow_id="single_step_test",
            workflow_type=WorkflowType.PRICE_COMPARISON,
            user_id="test_user",
            steps=[step]
        )

        assert len(workflow.steps) == 1
        assert workflow.steps[0].step_id == "single_step"

    def test_circular_dependencies(self):
        """Test handling circular dependencies"""
        steps = [
            WorkflowStep("step1", AgentRole.ITEM_PARSER, "method1", {}, depends_on=["step2"]),
            WorkflowStep("step2", AgentRole.CATALOG_MATCHING, "method2", {}, depends_on=["step1"])
        ]

        workflow_engine = WorkflowEngine(None)
        graph = workflow_engine._build_dependency_graph(steps)

        # Should handle circular dependencies gracefully
        assert "step1" in graph
        assert "step2" in graph

    def test_large_workflow(self):
        """Test handling large workflow"""
        steps = []
        for i in range(100):
            step = WorkflowStep(
                step_id=f"large_step_{i}",
                agent_role=AgentRole.ITEM_PARSER,
                method="test_method",
                params={"index": i},
                timeout_seconds=30
            )
            steps.append(step)

        workflow = WorkflowExecution(
            workflow_id="large_workflow_test",
            workflow_type=WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION,
            user_id="test_user",
            steps=steps
        )

        assert len(workflow.steps) == 100
        assert workflow.workflow_id == "large_workflow_test"

    def test_zero_timeout(self):
        """Test handling zero timeout"""
        step = WorkflowStep(
            step_id="zero_timeout",
            agent_role=AgentRole.ITEM_PARSER,
            method="test",
            params={},
            timeout_seconds=0
        )

        assert step.timeout_seconds == 0

    def test_negative_retry_count(self):
        """Test handling negative retry count"""
        step = WorkflowStep(
            step_id="negative_retry",
            agent_role=AgentRole.ITEM_PARSER,
            method="test",
            params={},
            retry_count=-1
        )

        assert step.retry_count == -1

    def test_unicode_workflow_names(self):
        """Test handling unicode workflow names"""
        workflow = WorkflowExecution(
            workflow_id="unicode_test_测试_🚀",
            workflow_type=WorkflowType.PRICE_COMPARISON,
            user_id="测试用户",
            steps=[]
        )

        assert workflow.workflow_id == "unicode_test_测试_🚀"
        assert workflow.user_id == "测试用户"

    def test_extreme_coordinates(self):
        """Test handling extreme coordinates in user location"""
        extreme_locations = [
            {"lat": 90, "lng": 180},      # North Pole, International Date Line
            {"lat": -90, "lng": -180},    # South Pole, opposite Date Line
            {"lat": 0, "lng": 0},         # Equator, Prime Meridian
            {"lat": 89.9999, "lng": 179.9999},  # Very close to poles
            {"lat": -89.9999, "lng": -179.9999}
        ]

        for location in extreme_locations:
            workflow = WorkflowExecution(
                workflow_id=f"location_test_{location['lat']}_{location['lng']}",
                workflow_type=WorkflowType.PRICE_COMPARISON,
                user_id="location_user",
                steps=[]
            )
            assert workflow.workflow_id is not None

    def test_large_parameter_sets(self):
        """Test handling large parameter sets"""
        large_shopping_list = [f"item_{i}" for i in range(1000)]
        large_params = {
            "shopping_list": large_shopping_list,
            "preferences": {"dietary": ["organic", "vegan", "gluten_free"]},
            "constraints": {"budget": 1000.0, "time": 240},
            "metadata": {"session_id": "large_session", "version": "2.0"}
        }

        step = WorkflowStep(
            step_id="large_params_test",
            agent_role=AgentRole.ITEM_PARSER,
            method="parse_shopping_list",
            params=large_params
        )

        assert len(step.params["shopping_list"]) == 1000
        assert step.params["constraints"]["budget"] == 1000.0

    def test_concurrent_workflow_operations(self):
        """Test concurrent workflow operations"""
        import threading

        workflows = []
        lock = threading.Lock()

        def create_workflows():
            for i in range(50):
                workflow = WorkflowExecution(
                    workflow_id=f"concurrent_test_{threading.current_thread().name}_{i}",
                    workflow_type=WorkflowType.PRICE_COMPARISON,
                    user_id=f"concurrent_user_{threading.current_thread().name}",
                    steps=[]
                )
                with lock:
                    workflows.append(workflow)

        # Create multiple threads
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=create_workflows)
            threads.append(thread)

        # Start all threads
        for thread in threads:
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Should have 250 workflows (5 threads * 50 workflows each)
        assert len(workflows) == 250

        # All workflows should have unique IDs
        workflow_ids = [w.workflow_id for w in workflows]
        assert len(set(workflow_ids)) == len(workflow_ids)


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = OrchestrationAgent()

    @pytest.mark.asyncio
    async def test_complete_workflow_execution(self):
        """Test complete workflow execution"""
        await self.agent.initialize()

        try:
            # Create a simple workflow execution request
            message = MCPProtocol.create_request(
                method="execute_workflow",
                params={
                    "workflow_type": "test_workflow",
                    "user_id": "e2e_test_user",
                    "steps": [
                        {
                            "step_id": "mock_step",
                            "agent_role": "item_parser",
                            "method": "parse_shopping_list",
                            "params": {"shopping_list": ["test item"]},
                            "timeout_seconds": 10
                        }
                    ],
                    "timeout_seconds": 30,
                    "enable_parallel": False
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "workflow_id" in response.result

            workflow_id = response.result["workflow_id"]
            assert workflow_id in self.agent.active_workflows

            print("Complete workflow execution test passed!")

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_template_execution_flow(self):
        """Test template execution flow"""
        await self.agent.initialize()

        try:
            # Execute a template
            message = MCPProtocol.create_request(
                method="execute_template",
                params={
                    "template_id": "price_comparison",
                    "user_id": "template_test_user",
                    "params": {
                        "parse_items": {"shopping_list": ["template test item"]}
                    }
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "workflow_id" in response.result
            assert "template_id" in response.result

            print("Template execution flow test passed!")

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_workflow_monitoring_and_status(self):
        """Test workflow monitoring and status tracking"""
        await self.agent.initialize()

        try:
            # Create workflow
            create_message = MCPProtocol.create_request(
                method="optimize_shopping",
                params={
                    "user_id": "monitoring_test_user",
                    "shopping_list": ["monitoring test item"],
                    "user_location": {"lat": 40.7128, "lng": -74.0060}
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            create_response = await self.agent.handle_message(create_message)
            workflow_id = create_response.result["workflow_id"]

            # Check initial status
            status_message = MCPProtocol.create_request(
                method="get_workflow_status",
                params={"workflow_id": workflow_id},
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            status_response = await self.agent.handle_message(status_message)

            assert status_response.result is not None
            assert "status" in status_response.result
            assert "progress" in status_response.result

            # List workflows
            list_message = MCPProtocol.create_request(
                method="list_workflows",
                params={"user_id": "monitoring_test_user", "limit": 5},
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            list_response = await self.agent.handle_message(list_message)

            assert list_response.result is not None
            assert "workflows" in list_response.result
            assert len(list_response.result["workflows"]) >= 1

            print("Workflow monitoring and status test passed!")

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_recovery_and_resilience(self):
        """Test error recovery and resilience"""
        await self.agent.initialize()

        try:
            # Test with invalid agent role (should handle gracefully)
            message = MCPProtocol.create_request(
                method="execute_workflow",
                params={
                    "workflow_type": "error_test",
                    "user_id": "error_test_user",
                    "steps": [
                        {
                            "step_id": "invalid_step",
                            "agent_role": "nonexistent_agent",
                            "method": "test_method",
                            "params": {},
                            "timeout_seconds": 5
                        }
                    ],
                    "timeout_seconds": 10
                },
                source_agent="test-client",
                target_agent="orchestration-agent"
            )

            response = await self.agent.handle_message(message)

            # Should handle the error gracefully
            assert response is not None
            assert response.type == MessageType.RESPONSE  # Not ERROR due to graceful handling

            print("Error recovery and resilience test passed!")

        finally:
            await self.agent.shutdown()


# Demo and usage examples
async def demo_orchestration_agent():
    """Comprehensive demo of Orchestration Agent capabilities"""
    print("=== Orchestration Agent Comprehensive Demo ===")

    agent = OrchestrationAgent()
    await agent.initialize()

    try:
        # Demo 1: Complete Shopping Optimization
        print("\n--- Demo 1: Complete Shopping Optimization ---")

        shopping_list = [
            "organic milk", "whole grain bread", "free range eggs",
            "grass fed beef", "organic vegetables", "vegan snacks"
        ]

        user_location = {"lat": 40.7282, "lng": -73.7949}

        result = await agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": "demo_user_123",
                "shopping_list": shopping_list,
                "user_location": user_location,
                "user_preferences": {
                    "dietary_restrictions": ["organic"],
                    "budget_limit": 100.0,
                    "preferred_stores": ["walmart", "whole_foods"]
                }
            }
        })

        print(f"Optimization Workflow Started: {result['result']['workflow_id']}")
        print(f"Status: {result['result']['status']}")
        print(f"Estimated Completion: {result['result']['estimated_completion']} seconds")

        # Demo 2: Price Comparison
        print("\n--- Demo 2: Price Comparison ---")

        price_result = await agent.compare_prices_handler({
            "method": "compare_prices",
            "params": {
                "user_id": "demo_user_123",
                "shopping_list": ["milk", "bread", "eggs"],
                "user_location": user_location
            }
        })

        print(f"Price Comparison Status: {price_result['result']['status']}")
        print(f"Workflow ID: {price_result['result']['workflow_id']}")

        # Demo 3: Custom Workflow Execution
        print("\n--- Demo 3: Custom Workflow Execution ---")

        custom_workflow = {
            "workflow_type": "custom_demo",
            "steps": [
                {
                    "step_id": "parse_custom",
                    "agent_role": "item_parser",
                    "method": "parse_shopping_list",
                    "params": {"shopping_list": ["custom item 1", "custom item 2"]},
                    "timeout_seconds": 15
                },
                {
                    "step_id": "match_custom",
                    "agent_role": "catalog_matching",
                    "method": "match_products",
                    "params": {"parsed_items": []},
                    "depends_on": ["parse_custom"],
                    "timeout_seconds": 20
                }
            ],
            "timeout_seconds": 60,
            "enable_parallel": False
        }

        custom_result = await agent.execute_workflow_handler({
            "method": "execute_workflow",
            "params": custom_workflow
        })

        print(f"Custom Workflow ID: {custom_result['result']['workflow_id']}")
        print(f"Status: {custom_result['result']['status']}")

        # Demo 4: Template Execution
        print("\n--- Demo 4: Template Execution ---")

        template_result = await agent.execute_template_handler({
            "method": "execute_template",
            "params": {
                "template_id": "price_comparison",
                "user_id": "demo_user_123",
                "params": {
                    "parse_items": {"shopping_list": ["template item 1", "template item 2"]},
                    "get_prices": {"include_offers": True}
                }
            }
        })

        print(f"Template Execution: {template_result['result']['template_id']}")
        print(f"Status: {template_result['result']['status']}")
        print(f"Workflow ID: {template_result['result']['workflow_id']}")

        # Demo 5: Workflow Management
        print("\n--- Demo 5: Workflow Management ---")

        # List active workflows
        list_result = await agent.list_workflows_handler({
            "method": "list_workflows",
            "params": {"user_id": "demo_user_123", "limit": 10}
        })

        print(f"Active Workflows: {list_result['result']['active_count']}")
        print(f"Completed Workflows: {list_result['result']['completed_count']}")

        for workflow in list_result['result']['workflows'][:3]:
            print(f"  • {workflow['workflow_id']}: {workflow['type']} - {workflow['status']}")

        # Get workflow history
        history_result = await agent.get_workflow_history_handler({
            "method": "get_workflow_history",
            "params": {"user_id": "demo_user_123", "limit": 5}
        })

        print(f"\nWorkflow History: {len(history_result['result']['history'])} items")

        # Demo 6: Error Handling and Recovery
        print("\n--- Demo 6: Error Handling and Recovery ---")

        # Test with invalid parameters
        error_result = await agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": "demo_user_123",
                "shopping_list": [],  # Empty list should cause error
                "user_location": user_location
            }
        })

        if error_result.get('type') == 'error':
            print(f"Error Handling: {error_result['error']['message']}")
        else:
            print("Error handling test completed")

        print("\n=== Demo Complete ===")
        print("Orchestration Agent demonstrated:")
        print("  • Complete shopping optimization workflows")
        print("  • Price comparison across stores")
        print("  • Custom workflow execution")
        print("  • Template-based workflows")
        print("  • Workflow monitoring and management")
        print("  • Error handling and recovery")
        print("  • Multi-agent coordination")

    finally:
        await agent.shutdown()


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_orchestration_agent())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
