# MCP Framework - Model Context Protocol for GroceryOptima Agents

The MCP Framework provides a standardized communication protocol and shared utilities for building intelligent agents in the GroceryOptima system. It enables seamless communication between different AI agents, supports multiple transport mechanisms, and provides comprehensive monitoring and configuration management.

## 🚀 Features

- **Standardized Protocol**: Unified communication protocol for all agents
- **Multiple Transports**: Redis, HTTP, and WebSocket support
- **Agent Discovery**: Automatic agent registration and discovery
- **Health Monitoring**: Comprehensive health checks and metrics
- **Configuration Management**: Centralized configuration with AWS Secrets Manager
- **Distributed Caching**: Redis-based caching for performance
- **Error Handling**: Robust error handling and retry mechanisms
- **Security**: Encryption, authentication, and access control
- **Observability**: Logging, metrics, and distributed tracing

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Core Components](#core-components)
- [Transport Mechanisms](#transport-mechanisms)
- [Agent Development](#agent-development)
- [Configuration](#configuration)
- [Monitoring](#monitoring)
- [Security](#security)
- [Best Practices](#best-practices)
- [API Reference](#api-reference)
- [Troubleshooting](#troubleshooting)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- Redis (for Redis transport)
- AWS CLI (for AWS services)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd grocery-estimator/agents/mcp-framework

# Install dependencies
pip install -r requirements.txt
```

### Requirements

```
redis>=4.5.0
aiohttp>=3.8.0
boto3>=1.28.0
pydantic>=2.0.0
asyncio-mqtt>=0.16.0
```

## 🚀 Quick Start

### 1. Create a Simple Agent

```python
from mcp_framework import MCPAgent, AgentConfig, AgentType, RedisTransport

# Create agent configuration
config = AgentConfig(
    name="my-shopping-agent",
    type=AgentType.CATALOG_MATCHING,
    capabilities=["product_search", "price_comparison"],
    version="1.0.0"
)

# Create agent
agent = MCPAgent(config.name, config.capabilities)

# Register message handlers
@agent.register_handler("search_products")
async def handle_search(message):
    query = message.params.get("query", "")
    # Implement product search logic
    return {"products": ["milk", "bread", "eggs"]}

@agent.register_handler("compare_prices")
async def handle_price_comparison(message):
    product = message.params.get("product", "")
    # Implement price comparison logic
    return {"prices": {"walmart": 2.99, "target": 3.49}}
```

### 2. Set Up Transport

```python
# Create Redis transport
transport = RedisTransport("my-shopping-agent", "redis://localhost:6379")

# Start agent
await agent.start(transport)
```

### 3. Communicate with Other Agents

```python
# Send request to another agent
response = await agent.send_request(
    target_agent="price-availability-agent",
    method="get_product_availability",
    params={"product_id": "milk", "store": "walmart"}
)

print(f"Availability: {response}")
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   MCP Agent     │    │  MCP Protocol    │    │   MCP Transport │
│                 │    │                  │    │                 │
│ • Message       │    │ • Message Types  │    │ • Redis         │
│   Handlers      │    │ • Error Codes    │    │ • HTTP          │
│ • Configuration │    │ • Serialization  │    │ • WebSocket     │
│ • Health Checks │    │ • Validation     │    │ • Health Checks │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │  Agent Registry    │
                    │                    │
                    │ • Agent Discovery  │
                    │ • Health Monitoring│
                    │ • Load Balancing   │
                    └────────────────────┘
```

### Message Flow

1. **Agent Registration**: Agents register with the registry
2. **Message Routing**: Messages are routed based on target agent
3. **Protocol Handling**: Messages are serialized/deserialized
4. **Transport Layer**: Messages are sent via chosen transport
5. **Response Handling**: Responses are routed back to sender

## 🧩 Core Components

### MCPMessage

```python
from mcp_framework import MCPMessage, MCPProtocol, MessageType

# Create a request message
request = MCPProtocol.create_request(
    method="search_products",
    params={"query": "organic milk"},
    source_agent="frontend-agent",
    target_agent="catalog-agent"
)

# Create a response message
response = MCPProtocol.create_response(
    request_id=request.id,
    result={"products": [...]},
    source_agent="catalog-agent",
    target_agent="frontend-agent"
)
```

### MCPAgent

```python
from mcp_framework import MCPAgent, BaseAgent, AgentConfig

class MyAgent(BaseAgent):
    def __init__(self, config: AgentConfig):
        super().__init__(config)

    async def process_request(self, method: str, params: dict) -> Any:
        if method == "my_method":
            return await self.handle_my_method(params)
        return await super().process_request(method, params)
```

### AgentRegistry

```python
from mcp_framework import AgentRegistry

# Create registry
registry = AgentRegistry("redis://localhost:6379")
await registry.connect()

# Register agent
await registry.register_agent("my-agent", {
    "capabilities": ["search", "process"],
    "version": "1.0.0"
})

# Discover agents
agents = await registry.list_agents()
```

## 🌐 Transport Mechanisms

### Redis Transport (Recommended)

Best for high-performance, distributed systems.

```python
from mcp_framework.transports import RedisTransport

transport = RedisTransport(
    agent_name="my-agent",
    redis_url="redis://localhost:6379",
    channel_prefix="mcp:"
)

await transport.connect()
```

### HTTP Transport

Good for RESTful APIs and web integration.

```python
from mcp_framework.transports import HTTPTransport

transport = HTTPTransport(
    agent_name="my-agent",
    base_url="http://localhost:8000",
    port=8000
)

await transport.connect()
```

### WebSocket Transport

Ideal for real-time, bidirectional communication.

```python
from mcp_framework.transports import WebSocketTransport

transport = WebSocketTransport(
    agent_name="my-agent",
    ws_url="ws://localhost:8001"
)

await transport.connect()
```

## 🤖 Agent Development

### Creating Custom Agents

```python
from mcp_framework import BaseAgent, AgentConfig, AgentType

class ShoppingAgent(BaseAgent):
    def __init__(self):
        config = AgentConfig(
            name="shopping-agent",
            type=AgentType.CATALOG_MATCHING,
            capabilities=["product_search", "price_comparison", "recommendations"]
        )
        super().__init__(config)

        # Register custom handlers
        self.register_handler("search_products", self.search_products)
        self.register_handler("compare_prices", self.compare_prices)
        self.register_handler("get_recommendations", self.get_recommendations)

    async def search_products(self, message):
        query = message.params.get("query", "")
        store = message.params.get("store", "all")

        # Implement search logic
        results = await self.search_product_database(query, store)

        return {
            "products": results,
            "total_found": len(results),
            "query": query,
            "store": store
        }

    async def compare_prices(self, message):
        product_id = message.params.get("product_id")
        stores = message.params.get("stores", ["walmart", "target"])

        # Get price from multiple stores
        prices = {}
        for store in stores:
            price = await self.get_price_from_store(product_id, store)
            prices[store] = price

        return {
            "product_id": product_id,
            "prices": prices,
            "best_price": min(prices.values()),
            "best_store": min(prices, key=prices.get)
        }

    async def get_recommendations(self, message):
        user_id = message.params.get("user_id")
        preferences = message.params.get("preferences", {})

        # Generate personalized recommendations
        recommendations = await self.generate_recommendations(user_id, preferences)

        return {
            "user_id": user_id,
            "recommendations": recommendations,
            "generated_at": datetime.utcnow().isoformat()
        }
```

### Agent Communication Patterns

```python
# Request-Response Pattern
response = await agent.send_request(
    target_agent="catalog-agent",
    method="search_products",
    params={"query": "organic milk"}
)

# Notification Pattern (Fire and Forget)
await agent.send_notification(
    target_agent="logging-agent",
    method="log_event",
    params={"event": "user_search", "query": "milk"}
)

# Streaming Pattern
stream_id = await agent.start_stream(
    target_agent="data-processor",
    method="process_large_dataset",
    params={"dataset_url": "s3://bucket/data.json"}
)

# Handle streaming data
while True:
    data = await agent.receive_stream_data(stream_id)
    if data is None:
        break
    process_data(data)
```

## ⚙️ Configuration

### Environment Variables

```bash
# Redis Configuration
export MCP_REDIS_URL="redis://localhost:6379"
export MCP_REDIS_PASSWORD="your-password"

# AWS Configuration
export AWS_REGION="us-east-1"
export AWS_ACCESS_KEY_ID="your-access-key"
export AWS_SECRET_ACCESS_KEY="your-secret-key"

# Agent Configuration
export GROCERYOPTIMA_ITEM_PARSER_CONFIDENCE_THRESHOLD="0.85"
export GROCERYOPTIMA_CATALOG_MATCHING_CACHE_TTL="3600"
```

### AWS Secrets Manager

```python
from mcp_framework import ConfigurationManager

config_manager = ConfigurationManager()

# Load agent configuration from AWS Secrets Manager
agent_config = await config_manager.get_secret("groceryoptima/agent-configs/my-agent")

# Load API keys
api_keys = await config_manager.get_secret("groceryoptima/api-keys")
```

### Configuration File

```json
{
  "agent": {
    "name": "shopping-agent",
    "type": "CATALOG_MATCHING",
    "capabilities": ["search", "compare", "recommend"],
    "timeout_seconds": 30,
    "max_concurrent_requests": 10
  },
  "transport": {
    "type": "redis",
    "redis_url": "redis://localhost:6379",
    "channel_prefix": "mcp:"
  },
  "features": {
    "caching": true,
    "metrics": true,
    "health_checks": true
  }
}
```

## 📊 Monitoring

### Health Checks

```python
# Agent health check
health_status = await agent.get_status()

# System health monitoring
from mcp_framework import SystemHealthMonitor

monitor = SystemHealthMonitor(orchestrator)
health = await monitor.perform_health_check()

# Custom metrics
agent.metrics_collector.record_metric(
    "CustomMetric",
    1.0,
    unit="Count",
    dimensions={"Operation": "Search"}
)
```

### CloudWatch Integration

```python
# Metrics are automatically sent to CloudWatch
# View in AWS Console or use CLI

aws cloudwatch get-metric-statistics \
  --namespace "GroceryOptima/Agents" \
  --metric-name "RequestsCompleted" \
  --dimensions Name="AgentName",Value="my-agent" \
  --start-time "2024-01-01T00:00:00Z" \
  --end-time "2024-01-02T00:00:00Z" \
  --period 3600 \
  --statistics Average
```

### Dashboards

Access CloudWatch dashboards at:
```
https://<region>.console.aws.amazon.com/cloudwatch/home?region=<region>#dashboards:name=groceryoptima-dashboard
```

## 🔒 Security

### Authentication & Authorization

```python
# JWT Token validation
from mcp_framework.security import JWTValidator

validator = JWTValidator(secret_key="your-secret")
claims = validator.validate_token(token)

# AWS IAM integration
from mcp_framework.security import AWSIAMAuthenticator

auth = AWSIAMAuthenticator()
credentials = await auth.get_credentials()
```

### Encryption

```python
# Data encryption
from mcp_framework.security import DataEncryptor

encryptor = DataEncryptor(key="your-encryption-key")
encrypted = encryptor.encrypt(sensitive_data)
decrypted = encryptor.decrypt(encrypted)
```

### Access Control

```python
# Agent access policies
from mcp_framework.security import AccessPolicy

policy = AccessPolicy()
if policy.check_access(agent_name, method, params):
    # Process request
    pass
else:
    raise PermissionError("Access denied")
```

## 📚 Best Practices

### Agent Design

1. **Single Responsibility**: Each agent should have a clear, focused purpose
2. **Stateless Operations**: Design for horizontal scaling and fault tolerance
3. **Graceful Degradation**: Handle failures gracefully and provide fallbacks
4. **Resource Limits**: Set appropriate timeouts and resource limits
5. **Comprehensive Logging**: Log all important operations and errors

### Communication Patterns

1. **Use Request-Response**: For operations requiring immediate response
2. **Implement Streaming**: For large data transfers or real-time updates
3. **Batch Operations**: For bulk processing to improve efficiency
4. **Event-Driven**: Use notifications for fire-and-forget operations
5. **Circuit Breaker**: Implement circuit breakers for resilient communication

### Error Handling

```python
try:
    result = await agent.send_request(target_agent, method, params)
except TimeoutError:
    # Handle timeout
    result = await fallback_agent.send_request(method, params)
except Exception as e:
    # Log error and implement retry logic
    logger.error(f"Request failed: {e}")
    await retry_with_backoff()
```

### Performance Optimization

1. **Connection Pooling**: Reuse connections for better performance
2. **Caching**: Cache frequently accessed data and results
3. **Batch Processing**: Process multiple requests together when possible
4. **Async Operations**: Use async/await for non-blocking operations
5. **Load Balancing**: Distribute load across multiple agent instances

## 🔧 API Reference

### MCPProtocol

- `create_request(method, params, source_agent, target_agent)`: Create request message
- `create_response(request_id, result, source_agent, target_agent)`: Create response message
- `create_error(request_id, error_code, message, data)`: Create error message
- `create_notification(method, params, source_agent, target_agent)`: Create notification

### MCPAgent

- `register_handler(method, handler)`: Register message handler
- `send_request(target_agent, method, params)`: Send request and await response
- `send_notification(target_agent, method, params)`: Send notification
- `get_status()`: Get agent status information

### AgentRegistry

- `register_agent(name, info)`: Register agent
- `unregister_agent(name)`: Unregister agent
- `get_agent_info(name)`: Get agent information
- `list_agents(type_filter)`: List registered agents

### Transport Classes

- `RedisTransport(agent_name, redis_url)`: Redis-based transport
- `HTTPTransport(agent_name, base_url, port)`: HTTP-based transport
- `WebSocketTransport(agent_name, ws_url)`: WebSocket-based transport

## 🔧 Troubleshooting

### Common Issues

**Connection Errors**
```python
# Check Redis connectivity
redis-cli ping

# Check HTTP endpoint
curl http://localhost:8000/health

# Check WebSocket connection
websocat ws://localhost:8001/ws
```

**Message Routing Issues**
```python
# Check agent registration
from mcp_framework import AgentRegistry
registry = AgentRegistry()
agents = await registry.list_agents()
print(f"Registered agents: {agents}")
```

**Performance Issues**
```python
# Check agent metrics
health = await agent.get_status()
print(f"Agent metrics: {health}")

# Monitor CloudWatch metrics
aws cloudwatch list-metrics --namespace "GroceryOptima/Agents"
```

### Debugging

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Check message flow
agent.logger.setLevel(logging.DEBUG)

# Monitor Redis channels
redis-cli subscribe mcp:*
```

### Health Checks

```python
# Agent health check
health = await agent.get_status()
print(f"Agent healthy: {health['running']}")

# System health check
monitor = SystemHealthMonitor(orchestrator)
system_health = await monitor.perform_health_check()
print(f"System status: {system_health['overall_status']}")
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the GroceryOptima development team
- Check the documentation for common solutions

## 🔄 Changelog

### Version 1.0.0
- Initial release
- Core MCP protocol implementation
- Redis, HTTP, and WebSocket transports
- Agent registry and discovery
- Health monitoring and metrics
- Configuration management
- AWS integration

---

For more detailed examples and advanced usage patterns, see the `/examples` directory.
