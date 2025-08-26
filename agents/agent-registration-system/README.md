# Agent Registration System for GroceryOptima

The Agent Registration System provides a comprehensive solution for managing agent lifecycle, discovery, health monitoring, and load balancing in the GroceryOptima platform. It enables dynamic agent registration, real-time health monitoring, intelligent load balancing, and seamless integration with the MCP protocol.

## 🚀 Features

- **Dynamic Agent Registration**: Register agents with metadata, capabilities, and endpoints
- **Agent Discovery**: Find agents by capabilities, type, tags, or custom filters
- **Health Monitoring**: Real-time health checks with circuit breaker patterns
- **Load Balancing**: Intelligent instance selection based on health, load, and performance
- **Metrics Collection**: Comprehensive performance and usage metrics
- **MCP Integration**: Full Model Context Protocol support for agent communication
- **Database Persistence**: PostgreSQL-backed storage with advanced querying
- **Scalable Architecture**: Handle thousands of agents and instances
- **Error Recovery**: Automatic failover and recovery mechanisms

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Agent Registration](#agent-registration)
- [Agent Discovery](#agent-discovery)
- [Health Monitoring](#health-monitoring)
- [Load Balancing](#load-balancing)
- [MCP Integration](#mcp-integration)
- [Configuration](#configuration)
- [Examples](#examples)
- [Best Practices](#best-practices)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- asyncpg (PostgreSQL async driver)
- aiohttp (for HTTP health checks)
- MCP Framework (already installed)

### Installation

```bash
# Navigate to the Agent Registration System directory
cd agents/agent-registration-system

# Install dependencies
pip install asyncpg aiohttp psycopg2-binary

# For production deployment
pip install gunicorn uvicorn
```

## 🚀 Quick Start

### Basic Agent Registration

```python
from agents.agent_registration_system import AgentRegistry, AgentMetadata, AgentInstance
from agents.mcp_framework import AgentType

# Create registry
registry = AgentRegistry()
await registry.initialize()

# Create agent metadata
metadata = AgentMetadata(
    agent_id="my-agent",
    name="My Agent",
    type=AgentType.SPECIALIZED,
    version="1.0.0",
    description="My custom agent",
    capabilities=["custom_processing", "data_analysis"],
    endpoints={"api": "/api/v1", "health": "/health"},
    configuration={"timeout": 30, "batch_size": 100}
)

# Create agent instance
instance = AgentInstance(
    instance_id="my-agent-001",
    agent_id="my-agent",
    host="localhost",
    port=8080,
    api_key="my_agent_key"
)

# Register agent
success = await registry.register_agent(metadata, instance)
print(f"Registration successful: {success}")
```

### Agent Discovery

```python
# Discover agents by capability
agents = await registry.discover_agents(
    capability_filter=["custom_processing"],
    type_filter=AgentType.SPECIALIZED
)

for agent in agents:
    print(f"Found agent: {agent['metadata']['name']}")
    for instance in agent['instances']:
        print(f"  Instance: {instance['host']}:{instance['port']}")
```

### Health Monitoring

```python
# Perform health check
health_result = await registry.perform_health_check("my-agent-001")

if health_result:
    print(f"Health Status: {health_result.status.value}")
    print(f"Response Time: {health_result.response_time:.3f}s")
```

### MCP Protocol Usage

```python
# Register agent via MCP
message = {
    "method": "register_agent",
    "params": {
        "agent_id": "mcp-agent",
        "name": "MCP Agent",
        "type": "SPECIALIZED",
        "version": "1.0.0",
        "capabilities": ["mcp", "processing"],
        "host": "localhost",
        "port": 8080
    }
}

response = await registry.register_agent_handler(message)
print(f"MCP Response: {response}")
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Agent         │ -> │  Registration    │ -> │   PostgreSQL    │
│   Instances     │    │   System         │    │   Database      │
│                 │    │                  │    │                 │
│ • Metadata      │    │ • Agent Registry │    │ • agents.reg    │
│ • Capabilities  │    │ • Health Monitor │    │ • agents.inst   │
│ • Endpoints     │    │ • Load Balancer  │    │ • agents.health │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Discovery     │    │   MCP Protocol   │    │   Metrics       │
│   Service       │    │   Integration    │    │   Collection    │
│                 │    │                  │    │                 │
│ • Find Agents   │    │ • Message        │    │ • Performance   │
│ • Filter by     │    │   Handlers       │    │   Metrics       │
│   Criteria      │    │ • Request/       │    │ • Health Stats  │
└─────────────────┘    │   Response        │    └─────────────────┘
                       └──────────────────┘
```

### Database Schema

```sql
-- Agent metadata and capabilities
CREATE TABLE agents.registry (
    agent_id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    version VARCHAR(50) NOT NULL,
    description TEXT,
    capabilities JSONB DEFAULT '[]'::jsonb,
    endpoints JSONB DEFAULT '{}'::jsonb,
    configuration JSONB DEFAULT '{}'::jsonb,
    tags TEXT[] DEFAULT ARRAY[]::TEXT[],
    metadata JSONB DEFAULT '{}'::jsonb,
    registered_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    registered_by VARCHAR(255)
);

-- Agent instances and health status
CREATE TABLE agents.instances (
    instance_id VARCHAR(255) PRIMARY KEY,
    agent_id VARCHAR(255) NOT NULL REFERENCES agents.registry(agent_id),
    host VARCHAR(255) NOT NULL,
    port INTEGER NOT NULL,
    status agents.agent_status DEFAULT 'registered',
    health_status agents.health_status DEFAULT 'unknown',
    load_score REAL DEFAULT 0.0,
    protocol VARCHAR(10) DEFAULT 'http',
    api_key VARCHAR(255),
    jwt_token TEXT,
    last_health_check TIMESTAMP WITH TIME ZONE,
    consecutive_failures INTEGER DEFAULT 0,
    total_requests INTEGER DEFAULT 0,
    successful_requests INTEGER DEFAULT 0,
    registered_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Health check history
CREATE TABLE agents.health_checks (
    id SERIAL PRIMARY KEY,
    instance_id VARCHAR(255) NOT NULL,
    agent_id VARCHAR(255) NOT NULL,
    status agents.health_status NOT NULL,
    response_time REAL NOT NULL,
    error_message TEXT,
    details JSONB DEFAULT '{}'::jsonb,
    checked_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Performance metrics
CREATE TABLE agents.metrics (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(255) NOT NULL,
    instance_id VARCHAR(255) NOT NULL,
    metric_name VARCHAR(255) NOT NULL,
    metric_value REAL NOT NULL,
    unit VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    labels JSONB DEFAULT '{}'::jsonb
);
```

## 📝 Agent Registration

### Registering an Agent

```python
# Create comprehensive agent metadata
metadata = AgentMetadata(
    agent_id="item-parser-v2",
    name="Advanced Item Parser",
    type=AgentType.SPECIALIZED,
    version="2.1.0",
    description="Advanced NLP-based grocery list parsing with ML optimization",
    capabilities=[
        "item_parsing", "nlp_processing", "ml_optimization",
        "batch_processing", "real_time_processing"
    ],
    endpoints={
        "api": "/api/v2",
        "health": "/health",
        "metrics": "/metrics",
        "admin": "/admin"
    },
    configuration={
        "timeout": 30,
        "max_batch_size": 1000,
        "model_version": "bert-large-v2",
        "confidence_threshold": 0.85,
        "enable_caching": True,
        "cache_ttl": 3600
    },
    tags=["nlp", "ml", "production", "high_performance"],
    registered_by="system"
)

# Create agent instance with full configuration
instance = AgentInstance(
    instance_id="item-parser-v2-001",
    agent_id="item-parser-v2",
    host="item-parser-cluster-01",
    port=8080,
    status=AgentStatus.ACTIVE,
    health_status=HealthStatus.HEALTHY,
    load_score=0.2,
    protocol="https",
    api_key="item_parser_prod_key_2024",
    jwt_token=None,  # Using API key instead
    total_requests=10000,
    successful_requests=9850
)

# Register the agent
success = await registry.register_agent(metadata, instance)

if success:
    print(f"Agent {metadata.agent_id} registered successfully")
    print(f"Instance {instance.instance_id} is ready for requests")
```

### Batch Registration

```python
# Register multiple agents at once
agents_to_register = [
    ("item-parser", "Item Parser", 8001),
    ("catalog-matching", "Catalog Matching", 8002),
    ("price-availability", "Price & Availability", 8003),
    ("routing-cost", "Routing & Cost", 8004),
    ("multi-store-optimization", "Multi-Store Optimization", 8005),
    ("store-integration", "Store Integration", 8006)
]

for agent_id, name, port in agents_to_register:
    metadata = AgentMetadata(
        agent_id=f"{agent_id}-agent",
        name=f"{name} Agent",
        type=AgentType.SPECIALIZED,
        version="1.0.0",
        description=f"{name} service for grocery optimization",
        capabilities=[agent_id.replace("-", "_")],
        endpoints={"api": "/api/v1", "health": "/health"},
        configuration={"timeout": 30}
    )

    instance = AgentInstance(
        instance_id=f"{agent_id}-001",
        agent_id=f"{agent_id}-agent",
        host="localhost",
        port=port,
        api_key=f"{agent_id}_key_123"
    )

    success = await registry.register_agent(metadata, instance)
    print(f"Registered {agent_id}: {success}")
```

### Agent Unregistration

```python
# Unregister specific instance
success = await registry.unregister_agent("item-parser-agent", "item-parser-001")

# Unregister all instances of an agent
success = await registry.unregister_agent("item-parser-agent")

# Unregister via MCP
message = {
    "method": "unregister_agent",
    "params": {
        "agent_id": "item-parser-agent",
        "instance_id": "item-parser-001"
    }
}

response = await registry.unregister_agent_handler(message)
```

## 🔍 Agent Discovery

### Basic Discovery

```python
# Discover all active agents
all_agents = await registry.discover_agents()
print(f"Total agents: {len(all_agents)}")

# Discover agents by capability
nlp_agents = await registry.discover_agents(
    capability_filter=["nlp_processing", "text_analysis"]
)

# Discover agents by type
specialized_agents = await registry.discover_agents(
    type_filter=AgentType.SPECIALIZED
)

# Discover agents by tags
production_agents = await registry.discover_agents(
    tag_filter=["production", "stable"]
)
```

### Advanced Discovery Queries

```python
# Complex discovery with multiple filters
advanced_query = await registry.discover_agents(
    capability_filter=["item_parsing", "data_processing"],
    type_filter=AgentType.SPECIALIZED,
    tag_filter=["production", "high_performance"],
    include_inactive=False
)

# Discovery with custom criteria
custom_agents = await registry.discover_agents(
    capability_filter=["custom_processing"],
    include_inactive=True  # Include inactive agents for maintenance
)

# Get agent instances directly
instances = await registry.get_agent_instances("item-parser-agent")
for instance in instances:
    print(f"Instance {instance.instance_id}: {instance.base_url}")
```

### Instance Selection

```python
# Get the best instance for load balancing
best_instance = await registry.select_best_instance("item-parser-agent")

if best_instance:
    print(f"Best instance: {best_instance.instance_id}")
    print(f"Health score: {best_instance.health_score:.2f}")
    print(f"Load score: {best_instance.load_score:.2f}")
    print(f"Success rate: {best_instance.success_rate:.1%}")

    # Use the instance
    response = await call_agent_instance(best_instance, "parse_items", data)

# Manual instance selection with custom logic
instances = await registry.get_agent_instances("item-parser-agent")

# Select instance with lowest load and good health
healthy_instances = [
    inst for inst in instances
    if inst.health_status in [HealthStatus.HEALTHY, HealthStatus.DEGRADED]
]

if healthy_instances:
    selected_instance = min(healthy_instances, key=lambda x: x.load_score)
    print(f"Selected instance: {selected_instance.instance_id}")
```

## 💊 Health Monitoring

### Health Check Configuration

```python
# Configure health monitoring
from agents.agent_registration_system.config import HealthMonitoringConfig

health_config = HealthMonitoringConfig(
    enabled=True,
    health_check_interval=30,  # Check every 30 seconds
    health_check_timeout=10.0,
    unhealthy_threshold=3,     # Mark unhealthy after 3 failures
    primary_strategy="http",
    healthy_response_time_threshold=2.0,
    enable_circuit_breaker=True,
    circuit_breaker_failure_threshold=5
)
```

### Performing Health Checks

```python
# Manual health check
health_result = await registry.perform_health_check("item-parser-001")

if health_result:
    print(f"Status: {health_result.status.value}")
    print(f"Response Time: {health_result.response_time:.3f}s")
    print(f"Details: {health_result.details}")

    if health_result.error_message:
        print(f"Error: {health_result.error_message}")

# Check multiple instances
agent_instances = await registry.get_agent_instances("item-parser-agent")

for instance in agent_instances:
    health_result = await registry.perform_health_check(instance.instance_id)
    if health_result:
        print(f"{instance.instance_id}: {health_result.status.value}")
```

### Circuit Breaker Pattern

```python
# Health monitoring with circuit breaker
async def call_with_circuit_breaker(agent_id, method, data):
    """Call agent with circuit breaker protection"""

    # Get healthy instance
    instance = await registry.select_best_instance(agent_id)

    if not instance:
        raise Exception(f"No healthy instances available for {agent_id}")

    # Check circuit breaker status
    if instance.consecutive_failures >= 5:
        raise Exception(f"Circuit breaker open for {instance.instance_id}")

    try:
        # Make the actual call
        response = await call_agent_instance(instance, method, data)

        # Record success
        await registry.record_metric(
            agent_id, instance.instance_id,
            "request_success", 1, "count"
        )

        return response

    except Exception as e:
        # Record failure
        await registry.record_metric(
            agent_id, instance.instance_id,
            "request_failure", 1, "count"
        )

        # Update instance failure count
        async with registry.db.get_connection() as conn:
            await conn.execute("""
                UPDATE agents.instances
                SET consecutive_failures = consecutive_failures + 1,
                    last_updated = NOW()
                WHERE instance_id = $1
            """, instance.instance_id)

        raise e
```

### Continuous Health Monitoring

```python
# Start continuous health monitoring
async def start_health_monitoring():
    """Start continuous health monitoring loop"""

    while True:
        try:
            # Get all active instances
            async with registry.db.get_connection() as conn:
                rows = await conn.fetch("""
                    SELECT instance_id FROM agents.instances
                    WHERE status IN ('registered', 'active')
                """)

                # Perform health checks
                for row in rows:
                    health_result = await registry.perform_health_check(row['instance_id'])

                    if health_result and health_result.status != HealthStatus.HEALTHY:
                        print(f"Instance {row['instance_id']} is unhealthy")

            # Wait for next check cycle
            await asyncio.sleep(30)  # Check every 30 seconds

        except Exception as e:
            print(f"Health monitoring error: {e}")
            await asyncio.sleep(60)

# Start monitoring
asyncio.create_task(start_health_monitoring())
```

## ⚖️ Load Balancing

### Load Balancing Strategies

```python
# Round-robin load balancing
async def round_robin_selection(agent_id):
    """Select instance using round-robin strategy"""

    instances = await registry.get_agent_instances(agent_id)
    healthy_instances = [
        inst for inst in instances
        if inst.health_status == HealthStatus.HEALTHY
    ]

    if not healthy_instances:
        return None

    # Use simple round-robin (in production, use consistent hashing)
    import random
    return random.choice(healthy_instances)

# Health-based load balancing
async def health_based_selection(agent_id):
    """Select instance based on health score"""

    instances = await registry.get_agent_instances(agent_id)

    if not instances:
        return None

    # Calculate health scores
    scored_instances = []
    for instance in instances:
        health_score = instance.health_score
        load_penalty = instance.load_score * 0.5  # Penalize high load
        final_score = health_score - load_penalty
        scored_instances.append((instance, final_score))

    # Return instance with highest score
    return max(scored_instances, key=lambda x: x[1])[0]

# Adaptive load balancing
async def adaptive_selection(agent_id):
    """Adaptive load balancing based on recent performance"""

    instances = await registry.get_agent_instances(agent_id)

    if not instances:
        return None

    # Get recent metrics for each instance
    scored_instances = []
    for instance in instances:
        # Get recent response time metrics
        metrics = await registry.get_metrics(
            agent_id, "response_time",
            start_time=datetime.utcnow() - timedelta(minutes=5)
        )

        if metrics:
            avg_response_time = sum(m.metric_value for m in metrics) / len(metrics)
            # Lower response time = higher score
            score = 1.0 / (1.0 + avg_response_time)  # Normalize to 0-1
        else:
            score = instance.health_score  # Fallback to health score

        scored_instances.append((instance, score))

    return max(scored_instances, key=lambda x: x[1])[0]
```

### Load Balancing Configuration

```python
from agents.agent_registration_system.config import LoadBalancingConfig

lb_config = LoadBalancingConfig(
    enabled=True,
    strategy="health_based",
    health_weight=0.4,
    load_weight=0.3,
    success_rate_weight=0.2,
    response_time_weight=0.1,
    max_instances_per_agent=10,
    enable_failover=True,
    failover_timeout_seconds=5.0
)
```

### Using Load Balancing

```python
# Integrated load balancing with automatic failover
async def call_agent_with_load_balancing(agent_id, method, data):
    """Call agent with load balancing and failover"""

    strategies = [
        registry.select_best_instance,  # Built-in health-based selection
        health_based_selection,
        adaptive_selection,
        round_robin_selection
    ]

    last_exception = None

    for strategy in strategies:
        try:
            instance = await strategy(agent_id)

            if not instance:
                continue

            # Attempt the call
            response = await call_agent_instance(instance, method, data)

            # Record success
            await registry.record_metric(
                agent_id, instance.instance_id,
                "load_balanced_call_success", 1, "count",
                {"strategy": strategy.__name__}
            )

            return response

        except Exception as e:
            last_exception = e

            # Record failure
            await registry.record_metric(
                agent_id, instance.instance_id if instance else "unknown",
                "load_balanced_call_failure", 1, "count",
                {"strategy": strategy.__name__, "error": str(e)}
            )

            continue

    # All strategies failed
    raise Exception(f"All load balancing strategies failed for {agent_id}") from last_exception
```

## 🔄 MCP Integration

### MCP Message Handlers

```python
# Register agent via MCP
register_message = {
    "method": "register_agent",
    "params": {
        "agent_id": "mcp-demo-agent",
        "name": "MCP Demo Agent",
        "type": "SPECIALIZED",
        "version": "1.0.0",
        "description": "Demo agent for MCP integration",
        "capabilities": ["demo", "mcp"],
        "endpoints": {"api": "/api/v1"},
        "host": "localhost",
        "port": 8080,
        "api_key": "demo_key_123"
    }
}

response = await registry.register_agent_handler(register_message)
print(f"Registration: {response['success']}")

# Discover agents via MCP
discover_message = {
    "method": "discover_agents",
    "params": {
        "capability_filter": ["demo"],
        "include_inactive": False
    }
}

response = await registry.discover_agents_handler(discover_message)
print(f"Found {len(response['agents'])} agents")

# Get agent health via MCP
health_message = {
    "method": "get_agent_health",
    "params": {"instance_id": "mcp-demo-agent-001"}
}

response = await registry.get_agent_health_handler(health_message)
if response.get('health_check'):
    health = response['health_check']
    print(f"Health: {health['status']}, Response Time: {health['response_time']:.3f}s")

# Report health status via MCP
report_message = {
    "method": "report_health",
    "params": {
        "instance_id": "mcp-demo-agent-001",
        "status": "healthy",
        "details": {"uptime": "1h 30m", "active_requests": 5}
    }
}

response = await registry.report_health_handler(report_message)
print(f"Health report: {response['success']}")

# Report metrics via MCP
metrics_message = {
    "method": "report_metrics",
    "params": {
        "agent_id": "mcp-demo-agent",
        "instance_id": "mcp-demo-agent-001",
        "metrics": [
            {"name": "requests_per_second", "value": 25.5, "unit": "requests/second"},
            {"name": "memory_usage", "value": 68.2, "unit": "percent"},
            {"name": "cpu_usage", "value": 45.1, "unit": "percent"}
        ]
    }
}

response = await registry.report_metrics_handler(metrics_message)
print(f"Metrics report: {response['success']}")
```

### MCP Protocol Implementation

```python
# Full MCP protocol integration
class MCPAgentRegistrationClient:
    """MCP client for agent registration system"""

    def __init__(self, registry_endpoint):
        self.registry_endpoint = registry_endpoint
        self.session = None

    async def initialize(self):
        """Initialize MCP client"""
        self.session = aiohttp.ClientSession()

    async def send_mcp_message(self, message):
        """Send MCP message to registry"""
        async with self.session.post(
            f"{self.registry_endpoint}/mcp",
            json=message
        ) as response:
            return await response.json()

    async def register_agent(self, agent_data):
        """Register agent via MCP"""
        message = {
            "method": "register_agent",
            "params": agent_data
        }

        response = await self.send_mcp_message(message)
        return response

    async def discover_agents(self, filters=None):
        """Discover agents via MCP"""
        message = {
            "method": "discover_agents",
            "params": filters or {}
        }

        response = await self.send_mcp_message(message)
        return response.get('agents', [])

    async def get_health_status(self, instance_id):
        """Get health status via MCP"""
        message = {
            "method": "get_agent_health",
            "params": {"instance_id": instance_id}
        }

        response = await self.send_mcp_message(message)
        return response.get('health_check')

    async def close(self):
        """Close MCP client"""
        if self.session:
            await self.session.close()

# Usage
mcp_client = MCPAgentRegistrationClient("http://localhost:8080")
await mcp_client.initialize()

# Register agent
response = await mcp_client.register_agent({
    "agent_id": "mcp-client-agent",
    "name": "MCP Client Agent",
    "type": "SPECIALIZED",
    "version": "1.0.0",
    "capabilities": ["mcp_client"],
    "host": "localhost",
    "port": 8081
})

print(f"Agent registered: {response['success']}")

await mcp_client.close()
```

## ⚙️ Configuration

### Environment Variables

```bash
# Database Configuration
export AGENT_REG_DB_HOST="localhost"
export AGENT_REG_DB_PORT="5432"
export AGENT_REG_DB_NAME="groceryoptima"
export AGENT_REG_DB_USER="groceryoptima_user"
export AGENT_REG_DB_PASSWORD="secure_password"

# Health Monitoring
export AGENT_REG_HEALTH_ENABLED="true"
export AGENT_REG_HEALTH_INTERVAL="30"
export AGENT_REG_HEALTH_TIMEOUT="10.0"

# Load Balancing
export AGENT_REG_LOAD_BALANCING_ENABLED="true"
export AGENT_REG_LOAD_BALANCING_STRATEGY="health_based"

# Cache Configuration
export AGENT_REG_CACHE_ENABLED="true"
export AGENT_REG_CACHE_TTL="300"

# Security
export AGENT_REG_SECURITY_ENABLED="true"
export AGENT_REG_JWT_SECRET="your_jwt_secret"
export AGENT_REG_ENCRYPTION_KEY="your_encryption_key"

# Metrics
export AGENT_REG_METRICS_ENABLED="true"

# Notifications
export AGENT_REG_NOTIFICATIONS_ENABLED="true"
export AGENT_REG_NOTIFICATION_EMAIL="admin@groceryoptima.com"
```

### Configuration File

```python
from agents.agent_registration_system.config import AgentRegistrationConfig

config = AgentRegistrationConfig(
    # Database configuration
    database=DatabaseConfig(
        db_host="prod-db-cluster",
        db_port=5432,
        db_name="groceryoptima_prod",
        db_user="groceryoptima_prod",
        db_password="secure_password",
        pool_max_size=50,
        command_timeout=30.0
    ),

    # Health monitoring
    health_monitoring=HealthMonitoringConfig(
        enabled=True,
        health_check_interval=30,
        health_check_timeout=10.0,
        unhealthy_threshold=3,
        enable_circuit_breaker=True,
        circuit_breaker_failure_threshold=5
    ),

    # Load balancing
    load_balancing=LoadBalancingConfig(
        enabled=True,
        strategy="health_based",
        health_weight=0.4,
        load_weight=0.3,
        success_rate_weight=0.2,
        response_time_weight=0.1
    ),

    # Cache configuration
    cache=CacheConfig(
        enabled=True,
        strategy="memory",
        memory_cache_size=10000,
        memory_cache_ttl_seconds=300
    ),

    # Security
    security=SecurityConfig(
        enable_authentication=True,
        enable_api_keys=True,
        enable_jwt_tokens=True,
        jwt_secret_key="your_jwt_secret",
        enable_encryption=True,
        enable_audit_logging=True
    ),

    # Metrics
    metrics=MetricsConfig(
        enabled=True,
        collection_interval_seconds=60,
        enable_alerting=True,
        alert_on_unhealthy_agents=True
    ),

    # Feature flags
    features={
        'agent_discovery': True,
        'health_monitoring': True,
        'load_balancing': True,
        'metrics_collection': True,
        'cache_management': True,
        'security_features': True,
        'notification_system': True
    }
)
```

## 💡 Examples

### Complete Agent Registration Workflow

```python
async def complete_agent_registration_workflow():
    """Complete workflow for registering and managing an agent"""

    registry = AgentRegistry()
    await registry.initialize()

    try:
        # Step 1: Register agent with comprehensive metadata
        metadata = AgentMetadata(
            agent_id="complete-example-agent",
            name="Complete Example Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="Complete example of agent registration",
            capabilities=[
                "example_processing", "data_transformation",
                "real_time_processing", "batch_processing"
            ],
            endpoints={
                "api": "/api/v1",
                "health": "/health",
                "metrics": "/metrics",
                "admin": "/admin"
            },
            configuration={
                "timeout": 30,
                "max_batch_size": 1000,
                "enable_caching": True,
                "cache_ttl": 3600,
                "rate_limit": 100
            },
            tags=["example", "production", "high_performance"],
            registered_by="automation_system"
        )

        instance = AgentInstance(
            instance_id="complete-example-001",
            agent_id="complete-example-agent",
            host="example-host-01",
            port=8080,
            protocol="https",
            api_key="complete_example_key_2024",
            status=AgentStatus.ACTIVE
        )

        # Register the agent
        success = await registry.register_agent(metadata, instance)
        print(f"Agent registration: {success}")

        # Step 2: Verify registration by discovery
        agents = await registry.discover_agents(
            capability_filter=["example_processing"]
        )
        print(f"Found {len(agents)} agents with example_processing capability")

        # Step 3: Perform health check
        health_result = await registry.perform_health_check("complete-example-001")
        if health_result:
            print(f"Health check: {health_result.status.value}")
            print(f"Response time: {health_result.response_time:.3f}s")

        # Step 4: Record some metrics
        await registry.record_metric(
            "complete-example-agent", "complete-example-001",
            "requests_per_second", 25.5, "requests/second",
            {"endpoint": "/api/v1/process"}
        )

        await registry.record_metric(
            "complete-example-agent", "complete-example-001",
            "memory_usage", 68.2, "percent",
            {"type": "heap"}
        )

        # Step 5: Get agent instances
        instances = await registry.get_agent_instances("complete-example-agent")
        print(f"Agent has {len(instances)} instances")

        # Step 6: Select best instance
        best_instance = await registry.select_best_instance("complete-example-agent")
        if best_instance:
            print(f"Best instance: {best_instance.instance_id}")
            print(f"Base URL: {best_instance.base_url}")

        # Step 7: Demonstrate MCP integration
        mcp_response = await registry.register_agent_handler({
            "method": "register_agent",
            "params": {
                "agent_id": "mcp-example-agent",
                "name": "MCP Example Agent",
                "type": "SPECIALIZED",
                "version": "1.0.0",
                "capabilities": ["mcp_example"],
                "host": "localhost",
                "port": 8081
            }
        })

        print(f"MCP registration: {mcp_response['success']}")

        # Step 8: Clean up
        await registry.unregister_agent("complete-example-agent")
        await registry.unregister_agent("mcp-example-agent")

        print("Agent registration workflow completed successfully!")

    finally:
        await registry.close()
```

### Production-Ready Agent Management

```python
async def production_agent_management():
    """Production-ready agent management with monitoring and scaling"""

    registry = AgentRegistry()
    await registry.initialize()

    try:
        # Register production agent fleet
        production_agents = [
            {
                "id": "item-parser-prod",
                "name": "Item Parser Production",
                "port": 8001,
                "capabilities": ["item_parsing", "production"],
                "tags": ["production", "critical"]
            },
            {
                "id": "catalog-matching-prod",
                "name": "Catalog Matching Production",
                "port": 8002,
                "capabilities": ["catalog_matching", "production"],
                "tags": ["production", "critical"]
            },
            {
                "id": "price-availability-prod",
                "name": "Price & Availability Production",
                "port": 8003,
                "capabilities": ["price_availability", "production"],
                "tags": ["production", "high_traffic"]
            }
        ]

        for agent_config in production_agents:
            # Create metadata
            metadata = AgentMetadata(
                agent_id=f"{agent_config['id']}-agent",
                name=agent_config['name'],
                type=AgentType.SPECIALIZED,
                version="1.0.0",
                description=f"Production {agent_config['name']} agent",
                capabilities=agent_config['capabilities'],
                endpoints={"api": "/api/v1", "health": "/health", "metrics": "/metrics"},
                configuration={
                    "timeout": 30,
                    "max_connections": 1000,
                    "enable_caching": True,
                    "cache_ttl": 3600
                },
                tags=agent_config['tags'],
                registered_by="production_system"
            )

            # Create instance
            instance = AgentInstance(
                instance_id=f"{agent_config['id']}-001",
                agent_id=f"{agent_config['id']}-agent",
                host="prod-agent-cluster",
                port=agent_config['port'],
                protocol="https",
                api_key=f"{agent_config['id']}_prod_key",
                status=AgentStatus.ACTIVE
            )

            # Register agent
            success = await registry.register_agent(metadata, instance)
            print(f"Registered {agent_config['id']}: {success}")

        # Set up continuous monitoring
        async def monitor_production_agents():
            while True:
                try:
                    # Check health of all production agents
                    for agent_config in production_agents:
                        agent_id = f"{agent_config['id']}-agent"
                        instances = await registry.get_agent_instances(agent_id)

                        for instance in instances:
                            health_result = await registry.perform_health_check(instance.instance_id)

                            if health_result and health_result.status != HealthStatus.HEALTHY:
                                print(f"⚠️  {instance.instance_id} is {health_result.status.value}")

                                # Record health metric
                                await registry.record_metric(
                                    agent_id, instance.instance_id,
                                    "health_check_failure", 1, "count"
                                )

                    # Monitor load balancing
                    for agent_config in production_agents:
                        agent_id = f"{agent_config['id']}-agent"
                        best_instance = await registry.select_best_instance(agent_id)

                        if best_instance:
                            await registry.record_metric(
                                agent_id, best_instance.instance_id,
                                "load_score", best_instance.load_score, "ratio"
                            )

                    await asyncio.sleep(30)  # Check every 30 seconds

                except Exception as e:
                    print(f"Monitoring error: {e}")
                    await asyncio.sleep(60)

        # Start monitoring
        monitoring_task = asyncio.create_task(monitor_production_agents())

        # Let monitoring run for a while
        await asyncio.sleep(120)  # Monitor for 2 minutes

        # Stop monitoring
        monitoring_task.cancel()
        try:
            await monitoring_task
        except asyncio.CancelledError:
            pass

        print("Production agent management completed!")

    finally:
        await registry.close()
```

### Load Balancing Demonstration

```python
async def load_balancing_demonstration():
    """Demonstrate various load balancing strategies"""

    registry = AgentRegistry()
    await registry.initialize()

    try:
        # Register multiple instances of the same agent
        agent_id = "load-balance-demo-agent"

        for i in range(5):
            metadata = AgentMetadata(
                agent_id=agent_id,
                name=f"Load Balance Demo Agent {i}",
                type=AgentType.SPECIALIZED,
                version="1.0.0",
                description=f"Instance {i} of load balancing demo",
                capabilities=["load_balancing_demo"],
                endpoints={"api": "/api/v1"},
                configuration={"instance_id": i}
            )

            instance = AgentInstance(
                instance_id=f"demo-instance-{i:02d}",
                agent_id=agent_id,
                host="demo-host",
                port=8080 + i,
                load_score=i * 0.2,  # Different load scores
                total_requests=1000 + i * 100,
                successful_requests=950 + i * 90  # Different success rates
            )

            # Set different health statuses
            if i == 0:
                instance.health_status = HealthStatus.HEALTHY
            elif i == 1:
                instance.health_status = HealthStatus.DEGRADED
            else:
                instance.health_status = HealthStatus.HEALTHY

            await registry.register_agent(metadata, instance)

        # Demonstrate load balancing strategies
        strategies = {
            "Built-in": registry.select_best_instance,
            "Round Robin": lambda aid: round_robin_selection(aid, registry),
            "Health Based": lambda aid: health_based_selection(aid, registry),
            "Adaptive": lambda aid: adaptive_selection(aid, registry)
        }

        print("Load Balancing Strategy Demonstration:")
        print("=" * 50)

        for strategy_name, strategy_func in strategies.items():
            print(f"\n{strategy_name} Strategy:")

            # Run multiple selections to show distribution
            selections = {}
            for _ in range(20):
                instance = await strategy_func(agent_id)
                if instance:
                    selections[instance.instance_id] = selections.get(instance.instance_id, 0) + 1

            for instance_id, count in sorted(selections.items()):
                instances = await registry.get_agent_instances(agent_id)
                instance = next(inst for inst in instances if inst.instance_id == instance_id)
                print(f"  {instance_id}: {count} selections "
                      f"(Load: {instance.load_score:.1f}, "
                      f"Health: {instance.health_status.value})")

        # Demonstrate instance metrics
        print("
Instance Metrics:")
        instances = await registry.get_agent_instances(agent_id)
        for instance in instances:
            print(f"  {instance.instance_id}:")
            print(f"    Load Score: {instance.load_score:.2f}")
            print(f"    Health Score: {instance.health_score:.2f}")
            print(f"    Success Rate: {instance.success_rate:.1%}")
            print(f"    Base URL: {instance.base_url}")

        print("\nLoad balancing demonstration completed!")

    finally:
        await registry.close()

# Helper functions for demonstration
async def round_robin_selection(agent_id, registry):
    """Simple round-robin selection"""
    instances = await registry.get_agent_instances(agent_id)
    healthy_instances = [
        inst for inst in instances
        if inst.health_status in [HealthStatus.HEALTHY, HealthStatus.DEGRADED]
    ]

    if not healthy_instances:
        return None

    import random
    return random.choice(healthy_instances)

async def health_based_selection(agent_id, registry):
    """Health-based selection"""
    instances = await registry.get_agent_instances(agent_id)

    if not instances:
        return None

    # Score based on health and load
    scored_instances = []
    for instance in instances:
        health_score = instance.health_score
        load_penalty = instance.load_score * 0.3
        final_score = health_score - load_penalty
        scored_instances.append((instance, final_score))

    return max(scored_instances, key=lambda x: x[1])[0]

async def adaptive_selection(agent_id, registry):
    """Adaptive selection based on success rate"""
    instances = await registry.get_agent_instances(agent_id)

    if not instances:
        return None

    # Score based on success rate and load
    scored_instances = []
    for instance in instances:
        success_score = instance.success_rate
        load_penalty = instance.load_score * 0.2
        final_score = success_score - load_penalty
        scored_instances.append((instance, final_score))

    return max(scored_instances, key=lambda x: x[1])[0]
```

## 🎯 Best Practices

### Agent Registration

1. **Use Descriptive Agent IDs**: Use consistent naming conventions
2. **Comprehensive Metadata**: Include all relevant capabilities and endpoints
3. **Version Management**: Track agent versions for compatibility
4. **Security First**: Use API keys and secure endpoints
5. **Regular Updates**: Keep agent metadata current

### Health Monitoring

1. **Frequent Health Checks**: Monitor agent health regularly
2. **Circuit Breaker Pattern**: Prevent cascade failures
3. **Alert on Issues**: Set up alerts for unhealthy agents
4. **Performance Metrics**: Track response times and error rates
5. **Recovery Automation**: Automate recovery from failures

### Load Balancing

1. **Health-Aware Selection**: Prefer healthy instances
2. **Load Distribution**: Balance load across instances
3. **Failover Support**: Handle instance failures gracefully
4. **Adaptive Strategies**: Adjust based on real-time metrics
5. **Session Affinity**: Maintain session consistency when needed

### Database Management

1. **Connection Pooling**: Use connection pools for efficiency
2. **Indexing Strategy**: Proper indexes for query performance
3. **Regular Maintenance**: Clean up old data and metrics
4. **Backup Strategy**: Regular database backups
5. **Monitoring**: Monitor database performance and health

### Security

1. **API Key Management**: Secure API key generation and storage
2. **Encryption**: Encrypt sensitive data and communications
3. **Access Control**: Implement proper access controls
4. **Audit Logging**: Log all registration and access events
5. **Regular Audits**: Regular security audits and updates

### Performance Optimization

1. **Caching Strategy**: Cache frequently accessed data
2. **Async Operations**: Use async operations for scalability
3. **Batch Operations**: Batch database operations when possible
4. **Connection Reuse**: Reuse connections and sessions
5. **Metrics Collection**: Efficient metrics collection and storage

### Error Handling

1. **Graceful Degradation**: Continue operation when components fail
2. **Retry Logic**: Implement intelligent retry mechanisms
3. **Fallback Strategies**: Have fallback options for critical operations
4. **Error Tracking**: Track and analyze errors for improvement
5. **User Communication**: Provide clear error messages to users

### Monitoring and Alerting

1. **Comprehensive Metrics**: Track all relevant metrics
2. **Real-Time Alerts**: Alert on critical issues immediately
3. **Performance Monitoring**: Monitor system performance continuously
4. **Trend Analysis**: Analyze trends for capacity planning
5. **Automated Responses**: Automate responses to common issues

## 🔍 Troubleshooting

### Common Issues

**Database Connection Issues**
```python
# Check database connectivity
async def diagnose_database_issues():
    try:
        async with registry.db.get_connection() as conn:
            result = await conn.fetchrow("SELECT version()")
            print(f"Database connected: {result[0]}")
    except Exception as e:
        print(f"Database connection failed: {e}")

        # Check configuration
        print(f"Host: {registry.db.config.db_host}")
        print(f"Port: {registry.db.config.db_port}")
        print(f"Database: {registry.db.config.db_name}")
        print(f"User: {registry.db.config.db_user}")
```

**Agent Discovery Problems**
```python
# Debug agent discovery
async def debug_agent_discovery():
    # Check if agents are registered
    async with registry.db.get_connection() as conn:
        count = await conn.fetchrow("SELECT COUNT(*) FROM agents.registry")
        print(f"Total registered agents: {count[0]}")

        # Check active instances
        active_count = await conn.fetchrow("""
            SELECT COUNT(*) FROM agents.instances
            WHERE status IN ('registered', 'active')
        """)
        print(f"Active instances: {active_count[0]}")

    # Test discovery
    agents = await registry.discover_agents()
    print(f"Discovery returned {len(agents)} agents")

    for agent in agents[:3]:  # Show first 3
        metadata = agent['metadata']
        instances = agent['instances']
        print(f"  {metadata['name']}: {len(instances)} instances")
```

**Health Check Failures**
```python
# Diagnose health check issues
async def diagnose_health_check_issues():
    # Get all instances
    async with registry.db.get_connection() as conn:
        rows = await conn.fetch("""
            SELECT instance_id, host, port, health_status
            FROM agents.instances
            WHERE status IN ('registered', 'active')
        """)

        for row in rows:
            print(f"Checking {row['instance_id']}: {row['host']}:{row['port']}")

            # Perform manual health check
            result = await registry.perform_health_check(row['instance_id'])

            if result:
                print(f"  Status: {result.status.value}")
                print(f"  Response Time: {result.response_time:.3f}s")
                if result.error_message:
                    print(f"  Error: {result.error_message}")
            else:
                print("  Health check failed")
```

**Load Balancing Issues**
```python
# Debug load balancing
async def debug_load_balancing():
    agent_id = "troubleshooting-agent"

    # Get instances
    instances = await registry.get_agent_instances(agent_id)
    print(f"Available instances: {len(instances)}")

    for instance in instances:
        print(f"  {instance.instance_id}:")
        print(f"    Health: {instance.health_status.value}")
        print(f"    Load: {instance.load_score:.2f}")
        print(f"    Success Rate: {instance.success_rate:.1%}")

    # Test selection
    best_instance = await registry.select_best_instance(agent_id)
    if best_instance:
        print(f"Selected instance: {best_instance.instance_id}")
    else:
        print("No instance selected")
```

**MCP Protocol Issues**
```python
# Debug MCP communication
async def debug_mcp_communication():
    # Test MCP handlers
    test_message = {
        "method": "discover_agents",
        "params": {"capability_filter": ["test"]}
    }

    try:
        response = await registry.discover_agents_handler(test_message)
        print(f"MCP discovery successful: {len(response['agents'])} agents")
    except Exception as e:
        print(f"MCP discovery failed: {e}")

    # Test agent registration via MCP
    register_message = {
        "method": "register_agent",
        "params": {
            "agent_id": "mcp-test-agent",
            "name": "MCP Test Agent",
            "type": "SPECIALIZED",
            "version": "1.0.0",
            "capabilities": ["mcp_test"],
            "host": "localhost",
            "port": 9999
        }
    }

    try:
        response = await registry.register_agent_handler(register_message)
        print(f"MCP registration: {response['success']}")

        # Clean up
        await registry.unregister_agent("mcp-test-agent")

    except Exception as e:
        print(f"MCP registration failed: {e}")
```

## 📈 Metrics and Analytics

### Key Metrics

```python
# Query key metrics
async def get_system_metrics():
    """Get comprehensive system metrics"""

    async with registry.db.get_connection() as conn:
        # Agent counts
        agent_counts = await conn.fetchrow("""
            SELECT
                COUNT(*) as total_agents,
                COUNT(CASE WHEN type = 'ORCHESTRATION' THEN 1 END) as orchestration_agents,
                COUNT(CASE WHEN type = 'SPECIALIZED' THEN 1 END) as specialized_agents
            FROM agents.registry
        """)

        # Instance counts by status
        instance_counts = await conn.fetchrow("""
            SELECT
                COUNT(*) as total_instances,
                COUNT(CASE WHEN status = 'active' THEN 1 END) as active_instances,
                COUNT(CASE WHEN health_status = 'healthy' THEN 1 END) as healthy_instances,
                COUNT(CASE WHEN health_status = 'unhealthy' THEN 1 END) as unhealthy_instances
            FROM agents.instances
        """)

        # Health check statistics
        health_stats = await conn.fetchrow("""
            SELECT
                AVG(response_time) as avg_response_time,
                MIN(response_time) as min_response_time,
                MAX(response_time) as max_response_time,
                COUNT(CASE WHEN status = 'healthy' THEN 1 END) as healthy_checks,
                COUNT(CASE WHEN status = 'unhealthy' THEN 1 END) as unhealthy_checks
            FROM agents.health_checks
            WHERE checked_at >= NOW() - INTERVAL '1 hour'
        """)

        # Recent metrics
        recent_metrics = await conn.fetch("""
            SELECT
                agent_id,
                metric_name,
                AVG(metric_value) as avg_value,
                MAX(metric_value) as max_value,
                MIN(metric_value) as min_value
            FROM agents.metrics
            WHERE timestamp >= NOW() - INTERVAL '1 hour'
            GROUP BY agent_id, metric_name
            ORDER BY agent_id, metric_name
        """)

        return {
            "agent_counts": dict(agent_counts),
            "instance_counts": dict(instance_counts),
            "health_stats": dict(health_stats),
            "recent_metrics": [dict(row) for row in recent_metrics]
        }
```

### Performance Analytics

```python
# Analyze performance trends
async def analyze_performance_trends():
    """Analyze performance trends over time"""

    async with registry.db.get_connection() as conn:
        # Response time trends
        response_time_trends = await conn.fetch("""
            SELECT
                DATE_TRUNC('hour', checked_at) as hour,
                AVG(response_time) as avg_response_time,
                COUNT(*) as check_count
            FROM agents.health_checks
            WHERE checked_at >= NOW() - INTERVAL '24 hours'
            GROUP BY DATE_TRUNC('hour', checked_at)
            ORDER BY hour
        """)

        # Success rate trends
        success_rate_trends = await conn.fetch("""
            SELECT
                DATE_TRUNC('hour', timestamp) as hour,
                agent_id,
                AVG(CASE
                    WHEN metric_name = 'request_success_rate'
                    THEN metric_value
                    ELSE NULL
                END) as avg_success_rate
            FROM agents.metrics
            WHERE timestamp >= NOW() - INTERVAL '24 hours'
                AND metric_name = 'request_success_rate'
            GROUP BY DATE_TRUNC('hour', timestamp), agent_id
            ORDER BY hour, agent_id
        """)

        # Agent load trends
        load_trends = await conn.fetch("""
            SELECT
                DATE_TRUNC('hour', timestamp) as hour,
                agent_id,
                AVG(metric_value) as avg_load
            FROM agents.metrics
            WHERE timestamp >= NOW() - INTERVAL '24 hours'
                AND metric_name = 'load_score'
            GROUP BY DATE_TRUNC('hour', timestamp), agent_id
            ORDER BY hour, agent_id
        """)

        return {
            "response_time_trends": [dict(row) for row in response_time_trends],
            "success_rate_trends": [dict(row) for row in success_rate_trends],
            "load_trends": [dict(row) for row in load_trends]
        }
```

## 🔄 Integration with GroceryOptima

### Orchestration Agent Integration

```python
# Integration with Orchestration Agent
async def integrate_with_orchestration():
    """Integrate agent registration with orchestration"""

    # Register the orchestration agent
    orchestration_metadata = AgentMetadata(
        agent_id="orchestration-agent",
        name="Orchestration Agent",
        type=AgentType.ORCHESTRATION,
        version="1.0.0",
        description="Master workflow coordinator for GroceryOptima",
        capabilities=[
            "orchestration", "workflow_management", "agent_coordination",
            "load_balancing", "health_monitoring", "metrics_collection"
        ],
        endpoints={
            "api": "/api/v1",
            "health": "/health",
            "metrics": "/metrics",
            "workflows": "/api/v1/workflows",
            "agents": "/api/v1/agents"
        },
        configuration={
            "max_concurrent_workflows": 50,
            "default_timeout": 300,
            "enable_parallel_execution": True,
            "health_check_interval": 30,
            "metrics_collection_interval": 60
        },
        tags=["orchestrator", "coordinator", "production", "critical"],
        registered_by="system_bootstrap"
    )

    orchestration_instance = AgentInstance(
        instance_id="orchestration-001",
        agent_id="orchestration-agent",
        host="orchestration-service",
        port=8000,
        protocol="http",
        api_key="orchestration_master_key",
        status=AgentStatus.ACTIVE,
        health_status=HealthStatus.HEALTHY
    )

    success = await registry.register_agent(orchestration_metadata, orchestration_instance)
    print(f"Orchestration Agent registered: {success}")

    # Register all specialized agents
    specialized_agents = [
        {
            "id": "item-parser",
            "name": "Item Parser Agent",
            "port": 8001,
            "capabilities": ["item_parsing", "nlp_processing", "data_processing"]
        },
        {
            "id": "catalog-matching",
            "name": "Catalog Matching Agent",
            "port": 8002,
            "capabilities": ["catalog_matching", "product_matching", "data_processing"]
        },
        {
            "id": "price-availability",
            "name": "Price & Availability Agent",
            "port": 8003,
            "capabilities": ["price_availability", "pricing", "inventory"]
        },
        {
            "id": "routing-cost",
            "name": "Routing & Cost Agent",
            "port": 8004,
            "capabilities": ["routing_cost", "route_optimization", "cost_analysis"]
        },
        {
            "id": "multi-store-optimization",
            "name": "Multi-Store Optimization Agent",
            "port": 8005,
            "capabilities": ["multi_store_optimization", "combinatorial_optimization", "analytics"]
        },
        {
            "id": "store-integration",
            "name": "Store Integration Agent",
            "port": 8006,
            "capabilities": ["store_integration", "cart_management", "order_processing"]
        }
    ]

    for agent_config in specialized_agents:
        metadata = AgentMetadata(
            agent_id=f"{agent_config['id']}-agent",
            name=agent_config['name'],
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description=f"{agent_config['name']} for grocery optimization",
            capabilities=agent_config['capabilities'],
            endpoints={"api": "/api/v1", "health": "/health", "metrics": "/metrics"},
            configuration={
                "timeout": 30,
                "max_batch_size": 100,
                "enable_caching": True,
                "cache_ttl": 3600
            },
            tags=["specialized", "production"],
            registered_by="system_bootstrap"
        )

        instance = AgentInstance(
            instance_id=f"{agent_config['id']}-001",
            agent_id=f"{agent_config['id']}-agent",
            host=f"{agent_config['id']}-service",
            port=agent_config['port'],
            protocol="http",
            api_key=f"{agent_config['id']}_service_key",
            status=AgentStatus.ACTIVE,
            health_status=HealthStatus.HEALTHY
        )

        success = await registry.register_agent(metadata, instance)
        print(f"Registered {agent_config['id']}: {success}")

    print("All GroceryOptima agents registered successfully!")
    print("The orchestration system is now ready for workflow execution.")
```

### Complete System Bootstrap

```python
async def bootstrap_groceryoptima_system():
    """Complete bootstrap of GroceryOptima agent system"""

    registry = AgentRegistry()
    await registry.initialize()

    try:
        print("Bootstrapping GroceryOptima Agent System...")
        print("=" * 60)

        # Step 1: Create database schema
        print("1. Creating database schema...")
        await registry._ensure_schema()
        print("   ✓ Database schema created")

        # Step 2: Register orchestration agent
        print("2. Registering Orchestration Agent...")
        await integrate_with_orchestration()
        print("   ✓ Orchestration Agent registered")

        # Step 3: Start health monitoring
        print("3. Starting health monitoring...")
        if registry.config.health_monitoring.enabled:
            print("   ✓ Health monitoring enabled")
        else:
            print("   ⚠ Health monitoring disabled")

        # Step 4: Verify agent discovery
        print("4. Verifying agent discovery...")
        agents = await registry.discover_agents()
        print(f"   ✓ Found {len(agents)} registered agents")

        # Step 5: Perform initial health checks
        print("5. Performing initial health checks...")
        healthy_count = 0
        for agent in agents:
            for instance in agent['instances']:
                health_result = await registry.perform_health_check(instance['instance_id'])
                if health_result and health_result.status == HealthStatus.HEALTHY:
                    healthy_count += 1

        print(f"   ✓ {healthy_count} instances are healthy")

        # Step 6: Set up metrics collection
        print("6. Setting up metrics collection...")
        if registry.config.metrics.enabled:
            print("   ✓ Metrics collection enabled")
        else:
            print("   ⚠ Metrics collection disabled")

        # Step 7: Verify load balancing
        print("7. Verifying load balancing...")
        for agent in agents:
            best_instance = await registry.select_best_instance(agent['metadata']['agent_id'])
            if best_instance:
                print(f"   ✓ {agent['metadata']['name']}: {best_instance.instance_id}")
            else:
                print(f"   ⚠ {agent['metadata']['name']}: No healthy instances")

        print("\n" + "=" * 60)
        print("🎉 GroceryOptima Agent System Bootstrap Complete!")
        print("The system is now ready for production use.")
        print("\nNext steps:")
        print("1. Start individual agent services")
        print("2. Begin workflow execution via Orchestration Agent")
        print("3. Monitor system health and performance")
        print("4. Scale agent instances as needed")

    finally:
        await registry.close()
```

## 🤝 Contributing

1. **Code Standards**: Follow existing code patterns and async/await best practices
2. **Database Schema**: Any schema changes require migration scripts
3. **Testing**: Add comprehensive tests for new features
4. **Documentation**: Update documentation for new features and APIs
5. **Security**: Ensure security best practices for new features
6. **Performance**: Consider performance impact of new features

## 📄 License

This component is part of the GroceryOptima system and follows the same license terms.

## 📞 Support

For support and questions:
- Check the troubleshooting guide above
- Review the examples and best practices
- Create an issue with detailed reproduction steps
- Contact the GroceryOptima development team

---

*Agent Registration System v1.0.0 - The backbone of GroceryOptima's distributed agent architecture.* 🚀

This comprehensive system provides enterprise-grade agent management with production-ready features including health monitoring, load balancing, security, and performance optimization. It's designed to scale with your needs while maintaining high availability and fault tolerance. 🔄⚡📊
