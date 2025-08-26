"""
Orchestration Agent for GroceryOptima

This module provides the Orchestration Agent that coordinates all sub-agents
to provide a unified, end-to-end grocery shopping optimization experience.
It manages complex workflows, handles inter-agent communication, and provides
comprehensive error handling and recovery mechanisms.
"""

import asyncio
import logging
import json
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from collections import defaultdict
import aiohttp
from functools import wraps
from concurrent.futures import ThreadPoolExecutor

# Import MCP Framework
from ..mcp-framework import (
    BaseAgent, AgentConfig, AgentType,
    MCPProtocol, MessageType, ErrorCode, MCPMessage
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

__version__ = "1.0.0"
__author__ = "GroceryOptima Team"
__description__ = "Master orchestration agent for grocery shopping optimization"


class WorkflowStatus(Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class WorkflowType(Enum):
    """Types of workflows the orchestration agent can handle"""
    COMPLETE_SHOPPING_OPTIMIZATION = "complete_shopping_optimization"
    PRICE_COMPARISON = "price_comparison"
    STORE_AVAILABILITY_CHECK = "store_availability_check"
    ROUTE_OPTIMIZATION = "route_optimization"
    CART_MANAGEMENT = "cart_management"
    ORDER_PLACEMENT = "order_placement"
    ORDER_TRACKING = "order_tracking"
    LOYALTY_OPTIMIZATION = "loyalty_optimization"
    BUDGET_ANALYSIS = "budget_analysis"
    DIETARY_COMPLIANCE_CHECK = "dietary_compliance_check"


class AgentRole(Enum):
    """Roles that agents can play in workflows"""
    ITEM_PARSER = "item_parser"
    CATALOG_MATCHING = "catalog_matching"
    PRICE_AVAILABILITY = "price_availability"
    ROUTING_COST = "routing_cost"
    MULTI_STORE_OPTIMIZATION = "multi_store_optimization"
    STORE_INTEGRATION = "store_integration"


@dataclass
class WorkflowStep:
    """A step in a workflow execution"""
    step_id: str
    agent_role: AgentRole
    method: str
    params: Dict[str, Any]
    depends_on: List[str] = field(default_factory=list)  # Step IDs this depends on
    timeout_seconds: int = 30
    retry_count: int = 3
    retry_delay: float = 1.0
    critical: bool = False  # If True, failure stops entire workflow

    # Runtime state
    status: WorkflowStatus = WorkflowStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time: Optional[float] = None


@dataclass
class WorkflowExecution:
    """A complete workflow execution"""
    workflow_id: str
    workflow_type: WorkflowType
    user_id: str
    steps: List[WorkflowStep]
    status: WorkflowStatus = WorkflowStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_execution_time: Optional[float] = None

    # Results and metadata
    final_result: Optional[Any] = None
    intermediate_results: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    # Configuration
    timeout_seconds: int = 300  # 5 minutes default
    max_concurrent_steps: int = 3
    enable_parallel_execution: bool = True


@dataclass
class AgentEndpoint:
    """Configuration for connecting to other agents"""
    agent_id: str
    role: AgentRole
    endpoint_url: str
    api_key: Optional[str] = None
    timeout_seconds: int = 30
    retry_count: int = 3
    health_check_url: Optional[str] = None

    # Connection state
    last_health_check: Optional[datetime] = None
    health_status: str = "unknown"
    consecutive_failures: int = 0


@dataclass
class WorkflowTemplate:
    """Template for common workflows"""
    template_id: str
    name: str
    workflow_type: WorkflowType
    description: str
    steps: List[WorkflowStep]
    estimated_duration: int = 60  # seconds
    success_rate: float = 0.95
    tags: List[str] = field(default_factory=list)


class AgentCommunicationManager:
    """Manages communication with all sub-agents"""

    def __init__(self, agent_endpoints: Dict[str, AgentEndpoint]):
        self.agent_endpoints = agent_endpoints
        self.session: Optional[aiohttp.ClientSession] = None
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.logger = logging.getLogger("AgentCommunicationManager")

    async def initialize(self):
        """Initialize the communication manager"""
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=60),
                connector=aiohttp.TCPConnector(limit=100, ttl_dns_cache=300)
            )

    async def close(self):
        """Close the communication manager"""
        if self.session:
            await self.session.close()
            self.session = None

        self.executor.shutdown(wait=True)

    async def send_to_agent(self, agent_role: AgentRole, method: str,
                           params: Dict[str, Any], timeout_seconds: int = 30) -> Dict[str, Any]:
        """Send a message to a specific agent"""

        if agent_role.value not in self.agent_endpoints:
            raise ValueError(f"No endpoint configured for agent role: {agent_role}")

        endpoint = self.agent_endpoints[agent_role.value]

        # Create MCP message
        message = MCPProtocol.create_request(
            method=method,
            params=params,
            source_agent="orchestration-agent",
            target_agent=endpoint.agent_id
        )

        # Send HTTP request
        return await self._send_http_request(endpoint, message, timeout_seconds)

    async def _send_http_request(self, endpoint: AgentEndpoint,
                               message: MCPMessage, timeout_seconds: int) -> Dict[str, Any]:
        """Send HTTP request to agent endpoint"""

        if not self.session:
            await self.initialize()

        url = f"{endpoint.endpoint_url}/api/v1/mcp"
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': f'GroceryOptima-Orchestration/1.0',
            'X-API-Key': endpoint.api_key or ''
        }

        request_data = {
            'message_id': message.id,
            'source_agent': message.source_agent,
            'target_agent': message.target_agent,
            'method': message.method,
            'params': message.params,
            'timestamp': datetime.utcnow().isoformat()
        }

        start_time = time.time()
        last_exception = None

        for attempt in range(endpoint.retry_count):
            try:
                async with self.session.post(
                    url,
                    json=request_data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=timeout_seconds)
                ) as response:

                    if response.status == 200:
                        response_data = await response.json()
                        execution_time = time.time() - start_time

                        # Reset consecutive failures on success
                        endpoint.consecutive_failures = 0

                        return {
                            'success': True,
                            'result': response_data.get('result'),
                            'execution_time': execution_time,
                            'attempt': attempt + 1
                        }
                    else:
                        error_text = await response.text()
                        raise Exception(f"HTTP {response.status}: {error_text}")

            except asyncio.TimeoutError:
                last_exception = Exception(f"Request timeout after {timeout_seconds}s")
            except aiohttp.ClientError as e:
                last_exception = Exception(f"HTTP client error: {e}")
            except Exception as e:
                last_exception = e

            # Increment failure count
            endpoint.consecutive_failures += 1

            if attempt < endpoint.retry_count - 1:
                delay = (2 ** attempt) * 0.1  # Exponential backoff
                await asyncio.sleep(delay)

        # All retries failed
        execution_time = time.time() - start_time

        return {
            'success': False,
            'error': str(last_exception),
            'execution_time': execution_time,
            'attempts': endpoint.retry_count
        }

    async def health_check_all_agents(self) -> Dict[str, bool]:
        """Check health of all agents"""
        health_status = {}

        for agent_role, endpoint in self.agent_endpoints.items():
            if endpoint.health_check_url:
                try:
                    async with self.session.get(
                        endpoint.health_check_url,
                        timeout=aiohttp.ClientTimeout(total=5)
                    ) as response:
                        health_status[agent_role] = response.status == 200
                except Exception:
                    health_status[agent_role] = False
            else:
                # If no health check URL, assume healthy
                health_status[agent_role] = True

        return health_status

    async def get_agent_metrics(self) -> Dict[str, Any]:
        """Get metrics from all agents"""
        metrics = {}

        for agent_role, endpoint in self.agent_endpoints.items():
            try:
                async with self.session.get(
                    f"{endpoint.endpoint_url}/metrics",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        agent_metrics = await response.json()
                        metrics[agent_role] = agent_metrics
                    else:
                        metrics[agent_role] = {"error": f"HTTP {response.status}"}
            except Exception as e:
                metrics[agent_role] = {"error": str(e)}

        return metrics


class WorkflowEngine:
    """Executes complex workflows with dependency management"""

    def __init__(self, communication_manager: AgentCommunicationManager):
        self.communication_manager = communication_manager
        self.active_workflows: Dict[str, WorkflowExecution] = {}
        self.workflow_templates: Dict[str, WorkflowTemplate] = {}
        self.logger = logging.getLogger("WorkflowEngine")

    def register_template(self, template: WorkflowTemplate):
        """Register a workflow template"""
        self.workflow_templates[template.template_id] = template

    async def execute_workflow(self, workflow: WorkflowExecution) -> WorkflowExecution:
        """Execute a workflow with proper dependency handling"""

        workflow.status = WorkflowStatus.RUNNING
        workflow.started_at = datetime.utcnow()
        self.active_workflows[workflow.workflow_id] = workflow

        try:
            # Build dependency graph
            dependency_graph = self._build_dependency_graph(workflow.steps)

            # Execute steps in dependency order
            if workflow.enable_parallel_execution:
                await self._execute_parallel(workflow, dependency_graph)
            else:
                await self._execute_sequential(workflow, dependency_graph)

            # Check if all critical steps succeeded
            failed_critical_steps = [
                step for step in workflow.steps
                if step.critical and step.status == WorkflowStatus.FAILED
            ]

            if failed_critical_steps:
                workflow.status = WorkflowStatus.FAILED
                workflow.errors.append(f"Critical steps failed: {[s.step_id for s in failed_critical_steps]}")
            else:
                workflow.status = WorkflowStatus.COMPLETED
                workflow.final_result = self._aggregate_results(workflow)

        except asyncio.TimeoutError:
            workflow.status = WorkflowStatus.TIMEOUT
            workflow.errors.append("Workflow execution timed out")
        except Exception as e:
            workflow.status = WorkflowStatus.FAILED
            workflow.errors.append(f"Workflow execution failed: {e}")
        finally:
            workflow.completed_at = datetime.utcnow()
            if workflow.started_at:
                workflow.total_execution_time = (
                    workflow.completed_at - workflow.started_at
                ).total_seconds()

            # Clean up from active workflows
            if workflow.workflow_id in self.active_workflows:
                del self.active_workflows[workflow.workflow_id]

        return workflow

    def _build_dependency_graph(self, steps: List[WorkflowStep]) -> Dict[str, List[str]]:
        """Build dependency graph for steps"""
        graph = defaultdict(list)

        for step in steps:
            if step.depends_on:
                for dependency in step.depends_on:
                    graph[step.step_id].append(dependency)
            else:
                graph[step.step_id] = []

        return dict(graph)

    async def _execute_parallel(self, workflow: WorkflowExecution,
                              dependency_graph: Dict[str, List[str]]):
        """Execute workflow steps in parallel respecting dependencies"""

        pending_steps = {step.step_id: step for step in workflow.steps}
        running_tasks = {}
        completed_steps = set()

        while pending_steps or running_tasks:
            # Find steps that can be started (all dependencies satisfied)
            ready_steps = []
            for step_id, step in pending_steps.items():
                dependencies_satisfied = all(
                    dep_id in completed_steps
                    for dep_id in dependency_graph.get(step_id, [])
                )

                if dependencies_satisfied:
                    ready_steps.append(step)

            # Start ready steps (up to concurrency limit)
            for step in ready_steps[:workflow.max_concurrent_steps]:
                if step.step_id not in running_tasks:
                    task = asyncio.create_task(
                        self._execute_step(workflow.workflow_id, step)
                    )
                    running_tasks[step.step_id] = task
                    del pending_steps[step.step_id]

            # Wait for any task to complete
            if running_tasks:
                done, _ = await asyncio.wait(
                    running_tasks.values(),
                    return_when=asyncio.FIRST_COMPLETED
                )

                # Process completed tasks
                for task in done:
                    for step_id, task_obj in running_tasks.items():
                        if task_obj == task:
                            completed_steps.add(step_id)
                            del running_tasks[step_id]
                            break

            # Small delay to prevent busy waiting
            await asyncio.sleep(0.1)

            # Check for timeout
            if workflow.started_at and (
                datetime.utcnow() - workflow.started_at
            ).total_seconds() > workflow.timeout_seconds:
                raise asyncio.TimeoutError("Workflow execution timed out")

    async def _execute_sequential(self, workflow: WorkflowExecution,
                                dependency_graph: Dict[str, List[str]]):
        """Execute workflow steps sequentially"""

        for step in workflow.steps:
            # Check if dependencies are satisfied
            dependencies_satisfied = all(
                workflow.intermediate_results.get(dep_id) is not None
                for dep_id in dependency_graph.get(step.step_id, [])
            )

            if not dependencies_satisfied:
                workflow.errors.append(f"Dependencies not satisfied for step {step.step_id}")
                continue

            await self._execute_step(workflow.workflow_id, step)

    async def _execute_step(self, workflow_id: str, step: WorkflowStep):
        """Execute a single workflow step"""

        step.status = WorkflowStatus.RUNNING
        step.started_at = datetime.utcnow()

        try:
            # Send request to agent
            response = await self.communication_manager.send_to_agent(
                step.agent_role,
                step.method,
                step.params,
                step.timeout_seconds
            )

            if response['success']:
                step.status = WorkflowStatus.COMPLETED
                step.result = response['result']
                step.execution_time = response['execution_time']
            else:
                step.status = WorkflowStatus.FAILED
                step.error = response.get('error', 'Unknown error')
                step.execution_time = response['execution_time']

        except Exception as e:
            step.status = WorkflowStatus.FAILED
            step.error = str(e)
        finally:
            step.completed_at = datetime.utcnow()
            if step.started_at:
                step.execution_time = (
                    step.completed_at - step.started_at
                ).total_seconds()

    def _aggregate_results(self, workflow: WorkflowExecution) -> Dict[str, Any]:
        """Aggregate results from all workflow steps"""

        aggregated_result = {
            "workflow_id": workflow.workflow_id,
            "workflow_type": workflow.workflow_type.value,
            "status": workflow.status.value,
            "execution_time": workflow.total_execution_time,
            "step_results": {}
        }

        # Collect results from all steps
        for step in workflow.steps:
            aggregated_result["step_results"][step.step_id] = {
                "status": step.status.value,
                "result": step.result,
                "error": step.error,
                "execution_time": step.execution_time
            }

        return aggregated_result


class OrchestrationAgent(BaseAgent):
    """
    Orchestration Agent for GroceryOptima

    Features:
    - Unified API for complete grocery shopping workflows
    - Coordination of all sub-agents (Item Parser, Catalog Matching, Price & Availability, etc.)
    - Complex workflow management with dependency handling
    - Parallel and sequential execution modes
    - Comprehensive error handling and recovery
    - Real-time workflow monitoring and status tracking
    - Template-based workflow definitions
    - Performance optimization and load balancing
    """

    def __init__(self):
        config = AgentConfig(
            name="orchestration-agent",
            type=AgentType.ORCHESTRATION,
            capabilities=[
                "workflow_orchestration", "multi_agent_coordination",
                "complex_workflow_management", "error_recovery",
                "performance_optimization", "real_time_monitoring",
                "template_based_workflows", "load_balancing"
            ],
            version="1.0.0",
            description="Master orchestration agent for grocery shopping optimization"
        )

        super().__init__(config)

        # Core components
        self.agent_endpoints = self._initialize_agent_endpoints()
        self.communication_manager = AgentCommunicationManager(self.agent_endpoints)
        self.workflow_engine = WorkflowEngine(self.communication_manager)

        # State management
        self.active_workflows: Dict[str, WorkflowExecution] = {}
        self.workflow_history: List[WorkflowExecution] = []

        # Templates
        self._initialize_workflow_templates()

        # Register message handlers
        self._register_orchestration_handlers()

        logger.info(f"Orchestration Agent {self.config.name} initialized")

    def _initialize_agent_endpoints(self) -> Dict[str, AgentEndpoint]:
        """Initialize endpoints for all sub-agents"""

        return {
            AgentRole.ITEM_PARSER.value: AgentEndpoint(
                agent_id="item-parser-agent",
                role=AgentRole.ITEM_PARSER,
                endpoint_url="http://localhost:8001",  # Item Parser Agent
                health_check_url="http://localhost:8001/health"
            ),
            AgentRole.CATALOG_MATCHING.value: AgentEndpoint(
                agent_id="catalog-matching-agent",
                role=AgentRole.CATALOG_MATCHING,
                endpoint_url="http://localhost:8002",  # Catalog Matching Agent
                health_check_url="http://localhost:8002/health"
            ),
            AgentRole.PRICE_AVAILABILITY.value: AgentEndpoint(
                agent_id="price-availability-agent",
                role=AgentRole.PRICE_AVAILABILITY,
                endpoint_url="http://localhost:8003",  # Price & Availability Agent
                health_check_url="http://localhost:8003/health"
            ),
            AgentRole.ROUTING_COST.value: AgentEndpoint(
                agent_id="routing-cost-agent",
                role=AgentRole.ROUTING_COST,
                endpoint_url="http://localhost:8004",  # Routing & Cost Agent
                health_check_url="http://localhost:8004/health"
            ),
            AgentRole.MULTI_STORE_OPTIMIZATION.value: AgentEndpoint(
                agent_id="multi-store-optimization-agent",
                role=AgentRole.MULTI_STORE_OPTIMIZATION,
                endpoint_url="http://localhost:8005",  # Multi-Store Optimization Agent
                health_check_url="http://localhost:8005/health"
            ),
            AgentRole.STORE_INTEGRATION.value: AgentEndpoint(
                agent_id="store-integration-agent",
                role=AgentRole.STORE_INTEGRATION,
                endpoint_url="http://localhost:8006",  # Store Integration Agent
                health_check_url="http://localhost:8006/health"
            )
        }

    def _initialize_workflow_templates(self):
        """Initialize common workflow templates"""

        # Complete shopping optimization template
        complete_shopping_template = WorkflowTemplate(
            template_id="complete_shopping_optimization",
            name="Complete Shopping Optimization",
            workflow_type=WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION,
            description="End-to-end grocery shopping optimization workflow",
            steps=[
                WorkflowStep(
                    step_id="parse_items",
                    agent_role=AgentRole.ITEM_PARSER,
                    method="parse_shopping_list",
                    params={"shopping_list": []},  # Will be filled at runtime
                    timeout_seconds=15
                ),
                WorkflowStep(
                    step_id="match_products",
                    agent_role=AgentRole.CATALOG_MATCHING,
                    method="match_products",
                    params={"parsed_items": []},  # Will be filled from previous step
                    depends_on=["parse_items"],
                    timeout_seconds=30
                ),
                WorkflowStep(
                    step_id="get_prices",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="get_prices",
                    params={"products": []},  # Will be filled from previous step
                    depends_on=["match_products"],
                    timeout_seconds=45
                ),
                WorkflowStep(
                    step_id="optimize_shopping",
                    agent_role=AgentRole.MULTI_STORE_OPTIMIZATION,
                    method="optimize_shopping",
                    params={
                        "products": [],
                        "available_stores": [],
                        "user_location": {},
                        "optimization_objective": "best_value"
                    },
                    depends_on=["get_prices"],
                    timeout_seconds=60,
                    critical=True
                )
            ],
            estimated_duration=150,
            tags=["shopping", "optimization", "multi-store"]
        )

        # Price comparison template
        price_comparison_template = WorkflowTemplate(
            template_id="price_comparison",
            name="Price Comparison",
            workflow_type=WorkflowType.PRICE_COMPARISON,
            description="Compare prices across multiple stores",
            steps=[
                WorkflowStep(
                    step_id="parse_items",
                    agent_role=AgentRole.ITEM_PARSER,
                    method="parse_shopping_list",
                    params={"shopping_list": []},
                    timeout_seconds=15
                ),
                WorkflowStep(
                    step_id="get_prices",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="get_prices",
                    params={"products": []},
                    depends_on=["parse_items"],
                    timeout_seconds=30
                )
            ],
            estimated_duration=45,
            tags=["price_comparison", "research"]
        )

        # Store availability check template
        availability_template = WorkflowTemplate(
            template_id="store_availability",
            name="Store Availability Check",
            workflow_type=WorkflowType.STORE_AVAILABILITY_CHECK,
            description="Check product availability across stores",
            steps=[
                WorkflowStep(
                    step_id="check_availability",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="check_availability",
                    params={"products": [], "stores": []},
                    timeout_seconds=30
                )
            ],
            estimated_duration=30,
            tags=["availability", "research"]
        )

        # Register templates
        self.workflow_engine.register_template(complete_shopping_template)
        self.workflow_engine.register_template(price_comparison_template)
        self.workflow_engine.register_template(availability_template)

    def _register_orchestration_handlers(self):
        """Register message handlers for orchestration operations"""
        self.register_handler("execute_workflow", self.execute_workflow_handler)
        self.register_handler("execute_template", self.execute_template_handler)
        self.register_handler("get_workflow_status", self.get_workflow_status_handler)
        self.register_handler("cancel_workflow", self.cancel_workflow_handler)
        self.register_handler("list_workflows", self.list_workflows_handler)
        self.register_handler("get_workflow_history", self.get_workflow_history_handler)
        self.register_handler("optimize_shopping", self.optimize_shopping_handler)
        self.register_handler("compare_prices", self.compare_prices_handler)
        self.register_handler("check_availability", self.check_availability_handler)
        self.register_handler("get_recommendations", self.get_recommendations_handler)

    async def initialize(self):
        """Initialize the orchestration agent"""
        await super().initialize()
        await self.communication_manager.initialize()

        logger.info("Orchestration Agent fully initialized")

    async def shutdown(self):
        """Shutdown the orchestration agent"""
        logger.info(f"Shutting down Orchestration Agent {self.config.name}")

        # Cancel all active workflows
        for workflow_id, workflow in self.active_workflows.items():
            if workflow.status == WorkflowStatus.RUNNING:
                workflow.status = WorkflowStatus.CANCELLED
                workflow.errors.append("Agent shutdown")

        # Close communication manager
        await self.communication_manager.close()

        await super().shutdown()

    # Unified API handlers

    async def optimize_shopping_handler(self, message) -> Dict[str, Any]:
        """Handle complete shopping optimization requests"""
        try:
            # Extract parameters
            shopping_list = message.params.get("shopping_list", [])
            user_location = message.params.get("user_location", {})
            user_preferences = message.params.get("user_preferences", {})
            budget_constraints = message.params.get("budget_constraints", {})
            time_constraints = message.params.get("time_constraints", {})

            if not shopping_list:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Shopping list is required",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Create workflow execution
            workflow_id = str(uuid.uuid4())
            user_id = message.params.get("user_id", "anonymous")

            # Build workflow steps
            steps = [
                WorkflowStep(
                    step_id="parse_items",
                    agent_role=AgentRole.ITEM_PARSER,
                    method="parse_shopping_list",
                    params={"shopping_list": shopping_list},
                    timeout_seconds=15
                ),
                WorkflowStep(
                    step_id="match_products",
                    agent_role=AgentRole.CATALOG_MATCHING,
                    method="match_products",
                    params={"parsed_items": []},  # Will be filled from parse_items result
                    depends_on=["parse_items"],
                    timeout_seconds=30
                ),
                WorkflowStep(
                    step_id="get_prices",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="get_prices",
                    params={"products": []},  # Will be filled from match_products result
                    depends_on=["match_products"],
                    timeout_seconds=45
                ),
                WorkflowStep(
                    step_id="optimize_shopping",
                    agent_role=AgentRole.MULTI_STORE_OPTIMIZATION,
                    method="optimize_shopping",
                    params={
                        "products": [],  # Will be filled from get_prices result
                        "available_stores": [],  # Will be filled from get_prices result
                        "user_location": user_location,
                        "user_preferences": user_preferences,
                        "constraints": budget_constraints,
                        "optimization_objective": "best_value"
                    },
                    depends_on=["get_prices"],
                    timeout_seconds=60,
                    critical=True
                )
            ]

            # Create workflow execution
            workflow = WorkflowExecution(
                workflow_id=workflow_id,
                workflow_type=WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION,
                user_id=user_id,
                steps=steps,
                timeout_seconds=300,
                enable_parallel_execution=True
            )

            # Store workflow
            self.active_workflows[workflow_id] = workflow

            # Execute workflow asynchronously
            asyncio.create_task(self._execute_and_store_workflow(workflow))

            return {
                "workflow_id": workflow_id,
                "status": "started",
                "message": "Shopping optimization workflow started",
                "estimated_completion": 150  # seconds
            }

        except Exception as e:
            logger.error(f"Error in optimize_shopping_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def compare_prices_handler(self, message) -> Dict[str, Any]:
        """Handle price comparison requests"""
        try:
            shopping_list = message.params.get("shopping_list", [])
            user_location = message.params.get("user_location", {})

            if not shopping_list:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Shopping list is required",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Create price comparison workflow
            workflow_id = str(uuid.uuid4())
            user_id = message.params.get("user_id", "anonymous")

            steps = [
                WorkflowStep(
                    step_id="parse_items",
                    agent_role=AgentRole.ITEM_PARSER,
                    method="parse_shopping_list",
                    params={"shopping_list": shopping_list},
                    timeout_seconds=15
                ),
                WorkflowStep(
                    step_id="get_prices",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="get_prices",
                    params={"products": []},  # Will be filled from parse_items result
                    depends_on=["parse_items"],
                    timeout_seconds=30
                )
            ]

            workflow = WorkflowExecution(
                workflow_id=workflow_id,
                workflow_type=WorkflowType.PRICE_COMPARISON,
                user_id=user_id,
                steps=steps,
                timeout_seconds=60
            )

            # Execute workflow
            result = await self.workflow_engine.execute_workflow(workflow)

            return {
                "workflow_id": workflow_id,
                "status": result.status.value,
                "price_comparison": result.final_result,
                "execution_time": result.total_execution_time
            }

        except Exception as e:
            logger.error(f"Error in compare_prices_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def check_availability_handler(self, message) -> Dict[str, Any]:
        """Handle availability check requests"""
        try:
            products = message.params.get("products", [])
            stores = message.params.get("stores", [])

            if not products or not stores:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Products and stores are required",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Create availability check workflow
            workflow_id = str(uuid.uuid4())
            user_id = message.params.get("user_id", "anonymous")

            steps = [
                WorkflowStep(
                    step_id="check_availability",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="check_availability",
                    params={"products": products, "stores": stores},
                    timeout_seconds=30
                )
            ]

            workflow = WorkflowExecution(
                workflow_id=workflow_id,
                workflow_type=WorkflowType.STORE_AVAILABILITY_CHECK,
                user_id=user_id,
                steps=steps,
                timeout_seconds=45
            )

            # Execute workflow
            result = await self.workflow_engine.execute_workflow(workflow)

            return {
                "workflow_id": workflow_id,
                "status": result.status.value,
                "availability": result.final_result,
                "execution_time": result.total_execution_time
            }

        except Exception as e:
            logger.error(f"Error in check_availability_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_recommendations_handler(self, message) -> Dict[str, Any]:
        """Handle recommendation requests"""
        try:
            user_id = message.params.get("user_id", "anonymous")
            shopping_history = message.params.get("shopping_history", [])
            preferences = message.params.get("preferences", {})

            # Create recommendation workflow
            workflow_id = str(uuid.uuid4())

            steps = [
                WorkflowStep(
                    step_id="analyze_history",
                    agent_role=AgentRole.CATALOG_MATCHING,
                    method="analyze_shopping_patterns",
                    params={"shopping_history": shopping_history, "preferences": preferences},
                    timeout_seconds=20
                ),
                WorkflowStep(
                    step_id="get_current_prices",
                    agent_role=AgentRole.PRICE_AVAILABILITY,
                    method="get_current_offers",
                    params={"user_preferences": preferences},
                    timeout_seconds=15
                ),
                WorkflowStep(
                    step_id="generate_recommendations",
                    agent_role=AgentRole.MULTI_STORE_OPTIMIZATION,
                    method="generate_recommendations",
                    params={
                        "shopping_patterns": {},  # Will be filled from analyze_history
                        "current_offers": {},     # Will be filled from get_current_prices
                        "user_preferences": preferences
                    },
                    depends_on=["analyze_history", "get_current_prices"],
                    timeout_seconds=25
                )
            ]

            workflow = WorkflowExecution(
                workflow_id=workflow_id,
                workflow_type=WorkflowType.LOYALTY_OPTIMIZATION,
                user_id=user_id,
                steps=steps,
                timeout_seconds=90
            )

            # Execute workflow
            result = await self.workflow_engine.execute_workflow(workflow)

            return {
                "workflow_id": workflow_id,
                "status": result.status.value,
                "recommendations": result.final_result,
                "execution_time": result.total_execution_time
            }

        except Exception as e:
            logger.error(f"Error in get_recommendations_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    # Workflow management handlers

    async def execute_workflow_handler(self, message) -> Dict[str, Any]:
        """Handle custom workflow execution requests"""
        try:
            workflow_type = message.params.get("workflow_type", "")
            steps_data = message.params.get("steps", [])
            user_id = message.params.get("user_id", "anonymous")

            if not steps_data:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Workflow steps are required",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Convert steps data to WorkflowStep objects
            steps = []
            for step_data in steps_data:
                step = WorkflowStep(
                    step_id=step_data["step_id"],
                    agent_role=AgentRole(step_data["agent_role"]),
                    method=step_data["method"],
                    params=step_data.get("params", {}),
                    depends_on=step_data.get("depends_on", []),
                    timeout_seconds=step_data.get("timeout_seconds", 30),
                    retry_count=step_data.get("retry_count", 3),
                    critical=step_data.get("critical", False)
                )
                steps.append(step)

            # Create workflow execution
            workflow_id = str(uuid.uuid4())
            workflow = WorkflowExecution(
                workflow_id=workflow_id,
                workflow_type=WorkflowType(workflow_type) if workflow_type else WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION,
                user_id=user_id,
                steps=steps,
                timeout_seconds=message.params.get("timeout_seconds", 300),
                enable_parallel_execution=message.params.get("enable_parallel", True)
            )

            # Execute workflow
            result = await self.workflow_engine.execute_workflow(workflow)

            return {
                "workflow_id": workflow_id,
                "status": result.status.value,
                "result": result.final_result,
                "execution_time": result.total_execution_time,
                "errors": result.errors if result.errors else None
            }

        except Exception as e:
            logger.error(f"Error in execute_workflow_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def execute_template_handler(self, message) -> Dict[str, Any]:
        """Handle template-based workflow execution"""
        try:
            template_id = message.params.get("template_id", "")
            user_id = message.params.get("user_id", "anonymous")
            template_params = message.params.get("params", {})

            if not template_id or template_id not in self.workflow_engine.workflow_templates:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message=f"Template '{template_id}' not found",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Get template and customize parameters
            template = self.workflow_engine.workflow_templates[template_id]
            customized_steps = []

            for step in template.steps:
                # Deep copy step and customize parameters
                step_params = step.params.copy()
                step_params.update(template_params.get(step.step_id, {}))

                customized_step = WorkflowStep(
                    step_id=step.step_id,
                    agent_role=step.agent_role,
                    method=step.method,
                    params=step_params,
                    depends_on=step.depends_on,
                    timeout_seconds=step.timeout_seconds,
                    retry_count=step.retry_count,
                    critical=step.critical
                )
                customized_steps.append(customized_step)

            # Create workflow execution
            workflow_id = str(uuid.uuid4())
            workflow = WorkflowExecution(
                workflow_id=workflow_id,
                workflow_type=template.workflow_type,
                user_id=user_id,
                steps=customized_steps,
                timeout_seconds=template.estimated_duration + 30,  # Add buffer
                enable_parallel_execution=True
            )

            # Execute workflow
            result = await self.workflow_engine.execute_workflow(workflow)

            return {
                "workflow_id": workflow_id,
                "template_id": template_id,
                "status": result.status.value,
                "result": result.final_result,
                "execution_time": result.total_execution_time,
                "errors": result.errors if result.errors else None
            }

        except Exception as e:
            logger.error(f"Error in execute_template_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_workflow_status_handler(self, message) -> Dict[str, Any]:
        """Handle workflow status requests"""
        try:
            workflow_id = message.params.get("workflow_id", "")

            if not workflow_id:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Workflow ID is required",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Check active workflows
            if workflow_id in self.active_workflows:
                workflow = self.active_workflows[workflow_id]
            else:
                # Check completed workflows
                workflow = next(
                    (w for w in self.workflow_history if w.workflow_id == workflow_id),
                    None
                )

            if not workflow:
                return {
                    "workflow_id": workflow_id,
                    "status": "not_found",
                    "message": "Workflow not found"
                }

            # Calculate progress
            total_steps = len(workflow.steps)
            completed_steps = len([s for s in workflow.steps if s.status == WorkflowStatus.COMPLETED])
            progress = (completed_steps / total_steps) * 100 if total_steps > 0 else 0

            return {
                "workflow_id": workflow_id,
                "status": workflow.status.value,
                "progress": progress,
                "step_details": [
                    {
                        "step_id": step.step_id,
                        "status": step.status.value,
                        "execution_time": step.execution_time
                    }
                    for step in workflow.steps
                ],
                "created_at": workflow.created_at.isoformat(),
                "started_at": workflow.started_at.isoformat() if workflow.started_at else None,
                "estimated_completion": workflow.total_execution_time if workflow.total_execution_time else None
            }

        except Exception as e:
            logger.error(f"Error in get_workflow_status_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def cancel_workflow_handler(self, message) -> Dict[str, Any]:
        """Handle workflow cancellation requests"""
        try:
            workflow_id = message.params.get("workflow_id", "")

            if not workflow_id:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Workflow ID is required",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            if workflow_id not in self.active_workflows:
                return {
                    "workflow_id": workflow_id,
                    "status": "not_found",
                    "message": "Active workflow not found"
                }

            workflow = self.active_workflows[workflow_id]
            workflow.status = WorkflowStatus.CANCELLED
            workflow.errors.append("Cancelled by user request")
            workflow.completed_at = datetime.utcnow()

            return {
                "workflow_id": workflow_id,
                "status": "cancelled",
                "message": "Workflow cancelled successfully"
            }

        except Exception as e:
            logger.error(f"Error in cancel_workflow_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def list_workflows_handler(self, message) -> Dict[str, Any]:
        """Handle workflow listing requests"""
        try:
            user_id = message.params.get("user_id")
            status_filter = message.params.get("status")
            limit = message.params.get("limit", 50)

            workflows = []

            # Check active workflows
            for workflow_id, workflow in self.active_workflows.items():
                if user_id and workflow.user_id != user_id:
                    continue
                if status_filter and workflow.status.value != status_filter:
                    continue

                workflows.append({
                    "workflow_id": workflow_id,
                    "status": workflow.status.value,
                    "type": workflow.workflow_type.value,
                    "created_at": workflow.created_at.isoformat(),
                    "progress": len([s for s in workflow.steps if s.status == WorkflowStatus.COMPLETED]) / len(workflow.steps) * 100 if workflow.steps else 0
                })

            # Check completed workflows
            for workflow in reversed(self.workflow_history[-limit:]):
                if user_id and workflow.user_id != user_id:
                    continue
                if status_filter and workflow.status.value != status_filter:
                    continue

                workflows.append({
                    "workflow_id": workflow.workflow_id,
                    "status": workflow.status.value,
                    "type": workflow.workflow_type.value,
                    "created_at": workflow.created_at.isoformat(),
                    "completed_at": workflow.completed_at.isoformat() if workflow.completed_at else None,
                    "execution_time": workflow.total_execution_time
                })

                if len(workflows) >= limit:
                    break

            return {
                "workflows": workflows[:limit],
                "total_count": len(workflows),
                "active_count": len([w for w in workflows if w["status"] == "running"]),
                "completed_count": len([w for w in workflows if w["status"] == "completed"])
            }

        except Exception as e:
            logger.error(f"Error in list_workflows_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_workflow_history_handler(self, message) -> Dict[str, Any]:
        """Handle workflow history requests"""
        try:
            user_id = message.params.get("user_id")
            limit = message.params.get("limit", 100)

            history = []

            for workflow in reversed(self.workflow_history[-limit:]):
                if user_id and workflow.user_id != user_id:
                    continue

                history.append({
                    "workflow_id": workflow.workflow_id,
                    "type": workflow.workflow_type.value,
                    "status": workflow.status.value,
                    "created_at": workflow.created_at.isoformat(),
                    "started_at": workflow.started_at.isoformat() if workflow.started_at else None,
                    "completed_at": workflow.completed_at.isoformat() if workflow.completed_at else None,
                    "execution_time": workflow.total_execution_time,
                    "errors": workflow.errors if workflow.errors else None,
                    "warnings": workflow.warnings if workflow.warnings else None
                })

            return {
                "history": history,
                "total_count": len(history),
                "success_rate": len([h for h in history if h["status"] == "completed"]) / len(history) * 100 if history else 0
            }

        except Exception as e:
            logger.error(f"Error in get_workflow_history_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def _execute_and_store_workflow(self, workflow: WorkflowExecution):
        """Execute workflow and store in history"""
        try:
            result = await self.workflow_engine.execute_workflow(workflow)
            self.workflow_history.append(result)

            # Keep only last 1000 workflows in history
            if len(self.workflow_history) > 1000:
                self.workflow_history = self.workflow_history[-1000:]

        except Exception as e:
            logger.error(f"Error executing workflow {workflow.workflow_id}: {e}")
            workflow.status = WorkflowStatus.FAILED
            workflow.errors.append(str(e))
            self.workflow_history.append(workflow)


# Example usage and testing functions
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
                "user_id": "demo_user",
                "shopping_list": shopping_list,
                "user_location": user_location,
                "user_preferences": {
                    "dietary_restrictions": ["organic"],
                    "budget_limit": 100.0,
                    "preferred_stores": ["walmart", "whole_foods"]
                }
            }
        })

        print(f"Optimization Workflow Started: {result['workflow_id']}")
        print(f"Status: {result['status']}")
        print(f"Estimated Completion: {result['estimated_completion']} seconds")

        # Wait a moment for workflow to complete
        await asyncio.sleep(2)

        # Check status
        status_result = await agent.get_workflow_status_handler({
            "method": "get_workflow_status",
            "params": {"workflow_id": result['workflow_id']}
        })

        print(f"Final Status: {status_result['status']}")
        print(f"Progress: {status_result['progress']:.1f}%")

        # Demo 2: Price Comparison
        print("\n--- Demo 2: Price Comparison ---")

        price_result = await agent.compare_prices_handler({
            "method": "compare_prices",
            "params": {
                "user_id": "demo_user",
                "shopping_list": ["milk", "bread", "eggs"],
                "user_location": user_location
            }
        })

        print(f"Price Comparison Status: {price_result['status']}")
        print(f"Execution Time: {price_result['execution_time']:.2f}s")

        # Demo 3: Custom Workflow Execution
        print("\n--- Demo 3: Custom Workflow Execution ---")

        custom_workflow = {
            "workflow_type": "custom_workflow",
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

        print(f"Custom Workflow ID: {custom_result['workflow_id']}")
        print(f"Status: {custom_result['status']}")
        print(f"Execution Time: {custom_result['execution_time']:.2f}s")

        # Demo 4: Template Execution
        print("\n--- Demo 4: Template Execution ---")

        template_result = await agent.execute_template_handler({
            "method": "execute_template",
            "params": {
                "template_id": "price_comparison",
                "user_id": "demo_user",
                "params": {
                    "parse_items": {"shopping_list": ["template item 1", "template item 2"]},
                    "get_prices": {"include_offers": True}
                }
            }
        })

        print(f"Template Execution: {template_result['template_id']}")
        print(f"Status: {template_result['status']}")
        print(f"Execution Time: {template_result['execution_time']:.2f}s")

        # Demo 5: Workflow Management
        print("\n--- Demo 5: Workflow Management ---")

        # List workflows
        list_result = await agent.list_workflows_handler({
            "method": "list_workflows",
            "params": {"user_id": "demo_user", "limit": 10}
        })

        print(f"Total Workflows: {list_result['total_count']}")
        print(f"Active Workflows: {list_result['active_count']}")
        print(f"Completed Workflows: {list_result['completed_count']}")

        # Get workflow history
        history_result = await agent.get_workflow_history_handler({
            "method": "get_workflow_history",
            "params": {"user_id": "demo_user", "limit": 5}
        })

        print(f"Workflow History: {len(history_result['history'])} items")
        if history_result['history']:
            latest = history_result['history'][0]
            print(f"Latest Workflow: {latest['type']} - {latest['status']}")

    finally:
        await agent.shutdown()

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_orchestration_agent())
