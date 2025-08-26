# Orchestration Agent for GroceryOptima

The Orchestration Agent is the central nervous system of the GroceryOptima platform, responsible for coordinating all sub-agents to deliver seamless, end-to-end grocery shopping optimization experiences. It manages complex workflows, handles inter-agent communication, and provides comprehensive error handling and recovery mechanisms.

## 🚀 Features

- **Unified API**: Single entry point for all grocery shopping optimization workflows
- **Complex Workflow Management**: Handle multi-step, dependency-based workflows with parallel execution
- **Multi-Agent Coordination**: Seamless integration with all GroceryOptima agents
- **Template-Based Workflows**: Pre-built workflow templates for common use cases
- **Real-Time Monitoring**: Live workflow status tracking and progress monitoring
- **Error Recovery**: Automatic retry, circuit breaker, and fallback mechanisms
- **Performance Optimization**: Load balancing, caching, and resource management
- **Scalable Architecture**: Handle thousands of concurrent workflows

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Workflow Management](#workflow-management)
- [Multi-Agent Coordination](#multi-agent-coordination)
- [Template System](#template-system)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Examples](#examples)
- [Best Practices](#best-practices)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- aiohttp (for async HTTP communication)
- MCP Framework (already installed)
- Optional: redis (for caching and session management)

### Installation

```bash
# Navigate to the Orchestration Agent directory
cd agents/orchestration-agent

# Install dependencies
pip install aiohttp redis

# For production deployment
pip install gunicorn uvicorn
```

## 🚀 Quick Start

### Basic Workflow Execution

```python
from agents.orchestration_agent import OrchestrationAgent

# Create the agent
agent = OrchestrationAgent()
await agent.initialize()

# Execute complete shopping optimization
result = await agent.optimize_shopping_handler({
    "method": "optimize_shopping",
    "params": {
        "user_id": "user123",
        "shopping_list": ["organic milk", "whole grain bread", "free range eggs"],
        "user_location": {"lat": 40.7282, "lng": -73.7949},
        "user_preferences": {
            "dietary_restrictions": ["organic"],
            "budget_limit": 100.0
        }
    }
})

print(f"Workflow ID: {result['result']['workflow_id']}")
print(f"Status: {result['result']['status']}")
```

### Template-Based Execution

```python
# Execute a pre-built template
result = await agent.execute_template_handler({
    "method": "execute_template",
    "params": {
        "template_id": "price_comparison",
        "user_id": "user123",
        "params": {
            "parse_items": {"shopping_list": ["milk", "bread", "eggs"]},
            "get_prices": {"include_offers": True}
        }
    }
})

print(f"Template Execution: {result['result']['template_id']}")
```

### Custom Workflow

```python
# Define and execute custom workflow
custom_workflow = {
    "workflow_type": "custom_optimization",
    "steps": [
        {
            "step_id": "parse_list",
            "agent_role": "item_parser",
            "method": "parse_shopping_list",
            "params": {"shopping_list": ["custom item 1", "custom item 2"]},
            "timeout_seconds": 15
        },
        {
            "step_id": "find_products",
            "agent_role": "catalog_matching",
            "method": "match_products",
            "params": {"parsed_items": []},
            "depends_on": ["parse_list"],
            "timeout_seconds": 30
        }
    ],
    "timeout_seconds": 90,
    "enable_parallel": True
}

result = await agent.execute_workflow_handler({
    "method": "execute_workflow",
    "params": custom_workflow
})
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Request  │ -> │  Orchestration   │ -> │   Sub-Agents    │
│                 │    │   Engine         │    │   (6 Agents)    │
│ • Unified API   │    │                  │    │                 │
│ • Templates     │    │ • Workflow       │    │ • Item Parser   │
│ • Monitoring    │    │   Execution      │    │ • Catalog Match │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Workflow      │    │   Communication  │    │   Template      │
│   Management    │    │   Manager        │    │   System        │
│                 │    │                  │    │                 │
│ • Dependencies  │    │ • HTTP/Async     │    │ • Pre-built     │
│ • Parallel Exec │    │ • Load Balance   │    │   Workflows     │
│ • Error Recovery│    │ • Circuit Breaker│    │ • Customization │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │   Monitoring &     │
                    │   Analytics        │
                    │                    │
                    │ • Real-time        │
                    │   Status           │
                    │ • Performance      │
                    │   Metrics          │
                    │ • Error Tracking   │
                    │ • Audit Logs       │
                    └────────────────────┘
```

### Workflow Execution Engine

```python
# Complete workflow execution flow
async def execute_complete_workflow(workflow: WorkflowExecution):
    # 1. Build dependency graph
    dependency_graph = build_dependency_graph(workflow.steps)

    # 2. Execute steps in dependency order
    if workflow.enable_parallel_execution:
        await execute_parallel(workflow, dependency_graph)
    else:
        await execute_sequential(workflow, dependency_graph)

    # 3. Aggregate results
    final_result = aggregate_results(workflow)

    # 4. Handle post-execution tasks
    await handle_workflow_completion(workflow)

    return final_result
```

### Communication Architecture

```python
# Multi-agent communication manager
class AgentCommunicationManager:
    def __init__(self):
        self.endpoints = {
            "item_parser": "http://localhost:8001",
            "catalog_matching": "http://localhost:8002",
            "price_availability": "http://localhost:8003",
            "routing_cost": "http://localhost:8004",
            "multi_store_optimization": "http://localhost:8005",
            "store_integration": "http://localhost:8006"
        }

    async def send_to_agent(self, agent_role, method, params):
        # Route to appropriate agent
        endpoint = self.endpoints[agent_role]

        # Add retry logic and circuit breaker
        response = await self._send_with_retry(endpoint, method, params)

        # Handle authentication and error recovery
        return await self._process_response(response)
```

## 🔄 Workflow Management

### Workflow Types

#### Complete Shopping Optimization
```python
# End-to-end shopping optimization workflow
complete_workflow = {
    "workflow_type": "complete_shopping_optimization",
    "steps": [
        {
            "step_id": "parse_items",
            "agent_role": "item_parser",
            "method": "parse_shopping_list",
            "params": {"shopping_list": ["organic milk", "whole grain bread"]}
        },
        {
            "step_id": "match_products",
            "agent_role": "catalog_matching",
            "method": "match_products",
            "depends_on": ["parse_items"]
        },
        {
            "step_id": "get_prices",
            "agent_role": "price_availability",
            "method": "get_prices",
            "depends_on": ["match_products"]
        },
        {
            "step_id": "optimize_shopping",
            "agent_role": "multi_store_optimization",
            "method": "optimize_shopping",
            "depends_on": ["get_prices"],
            "critical": True  # Workflow fails if this fails
        }
    ],
    "timeout_seconds": 300,
    "enable_parallel_execution": True
}
```

#### Price Comparison
```python
# Simple price comparison workflow
price_comparison = {
    "workflow_type": "price_comparison",
    "steps": [
        {
            "step_id": "parse_items",
            "agent_role": "item_parser",
            "method": "parse_shopping_list",
            "params": {"shopping_list": ["milk", "bread", "eggs"]}
        },
        {
            "step_id": "get_prices",
            "agent_role": "price_availability",
            "method": "get_prices",
            "depends_on": ["parse_items"]
        }
    ],
    "timeout_seconds": 60,
    "enable_parallel_execution": False
}
```

### Dependency Management

```python
# Complex dependency graph
complex_workflow = {
    "steps": [
        {"step_id": "A", "agent_role": "item_parser", "method": "parse"},
        {"step_id": "B", "agent_role": "catalog_matching", "method": "match", "depends_on": ["A"]},
        {"step_id": "C", "agent_role": "price_availability", "method": "price", "depends_on": ["A"]},
        {"step_id": "D", "agent_role": "routing_cost", "method": "route", "depends_on": ["B", "C"]},
        {"step_id": "E", "agent_role": "multi_store_optimization", "method": "optimize", "depends_on": ["D"]},
        {"step_id": "F", "agent_role": "store_integration", "method": "checkout", "depends_on": ["E"]}
    ]
}

# Execution order: A -> (B, C) -> D -> E -> F
# B and C can execute in parallel after A completes
```

### Parallel Execution

```python
# Parallel workflow execution with concurrency control
async def execute_parallel(workflow, dependency_graph):
    pending_steps = {step.step_id: step for step in workflow.steps}
    running_tasks = {}
    completed_steps = set()
    semaphore = asyncio.Semaphore(workflow.max_concurrent_steps)

    while pending_steps or running_tasks:
        # Find steps that can be started
        ready_steps = []
        for step_id, step in pending_steps.items():
            dependencies_satisfied = all(
                dep_id in completed_steps
                for dep_id in dependency_graph.get(step_id, [])
            )

            if dependencies_satisfied:
                ready_steps.append(step)

        # Start ready steps (limited by concurrency)
        for step in ready_steps[:workflow.max_concurrent_steps]:
            async with semaphore:
                if step.step_id not in running_tasks:
                    task = asyncio.create_task(execute_step(workflow.workflow_id, step))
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

        await asyncio.sleep(0.1)  # Prevent busy waiting
```

## 🤖 Multi-Agent Coordination

### Agent Integration Patterns

#### Direct MCP Communication
```python
# Direct communication with sub-agents
async def coordinate_agents():
    # Communicate with Item Parser Agent
    parse_result = await communication_manager.send_to_agent(
        AgentRole.ITEM_PARSER,
        "parse_shopping_list",
        {"shopping_list": ["organic milk", "whole grain bread"]}
    )

    # Communicate with Catalog Matching Agent
    match_result = await communication_manager.send_to_agent(
        AgentRole.CATALOG_MATCHING,
        "match_products",
        {"parsed_items": parse_result["result"]["parsed_items"]}
    )

    # Continue with other agents...
    return consolidate_results([parse_result, match_result])
```

#### Circuit Breaker Pattern
```python
# Circuit breaker for agent communication
class AgentCircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half_open

    async def execute_with_circuit_breaker(self, agent_call):
        if self.state == "open":
            if self._should_attempt_reset():
                self.state = "half_open"
            else:
                raise CircuitBreakerOpenException()

        try:
            result = await agent_call()
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise e

    def _on_success(self):
        self.failure_count = 0
        self.state = "closed"

    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()

        if self.failure_count >= self.failure_threshold:
            self.state = "open"
```

#### Load Balancing
```python
# Load balancing across agent instances
class AgentLoadBalancer:
    def __init__(self, agent_endpoints):
        self.endpoints = agent_endpoints
        self.health_status = {}
        self.request_counts = {}

    async def select_endpoint(self, agent_role, strategy="round_robin"):
        """Select best endpoint based on strategy"""
        available_endpoints = [
            ep for ep in self.endpoints
            if self.health_status.get(ep, True)
        ]

        if not available_endpoints:
            raise NoHealthyEndpointsException()

        if strategy == "round_robin":
            return self._round_robin_select(available_endpoints)
        elif strategy == "least_loaded":
            return self._least_loaded_select(available_endpoints)
        elif strategy == "adaptive":
            return self._adaptive_select(available_endpoints)

    def _least_loaded_select(self, endpoints):
        """Select endpoint with least active requests"""
        return min(endpoints, key=lambda ep: self.request_counts.get(ep, 0))
```

### Data Flow Coordination

```python
# Complex data flow between agents
async def coordinate_complex_workflow():
    # Step 1: Parse shopping list
    parsed_data = await call_item_parser(shopping_list)

    # Step 2: Parallel processing
    match_task = asyncio.create_task(call_catalog_matching(parsed_data))
    location_task = asyncio.create_task(call_routing_cost(user_location))

    match_result, location_result = await asyncio.gather(match_task, location_task)

    # Step 3: Price checking with location data
    price_data = await call_price_availability(match_result, location_result)

    # Step 4: Multi-store optimization
    optimization = await call_multi_store_optimization(price_data, user_constraints)

    # Step 5: Store integration for checkout
    checkout = await call_store_integration(optimization, user_payment_info)

    return {
        "parsed_items": parsed_data,
        "matched_products": match_result,
        "location_analysis": location_result,
        "price_comparison": price_data,
        "optimization_plan": optimization,
        "checkout_result": checkout
    }
```

## 📋 Template System

### Built-in Templates

#### Complete Shopping Optimization Template
```python
complete_template = WorkflowTemplate(
    template_id="complete_shopping_optimization",
    name="Complete Shopping Optimization",
    workflow_type=WorkflowType.COMPLETE_SHOPPING_OPTIMIZATION,
    description="End-to-end grocery shopping optimization",
    steps=[
        # Item parsing step
        WorkflowStep(
            step_id="parse_items",
            agent_role=AgentRole.ITEM_PARSER,
            method="parse_shopping_list",
            params={"shopping_list": []},  # Filled at runtime
            timeout_seconds=15
        ),

        # Product matching step
        WorkflowStep(
            step_id="match_products",
            agent_role=AgentRole.CATALOG_MATCHING,
            method="match_products",
            params={"parsed_items": []},  # From parse_items result
            depends_on=["parse_items"],
            timeout_seconds=30
        ),

        # Price checking step
        WorkflowStep(
            step_id="get_prices",
            agent_role=AgentRole.PRICE_AVAILABILITY,
            method="get_prices",
            params={"products": []},  # From match_products result
            depends_on=["match_products"],
            timeout_seconds=45
        ),

        # Optimization step
        WorkflowStep(
            step_id="optimize_shopping",
            agent_role=AgentRole.MULTI_STORE_OPTIMIZATION,
            method="optimize_shopping",
            params={
                "products": [],  # From get_prices result
                "available_stores": [],  # From get_prices result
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
```

#### Price Comparison Template
```python
price_template = WorkflowTemplate(
    template_id="price_comparison",
    name="Price Comparison",
    workflow_type=WorkflowType.PRICE_COMPARISON,
    description="Compare prices across stores",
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
```

### Custom Template Creation

```python
# Create custom template
custom_template = WorkflowTemplate(
    template_id="loyalty_optimization",
    name="Loyalty Program Optimization",
    workflow_type=WorkflowType.LOYALTY_OPTIMIZATION,
    description="Optimize shopping for loyalty benefits",
    steps=[
        # Analyze spending patterns
        WorkflowStep(
            step_id="analyze_spending",
            agent_role=AgentRole.CATALOG_MATCHING,
            method="analyze_shopping_patterns",
            params={"user_history": [], "time_period": "6months"},
            timeout_seconds=20
        ),

        # Get current offers
        WorkflowStep(
            step_id="get_offers",
            agent_role=AgentRole.PRICE_AVAILABILITY,
            method="get_current_offers",
            params={"user_preferences": {}},
            timeout_seconds=15
        ),

        # Generate recommendations
        WorkflowStep(
            step_id="generate_recommendations",
            agent_role=AgentRole.MULTI_STORE_OPTIMIZATION,
            method="generate_loyalty_recommendations",
            params={
                "spending_patterns": {},  # From analyze_spending
                "current_offers": {},     # From get_offers
                "loyalty_balance": {}
            },
            depends_on=["analyze_spending", "get_offers"],
            timeout_seconds=25
        )
    ],
    estimated_duration=60,
    tags=["loyalty", "recommendations", "personalization"]
)

# Register template
agent.workflow_engine.register_template(custom_template)
```

### Template Customization

```python
# Customize template parameters at runtime
customized_result = await agent.execute_template_handler({
    "method": "execute_template",
    "params": {
        "template_id": "price_comparison",
        "user_id": "user123",
        "params": {
            "parse_items": {
                "shopping_list": ["organic milk", "vegan cheese"],
                "preferences": {"dietary": ["organic", "vegan"]}
            },
            "get_prices": {
                "include_offers": True,
                "price_history": True,
                "store_filter": ["whole_foods", "trader_joes"]
            }
        }
    }
})
```

## 🔧 API Reference

### Core Methods

#### `optimize_shopping`
Execute complete shopping optimization workflow.

```json
{
  "method": "optimize_shopping",
  "params": {
    "user_id": "user123",
    "shopping_list": ["organic milk", "whole grain bread", "free range eggs"],
    "user_location": {"lat": 40.7282, "lng": -73.7949},
    "user_preferences": {
      "dietary_restrictions": ["organic"],
      "budget_limit": 100.0,
      "preferred_stores": ["walmart", "whole_foods"]
    },
    "budget_constraints": {"max_budget": 100.0},
    "time_constraints": {"max_time": 90}
  }
}
```

**Response:**
```json
{
  "result": {
    "workflow_id": "workflow_123",
    "status": "running",
    "estimated_completion": 150
  }
}
```

#### `execute_workflow`
Execute custom workflow with specific steps.

```json
{
  "method": "execute_workflow",
  "params": {
    "workflow_type": "custom_workflow",
    "user_id": "user123",
    "steps": [
      {
        "step_id": "parse",
        "agent_role": "item_parser",
        "method": "parse_shopping_list",
        "params": {"shopping_list": ["milk", "bread"]},
        "timeout_seconds": 15
      },
      {
        "step_id": "match",
        "agent_role": "catalog_matching",
        "method": "match_products",
        "params": {"parsed_items": []},
        "depends_on": ["parse"],
        "timeout_seconds": 30
      }
    ],
    "timeout_seconds": 90,
    "enable_parallel": true
  }
}
```

#### `execute_template`
Execute pre-built workflow template.

```json
{
  "method": "execute_template",
  "params": {
    "template_id": "price_comparison",
    "user_id": "user123",
    "params": {
      "parse_items": {"shopping_list": ["milk", "bread", "eggs"]},
      "get_prices": {"include_offers": true}
    }
  }
}
```

#### `get_workflow_status`
Get current status of a workflow.

```json
{
  "method": "get_workflow_status",
  "params": {
    "workflow_id": "workflow_123"
  }
}
```

**Response:**
```json
{
  "result": {
    "workflow_id": "workflow_123",
    "status": "running",
    "progress": 66.7,
    "step_details": [
      {
        "step_id": "parse_items",
        "status": "completed",
        "execution_time": 0.8
      },
      {
        "step_id": "match_products",
        "status": "completed",
        "execution_time": 2.1
      },
      {
        "step_id": "get_prices",
        "status": "running",
        "execution_time": null
      }
    ],
    "created_at": "2024-01-15T10:30:00Z",
    "started_at": "2024-01-15T10:30:05Z",
    "estimated_completion": 45
  }
}
```

#### `cancel_workflow`
Cancel a running workflow.

```json
{
  "method": "cancel_workflow",
  "params": {
    "workflow_id": "workflow_123"
  }
}
```

**Response:**
```json
{
  "result": {
    "workflow_id": "workflow_123",
    "status": "cancelled",
    "message": "Workflow cancelled successfully"
  }
}
```

#### `list_workflows`
List workflows with filtering options.

```json
{
  "method": "list_workflows",
  "params": {
    "user_id": "user123",
    "status": "completed",
    "limit": 50
  }
}
```

**Response:**
```json
{
  "result": {
    "workflows": [
      {
        "workflow_id": "workflow_123",
        "status": "completed",
        "type": "complete_shopping_optimization",
        "created_at": "2024-01-15T10:30:00Z",
        "completed_at": "2024-01-15T10:32:30Z",
        "execution_time": 150.0
      }
    ],
    "total_count": 1,
    "active_count": 0,
    "completed_count": 1
  }
}
```

## ⚙️ Configuration

### Environment Variables

```bash
# Agent Endpoints
export ORCHESTRATION_ITEM_PARSER_ENDPOINT_URL="http://localhost:8001"
export ORCHESTRATION_CATALOG_MATCHING_ENDPOINT_URL="http://localhost:8002"
export ORCHESTRATION_PRICE_AVAILABILITY_ENDPOINT_URL="http://localhost:8003"
export ORCHESTRATION_ROUTING_COST_ENDPOINT_URL="http://localhost:8004"
export ORCHESTRATION_MULTI_STORE_OPTIMIZATION_ENDPOINT_URL="http://localhost:8005"
export ORCHESTRATION_STORE_INTEGRATION_ENDPOINT_URL="http://localhost:8006"

# Workflow Management
export ORCHESTRATION_MAX_CONCURRENT_WORKFLOWS=50
export ORCHESTRATION_DEFAULT_TIMEOUT=300
export ORCHESTRATION_MAX_CONCURRENT_STEPS=10

# Communication
export ORCHESTRATION_COMM_TIMEOUT=30
export ORCHESTRATION_CONNECTION_POOL_SIZE=20
export ORCHESTRATION_ENABLE_LOAD_BALANCING="true"

# Monitoring
export ORCHESTRATION_ENABLE_AUDIT_LOGGING="true"
export ORCHESTRATION_METRICS_ENABLED="true"
export ORCHESTRATION_CLOUDWATCH_ENABLED="true"

# Features
export ORCHESTRATION_ENABLE_WORKFLOW_PERSISTENCE="true"
export ORCHESTRATION_ENABLE_ERROR_RECOVERY="true"
export ORCHESTRATION_ENABLE_PARALLEL_EXECUTION="true"
```

### Configuration File

```python
from agents.orchestration_agent.config import OrchestrationConfig

config = OrchestrationConfig(
    # Agent endpoints
    agent_endpoints={
        "item-parser-agent": AgentEndpointConfig(
            agent_id="item-parser-agent",
            role="item_parser",
            endpoint_url="http://localhost:8001",
            api_key="item_parser_api_key",
            timeout_seconds=15
        ),
        "catalog-matching-agent": AgentEndpointConfig(
            agent_id="catalog-matching-agent",
            role="catalog_matching",
            endpoint_url="http://localhost:8002",
            timeout_seconds=30
        )
    },

    # Workflow configuration
    workflow=WorkflowConfig(
        max_concurrent_workflows=100,
        default_timeout_seconds=300,
        max_concurrent_steps=15,
        enable_workflow_persistence=True,
        enable_workflow_monitoring=True
    ),

    # Communication configuration
    communication=CommunicationConfig(
        default_timeout_seconds=30,
        connection_pool_size=25,
        enable_load_balancing=True,
        enable_circuit_breaker=True,
        enable_compression=True
    ),

    # Template configuration
    template=TemplateConfig(
        enable_template_caching=True,
        enable_template_validation=True,
        enable_dynamic_templates=True
    ),

    # Monitoring configuration
    monitoring=MonitoringConfig(
        enabled=True,
        log_level="INFO",
        enable_audit_logging=True,
        enable_cloudwatch_dashboards=True
    )
)
```

## 💡 Examples

### Complete Shopping Optimization Workflow

```python
async def complete_shopping_optimization_example():
    """Complete end-to-end shopping optimization"""

    agent = OrchestrationAgent()
    await agent.initialize()

    try:
        # Define shopping scenario
        shopping_list = [
            "organic whole milk", "whole grain bread", "free range eggs",
            "grass fed ground beef", "organic bananas", "vegan yogurt",
            "gluten free pasta", "lactose free cheese", "fair trade coffee"
        ]

        user_location = {"lat": 40.7128, "lng": -74.0060}

        user_preferences = {
            "dietary_restrictions": ["organic", "grass_fed"],
            "allergies": ["gluten", "lactose"],
            "budget_limit": 150.0,
            "preferred_stores": ["whole_foods", "trader_joes", "walmart"],
            "shopping_frequency": "weekly",
            "family_size": 4
        }

        budget_constraints = {
            "max_budget": 150.0,
            "category_limits": {
                "dairy": 40.0,
                "bakery": 25.0,
                "produce": 30.0,
                "meat": 35.0,
                "pantry": 20.0
            }
        }

        time_constraints = {
            "max_shopping_time": 90,
            "preferred_times": ["09:00-12:00", "15:00-17:00"],
            "avoid_peak_hours": True
        }

        # Execute complete shopping optimization
        result = await agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": "shopping_demo_user",
                "shopping_list": shopping_list,
                "user_location": user_location,
                "user_preferences": user_preferences,
                "budget_constraints": budget_constraints,
                "time_constraints": time_constraints,
                "optimization_objective": "best_value",
                "include_alternatives": True,
                "detailed_analysis": True
            }
        })

        workflow_id = result["result"]["workflow_id"]
        print(f"Optimization workflow started: {workflow_id}")

        # Monitor workflow progress
        while True:
            status_result = await agent.get_workflow_status_handler({
                "method": "get_workflow_status",
                "params": {"workflow_id": workflow_id}
            })

            status = status_result["result"]
            print(f"Progress: {status['progress']:.1f}% - {status['status']}")

            if status["status"] in ["completed", "failed", "cancelled"]:
                break

            await asyncio.sleep(5)  # Check every 5 seconds

        # Get final results
        final_status = await agent.get_workflow_status_handler({
            "method": "get_workflow_status",
            "params": {"workflow_id": workflow_id}
        })

        if final_status["result"]["status"] == "completed":
            print("\n=== OPTIMIZATION RESULTS ===")
            print("✅ Shopping optimization completed successfully!")
            print(f"📊 Total execution time: {final_status['result']['estimated_completion']:.1f}s")

            # In a real implementation, you would fetch the actual results
            # from the workflow's final_result
            print("📋 Optimized shopping plan generated")
            print("🛒 Store assignments completed")
            print("💰 Cost savings calculated")
            print("⏱️ Time efficiency optimized")
            print("🌱 Environmental impact minimized")
        else:
            print(f"\n❌ Optimization failed: {final_status['result']['status']}")

    finally:
        await agent.shutdown()
```

### Multi-Workflow Coordination

```python
async def multi_workflow_coordination():
    """Demonstrate coordination of multiple workflows"""

    agent = OrchestrationAgent()
    await agent.initialize()

    try:
        user_id = "multi_workflow_user"

        # Start multiple workflows in parallel
        workflows = []

        # Workflow 1: Price comparison
        price_workflow = await agent.execute_template_handler({
            "method": "execute_template",
            "params": {
                "template_id": "price_comparison",
                "user_id": user_id,
                "params": {
                    "parse_items": {"shopping_list": ["milk", "bread", "eggs"]},
                    "get_prices": {"include_offers": True}
                }
            }
        })
        workflows.append(("price_comparison", price_workflow["result"]["workflow_id"]))

        # Workflow 2: Availability check
        availability_workflow = await agent.check_availability_handler({
            "method": "check_availability",
            "params": {
                "user_id": user_id,
                "products": ["organic milk", "whole grain bread"],
                "stores": ["walmart", "target", "safeway"]
            }
        })
        workflows.append(("availability", availability_workflow["result"]["workflow_id"]))

        # Workflow 3: Custom optimization
        custom_workflow = await agent.execute_workflow_handler({
            "method": "execute_workflow",
            "params": {
                "workflow_type": "custom_analysis",
                "user_id": user_id,
                "steps": [
                    {
                        "step_id": "dietary_analysis",
                        "agent_role": "item_parser",
                        "method": "analyze_dietary_requirements",
                        "params": {"shopping_list": ["almond milk", "vegan cheese", "quinoa"]},
                        "timeout_seconds": 10
                    },
                    {
                        "step_id": "store_recommendation",
                        "agent_role": "catalog_matching",
                        "method": "find_stores_for_dietary",
                        "params": {"dietary_requirements": [], "user_location": {"lat": 40.7128, "lng": -74.0060}},
                        "depends_on": ["dietary_analysis"],
                        "timeout_seconds": 15
                    }
                ],
                "timeout_seconds": 45
            }
        })
        workflows.append(("custom", custom_workflow["result"]["workflow_id"]))

        # Monitor all workflows
        print("Monitoring multiple workflows...")
        active_workflows = workflows.copy()

        while active_workflows:
            for workflow_name, workflow_id in active_workflows[:]:
                status_result = await agent.get_workflow_status_handler({
                    "method": "get_workflow_status",
                    "params": {"workflow_id": workflow_id}
                })

                status = status_result["result"]
                print(f"{workflow_name}: {status['progress']:.1f}% - {status['status']}")

                if status["status"] in ["completed", "failed", "cancelled"]:
                    active_workflows.remove((workflow_name, workflow_id))

            if active_workflows:
                await asyncio.sleep(2)

        print("\nAll workflows completed!")

        # Get summary of all workflows
        all_workflows = await agent.list_workflows_handler({
            "method": "list_workflows",
            "params": {"user_id": user_id, "limit": 10}
        })

        print(f"\nWorkflow Summary:")
        print(f"Total Workflows: {all_workflows['result']['total_count']}")
        print(f"Active: {all_workflows['result']['active_count']}")
        print(f"Completed: {all_workflows['result']['completed_count']}")

    finally:
        await agent.shutdown()
```

### Error Handling and Recovery

```python
async def error_handling_and_recovery():
    """Demonstrate error handling and recovery capabilities"""

    agent = OrchestrationAgent()
    await agent.initialize()

    try:
        # Test with invalid parameters (should handle gracefully)
        invalid_result = await agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": "error_test_user",
                "shopping_list": [],  # Empty list - should cause error
                "user_location": {"lat": 40.7128, "lng": -74.0060}
            }
        })

        if "error" in invalid_result:
            print(f"✓ Error handled gracefully: {invalid_result['error']['message']}")

        # Test workflow cancellation
        valid_result = await agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": "cancel_test_user",
                "shopping_list": ["milk", "bread", "eggs"],
                "user_location": {"lat": 40.7128, "lng": -74.0060}
            }
        })

        workflow_id = valid_result["result"]["workflow_id"]
        print(f"Started workflow: {workflow_id}")

        # Cancel the workflow
        cancel_result = await agent.cancel_workflow_handler({
            "method": "cancel_workflow",
            "params": {"workflow_id": workflow_id}
        })

        if cancel_result["result"]["status"] == "cancelled":
            print("✓ Workflow cancelled successfully")

        # Verify cancellation
        status_result = await agent.get_workflow_status_handler({
            "method": "get_workflow_status",
            "params": {"workflow_id": workflow_id}
        })

        if status_result["result"]["status"] == "cancelled":
            print("✓ Cancellation confirmed")

        # Test template error handling
        template_error = await agent.execute_template_handler({
            "method": "execute_template",
            "params": {
                "template_id": "nonexistent_template",
                "user_id": "template_error_user"
            }
        })

        if "error" in template_error:
            print(f"✓ Template error handled: {template_error['error']['message']}")

        print("\nError handling and recovery test completed!")

    finally:
        await agent.shutdown()
```

### Real-Time Workflow Monitoring

```python
async def real_time_workflow_monitoring():
    """Demonstrate real-time workflow monitoring"""

    agent = OrchestrationAgent()
    await agent.initialize()

    try:
        # Start a complex workflow
        result = await agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": "monitoring_demo_user",
                "shopping_list": [
                    "organic milk", "whole grain bread", "free range eggs",
                    "grass fed beef", "organic vegetables", "vegan snacks"
                ],
                "user_location": {"lat": 40.7128, "lng": -74.0060},
                "user_preferences": {"dietary_restrictions": ["organic"]},
                "detailed_analysis": True
            }
        })

        workflow_id = result["result"]["workflow_id"]
        print(f"Monitoring workflow: {workflow_id}")

        # Monitor workflow in real-time
        start_time = asyncio.get_event_loop().time()
        last_progress = 0

        while True:
            status_result = await agent.get_workflow_status_handler({
                "method": "get_workflow_status",
                "params": {"workflow_id": workflow_id}
            })

            status = status_result["result"]
            current_progress = status["progress"]

            # Show progress updates
            if current_progress > last_progress:
                elapsed = asyncio.get_event_loop().time() - start_time
                print(f"Progress: {current_progress:.1f}% - {status['status']} ({elapsed:.1f}s)")

                # Show step details
                for step in status["step_details"]:
                    if step["execution_time"]:
                        print(f"  ✓ {step['step_id']}: {step['execution_time']:.2f}s")
                    else:
                        print(f"  → {step['step_id']}: {step['status']}")

                last_progress = current_progress

            if status["status"] in ["completed", "failed", "cancelled"]:
                total_time = asyncio.get_event_loop().time() - start_time
                print(f"\nWorkflow {status['status']} in {total_time:.1f}s")
                break

            await asyncio.sleep(1)  # Update every second

        print("\nReal-time monitoring completed!")

    finally:
        await agent.shutdown()
```

### Template-Based Workflows

```python
async def template_based_workflows():
    """Demonstrate template-based workflow execution"""

    agent = OrchestrationAgent()
    await agent.initialize()

    try:
        user_id = "template_demo_user"

        # Execute price comparison template
        price_result = await agent.execute_template_handler({
            "method": "execute_template",
            "params": {
                "template_id": "price_comparison",
                "user_id": user_id,
                "params": {
                    "parse_items": {
                        "shopping_list": ["milk", "bread", "eggs", "cheese"],
                        "preferences": {"organic": True}
                    },
                    "get_prices": {
                        "include_offers": True,
                        "price_history": True,
                        "compare_stores": ["walmart", "target", "safeway"]
                    }
                }
            }
        })

        print(f"Price Comparison Template: {price_result['result']['workflow_id']}")

        # Execute store availability template
        availability_result = await agent.execute_template_handler({
            "method": "execute_template",
            "params": {
                "template_id": "store_availability",
                "user_id": user_id,
                "params": {
                    "check_availability": {
                        "products": ["organic milk", "whole grain bread"],
                        "stores": ["whole_foods", "trader_joes", "walmart"],
                        "include_inventory": True,
                        "check_substitutes": True
                    }
                }
            }
        })

        print(f"Availability Template: {availability_result['result']['workflow_id']}")

        # Monitor both templates
        template_workflows = [
            ("price_comparison", price_result["result"]["workflow_id"]),
            ("store_availability", availability_result["result"]["workflow_id"])
        ]

        print("\nMonitoring template workflows...")
        for template_name, workflow_id in template_workflows:
            status_result = await agent.get_workflow_status_handler({
                "method": "get_workflow_status",
                "params": {"workflow_id": workflow_id}
            })

            status = status_result["result"]
            print(f"{template_name}: {status['progress']:.1f}% - {status['status']}")

        print("\nTemplate-based workflows completed!")

    finally:
        await agent.shutdown()
```

## 🎯 Best Practices

### Workflow Design

```python
# Best practices for workflow design
class WorkflowDesignBestPractices:

    def create_resilient_workflow(self):
        """Create workflow with proper error handling"""
        return {
            "steps": [
                {
                    "step_id": "primary_operation",
                    "agent_role": "item_parser",
                    "method": "parse_shopping_list",
                    "timeout_seconds": 30,
                    "retry_count": 3,
                    "critical": True
                },
                {
                    "step_id": "fallback_operation",
                    "agent_role": "item_parser",
                    "method": "parse_simple_list",
                    "depends_on": ["primary_operation"],
                    "timeout_seconds": 15,
                    "retry_count": 2,
                    "critical": False  # Not critical, can fail
                }
            ],
            "error_handling": {
                "on_step_failure": "continue",
                "on_critical_failure": "stop",
                "fallback_enabled": True
            }
        }

    def create_efficient_workflow(self):
        """Create workflow optimized for performance"""
        return {
            "steps": [
                # Independent steps run in parallel
                {
                    "step_id": "parse_list",
                    "agent_role": "item_parser",
                    "method": "parse_shopping_list",
                    "timeout_seconds": 15
                },
                {
                    "step_id": "get_user_location",
                    "agent_role": "routing_cost",
                    "method": "get_user_location",
                    "timeout_seconds": 10
                },
                # Dependent steps wait for prerequisites
                {
                    "step_id": "match_products",
                    "agent_role": "catalog_matching",
                    "method": "match_products",
                    "depends_on": ["parse_list"],
                    "timeout_seconds": 30
                },
                {
                    "step_id": "optimize",
                    "agent_role": "multi_store_optimization",
                    "method": "optimize_shopping",
                    "depends_on": ["match_products", "get_user_location"],
                    "timeout_seconds": 60
                }
            ],
            "execution_mode": "parallel",
            "max_concurrent_steps": 5
        }

    def create_scalable_workflow(self):
        """Create workflow that scales with load"""
        return {
            "steps": [
                # Use batch processing for multiple items
                {
                    "step_id": "batch_parse",
                    "agent_role": "item_parser",
                    "method": "parse_multiple_lists",
                    "params": {"lists": [], "batch_size": 10},
                    "timeout_seconds": 60
                },
                # Use load balancing for resource-intensive operations
                {
                    "step_id": "distributed_matching",
                    "agent_role": "catalog_matching",
                    "method": "match_products_distributed",
                    "depends_on": ["batch_parse"],
                    "timeout_seconds": 120
                }
            ],
            "load_balancing": True,
            "resource_limits": {
                "max_memory_mb": 512,
                "max_cpu_percent": 80,
                "max_concurrent_steps": 3
            }
        }
```

### Error Handling Patterns

```python
# Comprehensive error handling patterns
class ErrorHandlingPatterns:

    async def handle_agent_unavailable(self, agent_role, operation, context):
        """Handle agent unavailability"""
        # Try alternative agent if available
        alternative_agents = self.get_alternative_agents(agent_role)

        for alt_agent in alternative_agents:
            try:
                result = await self.communication_manager.send_to_agent(
                    alt_agent, operation["method"], operation["params"]
                )
                return result
            except Exception:
                continue

        # If all alternatives fail, use cached data or defaults
        return await self.use_fallback_data(agent_role, operation)

    async def handle_timeout_errors(self, operation, timeout_seconds):
        """Handle timeout errors with progressive backoff"""
        max_retries = 3
        base_timeout = timeout_seconds

        for attempt in range(max_retries):
            try:
                timeout = base_timeout * (2 ** attempt)  # Exponential backoff
                return await asyncio.wait_for(
                    self.execute_operation(operation),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                if attempt == max_retries - 1:
                    raise
                continue

    async def handle_circuit_breaker_open(self, agent_role, operation):
        """Handle circuit breaker open state"""
        # Check if circuit breaker can be reset
        if self.can_reset_circuit_breaker(agent_role):
            await self.reset_circuit_breaker(agent_role)
            return await self.retry_operation(agent_role, operation)
        else:
            # Use degraded mode or cached results
            return await self.execute_degraded_operation(operation)

    async def handle_rate_limiting(self, agent_role, operation):
        """Handle rate limiting with queuing"""
        # Add to retry queue with exponential backoff
        retry_delay = self.calculate_retry_delay(agent_role)

        await asyncio.sleep(retry_delay)

        # Retry operation
        return await self.retry_operation(agent_role, operation)

    def get_alternative_agents(self, agent_role):
        """Get alternative agents for fallback"""
        alternatives = {
            AgentRole.ITEM_PARSER: [AgentRole.CATALOG_MATCHING],  # Limited fallback
            AgentRole.CATALOG_MATCHING: [AgentRole.PRICE_AVAILABILITY],
            AgentRole.PRICE_AVAILABILITY: [AgentRole.MULTI_STORE_OPTIMIZATION],
            AgentRole.MULTI_STORE_OPTIMIZATION: [AgentRole.STORE_INTEGRATION],
            AgentRole.STORE_INTEGRATION: []  # No fallback, critical
        }
        return alternatives.get(agent_role, [])

    async def use_fallback_data(self, agent_role, operation):
        """Use fallback data when all agents are unavailable"""
        fallback_data = {
            AgentRole.ITEM_PARSER: {
                "parsed_items": operation["params"].get("shopping_list", [])
            },
            AgentRole.CATALOG_MATCHING: {
                "matched_products": []
            },
            AgentRole.PRICE_AVAILABILITY: {
                "prices": {},
                "availability": {}
            }
        }

        return {
            "success": True,
            "result": fallback_data.get(agent_role, {}),
            "fallback": True,
            "message": "Using fallback data due to agent unavailability"
        }
```

### Performance Optimization

```python
# Performance optimization techniques
class PerformanceOptimization:

    def optimize_workflow_execution(self, workflow):
        """Optimize workflow for better performance"""
        optimizations = []

        # Analyze step dependencies
        dependency_graph = self.analyze_dependencies(workflow.steps)
        parallelizable_steps = self.find_parallelizable_steps(dependency_graph)

        if len(parallelizable_steps) > 1:
            optimizations.append("enable_parallel_execution")
            workflow.enable_parallel_execution = True

        # Optimize step ordering
        optimized_steps = self.optimize_step_order(workflow.steps, dependency_graph)
        workflow.steps = optimized_steps
        optimizations.append("optimize_step_order")

        # Set optimal concurrency
        optimal_concurrency = min(len(parallelizable_steps), 5)
        workflow.max_concurrent_steps = optimal_concurrency
        optimizations.append(f"set_concurrency_{optimal_concurrency}")

        # Optimize timeouts based on step complexity
        for step in workflow.steps:
            step.timeout_seconds = self.calculate_optimal_timeout(step)

        return optimizations

    def analyze_dependencies(self, steps):
        """Analyze step dependencies for optimization"""
        graph = defaultdict(list)

        for step in steps:
            for dependency in step.depends_on:
                graph[step.step_id].append(dependency)

        return dict(graph)

    def find_parallelizable_steps(self, dependency_graph):
        """Find steps that can be executed in parallel"""
        parallelizable = []

        for step_id, dependencies in dependency_graph.items():
            if not dependencies:  # No dependencies
                parallelizable.append(step_id)
            else:
                # Check if dependencies can be satisfied independently
                if self.can_parallelize_dependencies(dependencies):
                    parallelizable.append(step_id)

        return parallelizable

    def calculate_optimal_timeout(self, step):
        """Calculate optimal timeout based on step characteristics"""
        base_timeout = step.timeout_seconds

        # Adjust based on agent role complexity
        complexity_multipliers = {
            AgentRole.ITEM_PARSER: 0.8,
            AgentRole.CATALOG_MATCHING: 1.2,
            AgentRole.PRICE_AVAILABILITY: 1.5,
            AgentRole.ROUTING_COST: 1.0,
            AgentRole.MULTI_STORE_OPTIMIZATION: 2.0,
            AgentRole.STORE_INTEGRATION: 1.0
        }

        multiplier = complexity_multipliers.get(step.agent_role, 1.0)
        return int(base_timeout * multiplier)

    def can_parallelize_dependencies(self, dependencies):
        """Check if dependencies can be satisfied in parallel"""
        # This would analyze the dependency graph to determine
        # if dependencies have their own dependencies that can be parallelized
        return len(dependencies) <= 2  # Simple heuristic
```

### Monitoring and Observability

```python
# Comprehensive monitoring setup
class WorkflowMonitoring:

    def __init__(self, agent):
        self.agent = agent
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()

    async def monitor_workflow_health(self):
        """Monitor overall workflow health"""
        while True:
            # Collect workflow metrics
            active_workflows = len(self.agent.active_workflows)
            completed_workflows = len([
                w for w in self.agent.workflow_history
                if w.status == WorkflowStatus.COMPLETED
            ])

            # Check thresholds
            if active_workflows > 50:
                await self.alert_manager.send_alert(
                    "High active workflow count",
                    f"Active workflows: {active_workflows}"
                )

            success_rate = completed_workflows / max(completed_workflows + active_workflows, 1)
            if success_rate < 0.9:
                await self.alert_manager.send_alert(
                    "Low workflow success rate",
                    ".2%"
                )

            await asyncio.sleep(60)  # Check every minute

    async def monitor_agent_communication(self):
        """Monitor agent communication health"""
        while True:
            health_status = await self.agent.communication_manager.health_check_all_agents()

            unhealthy_agents = [
                agent for agent, healthy in health_status.items()
                if not healthy
            ]

            if unhealthy_agents:
                await self.alert_manager.send_alert(
                    "Unhealthy agents detected",
                    f"Unhealthy agents: {', '.join(unhealthy_agents)}"
                )

            # Track communication metrics
            for agent, healthy in health_status.items():
                self.metrics_collector.record_metric(
                    f"agent_health_{agent}",
                    1 if healthy else 0
                )

            await asyncio.sleep(30)  # Check every 30 seconds

    async def generate_performance_report(self):
        """Generate comprehensive performance report"""
        report = {
            "workflow_performance": {
                "total_workflows": len(self.agent.workflow_history),
                "average_execution_time": self.calculate_average_execution_time(),
                "success_rate": self.calculate_success_rate(),
                "most_used_templates": self.get_most_used_templates()
            },
            "agent_performance": {
                "average_response_time": await self.get_average_agent_response_time(),
                "error_rates": await self.get_agent_error_rates(),
                "circuit_breaker_status": await self.get_circuit_breaker_status()
            },
            "system_health": {
                "memory_usage": self.get_memory_usage(),
                "cpu_usage": self.get_cpu_usage(),
                "active_connections": self.get_active_connections()
            },
            "recommendations": self.generate_recommendations()
        }

        return report

    def calculate_average_execution_time(self):
        """Calculate average workflow execution time"""
        completed_workflows = [
            w for w in self.agent.workflow_history
            if w.total_execution_time
        ]

        if not completed_workflows:
            return 0

        total_time = sum(w.total_execution_time for w in completed_workflows)
        return total_time / len(completed_workflows)

    def calculate_success_rate(self):
        """Calculate workflow success rate"""
        if not self.agent.workflow_history:
            return 0

        successful = len([
            w for w in self.agent.workflow_history
            if w.status == WorkflowStatus.COMPLETED
        ])

        return successful / len(self.agent.workflow_history)

    def get_most_used_templates(self):
        """Get most used workflow templates"""
        template_usage = defaultdict(int)

        for workflow in self.agent.workflow_history:
            template_usage[workflow.workflow_type.value] += 1

        return dict(sorted(template_usage.items(), key=lambda x: x[1], reverse=True))

    async def get_average_agent_response_time(self):
        """Get average agent response time"""
        # This would collect metrics from the communication manager
        return 2.5  # Mock value

    async def get_agent_error_rates(self):
        """Get agent error rates"""
        # This would collect error metrics from the communication manager
        return {
            "item_parser": 0.02,
            "catalog_matching": 0.05,
            "price_availability": 0.03,
            "routing_cost": 0.01,
            "multi_store_optimization": 0.08,
            "store_integration": 0.04
        }

    async def get_circuit_breaker_status(self):
        """Get circuit breaker status for all agents"""
        # This would check circuit breaker status for each agent
        return {
            "item_parser": "closed",
            "catalog_matching": "closed",
            "price_availability": "half_open",
            "routing_cost": "closed",
            "multi_store_optimization": "closed",
            "store_integration": "closed"
        }

    def get_memory_usage(self):
        """Get current memory usage"""
        import psutil
        return psutil.virtual_memory().percent

    def get_cpu_usage(self):
        """Get current CPU usage"""
        import psutil
        return psutil.cpu_percent(interval=1)

    def get_active_connections(self):
        """Get active connections count"""
        # This would track active HTTP connections
        return 15  # Mock value

    def generate_recommendations(self):
        """Generate performance recommendations"""
        recommendations = []

        # Analyze performance metrics and generate recommendations
        success_rate = self.calculate_success_rate()
        if success_rate < 0.95:
            recommendations.append("Consider increasing retry counts for failed workflows")

        avg_time = self.calculate_average_execution_time()
        if avg_time > 300:
            recommendations.append("Consider optimizing workflow steps to reduce execution time")

        return recommendations
```

## 🔍 Troubleshooting

### Common Issues

**Workflow Execution Problems**
```python
# Diagnose workflow execution issues
async def diagnose_workflow_issues(workflow_id):
    """Diagnose workflow execution problems"""

    # Check workflow status
    status_result = await agent.get_workflow_status_handler({
        "method": "get_workflow_status",
        "params": {"workflow_id": workflow_id}
    })

    status = status_result["result"]

    if status["status"] == "failed":
        print("Workflow failed - checking step details...")

        for step in status["step_details"]:
            if step["status"] == "failed":
                print(f"Failed step: {step['step_id']}")
                print(f"Error: {step.get('error', 'Unknown error')}")

                # Check agent health
                agent_role = step["agent_role"]
                health = await agent.communication_manager.health_check_all_agents()
                if not health.get(agent_role):
                    print(f"Agent {agent_role} is unhealthy")

    elif status["status"] == "running":
        elapsed = datetime.utcnow() - datetime.fromisoformat(status["created_at"])
        if elapsed.total_seconds() > status.get("estimated_completion", 300) * 2:
            print("Workflow seems stuck - consider cancellation")

    elif status["status"] == "timeout":
        print("Workflow timed out - consider increasing timeout or optimizing steps")

    return status
```

**Agent Communication Issues**
```python
# Diagnose agent communication problems
async def diagnose_agent_communication():
    """Diagnose agent communication issues"""

    # Check agent health
    health_status = await agent.communication_manager.health_check_all_agents()

    for agent_role, healthy in health_status.items():
        if not healthy:
            print(f"❌ Agent {agent_role} is unhealthy")

            # Check endpoint configuration
            if agent_role in agent.agent_endpoints:
                endpoint = agent.agent_endpoints[agent_role]
                print(f"   Endpoint: {endpoint.endpoint_url}")

                # Try manual health check
                try:
                    async with agent.communication_manager.session.get(
                        endpoint.endpoint_url + "/health"
                    ) as response:
                        print(f"   Health check response: {response.status}")
                except Exception as e:
                    print(f"   Health check failed: {e}")
        else:
            print(f"✅ Agent {agent_role} is healthy")

    return health_status
```

**Performance Issues**
```python
# Diagnose performance problems
async def diagnose_performance_issues():
    """Diagnose performance issues"""

    # Check active workflow count
    active_count = len(agent.active_workflows)
    if active_count > agent.workflow.max_concurrent_workflows * 0.8:
        print(f"⚠️ High active workflow count: {active_count}")

    # Check agent response times
    metrics = await agent.communication_manager.get_agent_metrics()

    for agent_role, agent_metrics in metrics.items():
        if "average_response_time" in agent_metrics:
            response_time = agent_metrics["average_response_time"]
            if response_time > 5.0:
                print(f"⚠️ Slow response from {agent_role}: {response_time:.2f}s")

    # Check system resources
    import psutil
    memory = psutil.virtual_memory()
    cpu = psutil.cpu_percent()

    if memory.percent > 90:
        print(f"⚠️ High memory usage: {memory.percent}%")

    if cpu > 90:
        print(f"⚠️ High CPU usage: {cpu}%")

    return {
        "active_workflows": active_count,
        "memory_usage": memory.percent,
        "cpu_usage": cpu,
        "agent_metrics": metrics
    }
```

### Logging and Debugging

```python
# Enable comprehensive logging for debugging
import logging

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('orchestration_debug.log'),
        logging.StreamHandler()
    ]
)

# Set log levels for different components
agent.logger.setLevel(logging.DEBUG)
agent.communication_manager.logger.setLevel(logging.DEBUG)
agent.workflow_engine.logger.setLevel(logging.DEBUG)

# Enable MCP message tracing
agent.trace_all_messages = True
agent.log_message_content = True

# Enable performance timing
agent.enable_performance_logging = True
agent.log_execution_times = True

# Enable error stack traces
agent.log_error_stack_traces = True

# Custom debug logging
class DebugLogger:
    def __init__(self, agent):
        self.agent = agent

    async def log_workflow_execution(self, workflow):
        """Log detailed workflow execution"""
        print(f"=== WORKFLOW EXECUTION: {workflow.workflow_id} ===")
        print(f"Type: {workflow.workflow_type.value}")
        print(f"Status: {workflow.status.value}")
        print(f"Created: {workflow.created_at}")
        print(f"Steps: {len(workflow.steps)}")

        for step in workflow.steps:
            print(f"\nStep: {step.step_id}")
            print(f"  Agent: {step.agent_role.value}")
            print(f"  Method: {step.method}")
            print(f"  Status: {step.status.value}")
            if step.execution_time:
                print(f"  Execution Time: {step.execution_time:.2f}s")
            if step.error:
                print(f"  Error: {step.error}")

        if workflow.final_result:
            print(f"\nFinal Result: {json.dumps(workflow.final_result, indent=2)}")

# Usage
debug_logger = DebugLogger(agent)
# Call debug_logger.log_workflow_execution(workflow) when needed
```

### Health Checks and Recovery

```python
# Comprehensive health check and recovery system
class HealthCheckAndRecovery:

    def __init__(self, agent):
        self.agent = agent
        self.last_health_check = None
        self.health_check_interval = 60  # seconds

    async def run_comprehensive_health_check(self):
        """Run comprehensive health check"""
        print("Running comprehensive health check...")

        health_status = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": "healthy",
            "components": {}
        }

        # Check agent endpoints
        agent_health = await self.agent.communication_manager.health_check_all_agents()
        health_status["components"]["agent_endpoints"] = agent_health

        # Check active workflows
        active_workflows = len(self.agent.active_workflows)
        health_status["components"]["active_workflows"] = {
            "count": active_workflows,
            "status": "healthy" if active_workflows <= self.agent.workflow.max_concurrent_workflows else "warning"
        }

        # Check system resources
        import psutil
        memory = psutil.virtual_memory()
        cpu = psutil.cpu_percent()

        health_status["components"]["system_resources"] = {
            "memory_usage": memory.percent,
            "cpu_usage": cpu,
            "status": "healthy" if memory.percent < 90 and cpu < 90 else "warning"
        }

        # Check workflow success rate
        recent_workflows = [
            w for w in self.agent.workflow_history[-100:]  # Last 100 workflows
        ]

        if recent_workflows:
            successful = len([w for w in recent_workflows if w.status == WorkflowStatus.COMPLETED])
            success_rate = successful / len(recent_workflows)
            health_status["components"]["workflow_success_rate"] = {
                "rate": success_rate,
                "status": "healthy" if success_rate > 0.9 else "warning"
            }

        # Overall status
        component_statuses = [comp["status"] for comp in health_status["components"].values()]
        if "unhealthy" in component_statuses:
            health_status["overall_status"] = "unhealthy"
        elif "warning" in component_statuses:
            health_status["overall_status"] = "warning"

        self.last_health_check = health_status
        return health_status

    async def perform_automatic_recovery(self):
        """Perform automatic recovery actions"""
        print("Performing automatic recovery...")

        recovery_actions = []

        # Check for stuck workflows
        stuck_workflows = []
        for workflow_id, workflow in self.agent.active_workflows.items():
            if workflow.started_at:
                elapsed = datetime.utcnow() - workflow.started_at
                if elapsed.total_seconds() > workflow.timeout_seconds * 1.5:
                    stuck_workflows.append(workflow_id)

        # Cancel stuck workflows
        for workflow_id in stuck_workflows:
            await self.agent.cancel_workflow_handler({
                "method": "cancel_workflow",
                "params": {"workflow_id": workflow_id}
            })
            recovery_actions.append(f"Cancelled stuck workflow: {workflow_id}")

        # Check for unhealthy agents and attempt recovery
        agent_health = await self.agent.communication_manager.health_check_all_agents()

        for agent_role, healthy in agent_health.items():
            if not healthy:
                # Attempt to reset circuit breaker
                if hasattr(self.agent.communication_manager, 'reset_circuit_breaker'):
                    await self.agent.communication_manager.reset_circuit_breaker(agent_role)
                    recovery_actions.append(f"Reset circuit breaker for {agent_role}")

        # Clean up old workflow history
        if len(self.agent.workflow_history) > 1000:
            self.agent.workflow_history = self.agent.workflow_history[-1000:]
            recovery_actions.append("Cleaned up old workflow history")

        return recovery_actions

    async def continuous_health_monitoring(self):
        """Run continuous health monitoring and recovery"""
        while True:
            try:
                # Run health check
                health_status = await self.run_comprehensive_health_check()

                # Log status
                if health_status["overall_status"] != "healthy":
                    print(f"Health check warning: {health_status['overall_status']}")

                    # Perform recovery actions
                    recovery_actions = await self.perform_automatic_recovery()
                    if recovery_actions:
                        print("Recovery actions performed:")
                        for action in recovery_actions:
                            print(f"  • {action}")

                # Wait for next health check
                await asyncio.sleep(self.health_check_interval)

            except Exception as e:
                print(f"Health check failed: {e}")
                await asyncio.sleep(self.health_check_interval)

# Usage
health_monitor = HealthCheckAndRecovery(agent)
# Start continuous monitoring
# asyncio.create_task(health_monitor.continuous_health_monitoring())
```

## 📈 Metrics and Monitoring

### Key Metrics

The Orchestration Agent tracks comprehensive metrics:

- **Workflow Metrics**: Success rates, execution times, failure reasons, template usage
- **Agent Communication**: Response times, error rates, circuit breaker status, health checks
- **Performance Metrics**: Memory usage, CPU usage, active connections, throughput
- **Business Metrics**: User satisfaction, cost savings, time efficiency, feature usage
- **Error Metrics**: Error rates by component, recovery success rates, timeout rates

### CloudWatch Integration

```python
# CloudWatch metrics configuration
metrics_config = {
    "namespace": "GroceryOptima/Orchestration",
    "metrics": [
        {
            "name": "WorkflowSuccessRate",
            "unit": "Percent",
            "dimensions": {"WorkflowType": workflow_type}
        },
        {
            "name": "WorkflowExecutionTime",
            "unit": "Milliseconds",
            "dimensions": {"WorkflowType": workflow_type}
        },
        {
            "name": "AgentResponseTime",
            "unit": "Milliseconds",
            "dimensions": {"AgentRole": agent_role}
        },
        {
            "name": "ActiveWorkflowCount",
            "unit": "Count",
            "dimensions": {}
        },
        {
            "name": "AgentHealthStatus",
            "unit": "Count",
            "dimensions": {"AgentRole": agent_role}
        },
        {
            "name": "MemoryUsage",
            "unit": "Percent",
            "dimensions": {}
        },
        {
            "name": "CPUUsage",
            "unit": "Percent",
            "dimensions": {}
        }
    ]
}
```

### Custom Dashboards

```python
# Create comprehensive monitoring dashboard
dashboard_config = {
    "widgets": [
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/Orchestration", "WorkflowSuccessRate"]],
                "view": "timeSeries",
                "title": "Workflow Success Rate",
                "period": 300
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/Orchestration", "WorkflowExecutionTime"]],
                "view": "timeSeries",
                "title": "Workflow Execution Time",
                "period": 300
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/Orchestration", "ActiveWorkflowCount"]],
                "view": "singleValue",
                "title": "Active Workflows"
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/Orchestration", "AgentHealthStatus"]],
                "view": "timeSeries",
                "title": "Agent Health Status",
                "period": 300
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/Orchestration", "MemoryUsage"], ["GroceryOptima/Orchestration", "CPUUsage"]],
                "view": "timeSeries",
                "title": "System Resources",
                "period": 300
            }
        },
        {
            "type": "log",
            "properties": {
                "logGroupName": "/aws/groceryoptima/orchestration",
                "title": "Error Logs",
                "query": "fields @timestamp, @message | filter @message like /ERROR/ | sort @timestamp desc | limit 20"
            }
        }
    ]
}
```

## 🔄 Integration Patterns

### With Frontend Applications

```python
# Integration with NextJS frontend
class FrontendIntegration:

    def __init__(self, agent):
        self.agent = agent

    async def handle_shopping_request(self, request_data):
        """Handle shopping request from frontend"""

        # Extract user data
        user_id = request_data.get("user_id")
        shopping_list = request_data.get("shopping_list", [])
        user_location = request_data.get("user_location", {})
        preferences = request_data.get("preferences", {})

        # Start optimization workflow
        result = await self.agent.optimize_shopping_handler({
            "method": "optimize_shopping",
            "params": {
                "user_id": user_id,
                "shopping_list": shopping_list,
                "user_location": user_location,
                "user_preferences": preferences
            }
        })

        workflow_id = result["result"]["workflow_id"]

        # Return workflow ID for frontend to track progress
        return {
            "workflow_id": workflow_id,
            "status": "started",
            "estimated_completion": result["result"]["estimated_completion"],
            "tracking_url": f"/api/workflows/{workflow_id}/status"
        }

    async def get_workflow_progress(self, workflow_id, user_id):
        """Get workflow progress for frontend polling"""

        status_result = await self.agent.get_workflow_status_handler({
            "method": "get_workflow_status",
            "params": {"workflow_id": workflow_id}
        })

        status = status_result["result"]

        # Enhance status with frontend-friendly data
        progress_data = {
            "workflow_id": workflow_id,
            "status": status["status"],
            "progress": status["progress"],
            "current_step": None,
            "estimated_time_remaining": None,
            "results": None,
            "error": None
        }

        # Find current step
        for step in status["step_details"]:
            if step["status"] == "running":
                progress_data["current_step"] = {
                    "name": step["step_id"],
                    "description": self.get_step_description(step["step_id"])
                }
                break

        # Calculate estimated time remaining
        if status["status"] == "running" and status["estimated_completion"]:
            progress_data["estimated_time_remaining"] = status["estimated_completion"]

        # Include results if completed
        if status["status"] == "completed":
            # In a real implementation, you'd fetch the actual results
            progress_data["results"] = {
                "optimized_plan": "Generated shopping plan",
                "savings": "$15.50",
                "time_saved": "25 minutes",
                "stores": ["Walmart", "Target"]
            }

        # Include error if failed
        if status["status"] == "failed":
            progress_data["error"] = "Workflow failed - please try again"

        return progress_data

    def get_step_description(self, step_id):
        """Get user-friendly step description"""
        descriptions = {
            "parse_items": "Understanding your shopping list",
            "match_products": "Finding the best products for you",
            "get_prices": "Checking current prices and availability",
            "optimize_shopping": "Creating your optimized shopping plan"
        }
        return descriptions.get(step_id, step_id.replace("_", " ").title())

# Usage in API route
frontend_integration = FrontendIntegration(agent)

# POST /api/optimize-shopping
async def optimize_shopping_api(request):
    data = await request.json()
    result = await frontend_integration.handle_shopping_request(data)
    return {"data": result}

# GET /api/workflows/{workflow_id}/progress
async def get_workflow_progress_api(workflow_id, user_id):
    result = await frontend_integration.get_workflow_progress(workflow_id, user_id)
    return {"data": result}
```

### With Mobile Applications

```python
# Integration with mobile app via WebSocket
class MobileAppIntegration:

    def __init__(self, agent):
        self.agent = agent
        self.active_connections = {}

    async def handle_websocket_connection(self, websocket, user_id):
        """Handle WebSocket connection from mobile app"""

        # Store connection
        self.active_connections[user_id] = websocket

        try:
            while True:
                # Receive message from mobile app
                message = await websocket.receive_text()
                data = json.loads(message)

                if data.get("action") == "optimize_shopping":
                    # Start optimization workflow
                    result = await self.agent.optimize_shopping_handler({
                        "method": "optimize_shopping",
                        "params": data.get("params", {})
                    })

                    workflow_id = result["result"]["workflow_id"]

                    # Send initial response
                    await websocket.send_text(json.dumps({
                        "type": "workflow_started",
                        "workflow_id": workflow_id,
                        "estimated_completion": result["result"]["estimated_completion"]
                    }))

                    # Start monitoring workflow and sending updates
                    asyncio.create_task(
                        self.monitor_workflow_for_mobile(workflow_id, websocket, user_id)
                    )

                elif data.get("action") == "cancel_workflow":
                    # Cancel workflow
                    workflow_id = data.get("workflow_id")
                    await self.agent.cancel_workflow_handler({
                        "method": "cancel_workflow",
                        "params": {"workflow_id": workflow_id}
                    })

                    await websocket.send_text(json.dumps({
                        "type": "workflow_cancelled",
                        "workflow_id": workflow_id
                    }))

        except Exception as e:
            print(f"WebSocket error for user {user_id}: {e}")
        finally:
            # Clean up connection
            if user_id in self.active_connections:
                del self.active_connections[user_id]

    async def monitor_workflow_for_mobile(self, workflow_id, websocket, user_id):
        """Monitor workflow and send updates to mobile app"""

        while True:
            try:
                # Get workflow status
                status_result = await self.agent.get_workflow_status_handler({
                    "method": "get_workflow_status",
                    "params": {"workflow_id": workflow_id}
                })

                status = status_result["result"]

                # Send progress update
                await websocket.send_text(json.dumps({
                    "type": "workflow_progress",
                    "workflow_id": workflow_id,
                    "status": status["status"],
                    "progress": status["progress"],
                    "current_step": self.get_current_step_name(status["step_details"]),
                    "estimated_time_remaining": status.get("estimated_completion")
                }))

                # Check if workflow is complete
                if status["status"] in ["completed", "failed", "cancelled"]:
                    # Send final result
                    final_update = {
                        "type": "workflow_completed",
                        "workflow_id": workflow_id,
                        "status": status["status"],
                        "final_result": None,
                        "error": None
                    }

                    if status["status"] == "completed":
                        # Include final results
                        final_update["final_result"] = {
                            "optimized_plan": "Your shopping plan is ready!",
                            "savings": "$15.50",
                            "time_saved": "25 minutes"
                        }
                    elif status["status"] == "failed":
                        final_update["error"] = "Shopping optimization failed"

                    await websocket.send_text(json.dumps(final_update))
                    break

                # Wait before next update
                await asyncio.sleep(2)  # Update every 2 seconds for mobile

            except Exception as e:
                print(f"Error monitoring workflow {workflow_id}: {e}")
                break

    def get_current_step_name(self, step_details):
        """Get current step name for mobile display"""
        for step in step_details:
            if step["status"] == "running":
                return step["step_id"].replace("_", " ").title()
        return None

# Usage
mobile_integration = MobileAppIntegration(agent)

# WebSocket endpoint: /api/mobile/ws
async def mobile_websocket_endpoint(websocket, user_id):
    await mobile_integration.handle_websocket_connection(websocket, user_id)
```

### With Voice Assistants

```python
# Integration with voice assistants (Alexa, Google Assistant)
class VoiceAssistantIntegration:

    def __init__(self, agent):
        self.agent = agent

    async def handle_voice_command(self, command_text, user_id, location):
        """Handle voice command from assistant"""

        # Parse voice command
        parsed_command = await self.parse_voice_command(command_text)

        if parsed_command["intent"] == "optimize_shopping":
            # Extract shopping items from voice command
            shopping_items = parsed_command.get("shopping_items", [])

            # Start optimization workflow
            result = await self.agent.optimize_shopping_handler({
                "method": "optimize_shopping",
                "params": {
                    "user_id": user_id,
                    "shopping_list": shopping_items,
                    "user_location": location,
                    "voice_optimized": True  # Flag for voice-optimized responses
                }
            })

            workflow_id = result["result"]["workflow_id"]

            # Return voice-friendly response
            return {
                "response_type": "voice",
                "speech": "I'm optimizing your shopping trip now. This will take about 2 minutes.",
                "display_text": "Optimizing shopping trip...",
                "workflow_id": workflow_id,
                "follow_up_url": f"/api/voice/workflows/{workflow_id}/status"
            }

        elif parsed_command["intent"] == "check_workflow_status":
            # Check workflow status for voice response
            workflow_id = parsed_command.get("workflow_id")
            status_result = await self.agent.get_workflow_status_handler({
                "method": "get_workflow_status",
                "params": {"workflow_id": workflow_id}
            })

            status = status_result["result"]

            if status["status"] == "completed":
                return {
                    "response_type": "voice",
                    "speech": "Your shopping optimization is complete! I've found ways to save you time and money.",
                    "display_text": "Shopping optimization complete!"
                }
            elif status["status"] == "running":
                return {
                    "response_type": "voice",
                    "speech": f"Your shopping optimization is {status['progress']:.0f}% complete.",
                    "display_text": f"Optimization {status['progress']:.0f}% complete"
                }
            else:
                return {
                    "response_type": "voice",
                    "speech": "I'm still working on your shopping optimization. Please check back in a moment.",
                    "display_text": "Still working..."
                }

    async def parse_voice_command(self, command_text):
        """Parse voice command text"""
        # This would use NLP to parse voice commands
        # For now, simple keyword matching

        command_lower = command_text.lower()

        if "optimize" in command_lower and "shopping" in command_lower:
            # Extract shopping items (simplified)
            items = []

            # Look for common grocery items in the command
            common_items = ["milk", "bread", "eggs", "cheese", "apples", "bananas"]
            for item in common_items:
                if item in command_lower:
                    items.append(item)

            return {
                "intent": "optimize_shopping",
                "shopping_items": items,
                "confidence": 0.85
            }

        elif "status" in command_lower or "how" in command_lower:
            return {
                "intent": "check_workflow_status",
                "confidence": 0.75
            }

        return {
            "intent": "unknown",
            "confidence": 0.0
        }

    async def get_voice_status_update(self, workflow_id):
        """Get status update formatted for voice response"""

        status_result = await self.agent.get_workflow_status_handler({
            "method": "get_workflow_status",
            "params": {"workflow_id": workflow_id}
        })

        status = status_result["result"]

        if status["status"] == "completed":
            return {
                "speech": "Great news! Your shopping optimization is complete. I've found the best stores and routes for your shopping list.",
                "should_end_session": True
            }
        elif status["status"] == "running":
            progress = status["progress"]
            return {
                "speech": f"Your shopping optimization is {progress:.0f}% complete. I'm working on finding the best deals and routes.",
                "should_end_session": False
            }
        elif status["status"] == "failed":
            return {
                "speech": "I'm sorry, but there was an issue optimizing your shopping trip. Please try again.",
                "should_end_session": True
            }

# Usage
voice_integration = VoiceAssistantIntegration(agent)

# Voice assistant webhook endpoint
async def voice_assistant_webhook(request):
    data = await request.json()

    user_id = data.get("user_id", "voice_user")
    command_text = data.get("command", "")
    location = data.get("location", {})

    result = await voice_integration.handle_voice_command(command_text, user_id, location)

    return {"data": result}
```

## 🤝 Contributing

1. Follow the existing code structure and patterns
2. Add comprehensive tests for new workflow types and agent integrations
3. Implement proper error handling and logging
4. Update documentation for new features and templates
5. Ensure backward compatibility with existing workflows
6. Test performance impact of new features

## 📄 License

This component is part of the GroceryOptima system and follows the same license terms.

## 📞 Support

For support and questions:
- Check the troubleshooting guide
- Review the examples and best practices
- Create an issue with detailed reproduction steps
- Contact the GroceryOptima development team

---

*Orchestration Agent v1.0.0 - The master coordinator for intelligent grocery shopping optimization.*
