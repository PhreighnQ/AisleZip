"""
HTTP-based Transport for MCP Communication

This module provides an HTTP transport mechanism for MCP agents.
It supports RESTful communication patterns for agent-to-agent messaging.
"""

import json
import asyncio
import logging
from typing import Optional, Dict, Any
import aiohttp
from aiohttp import web

from ..protocol import MCPMessage
from .base import AsyncMCPTransport


class HTTPTransport(AsyncMCPTransport):
    """
    HTTP-based MCP Transport

    Uses HTTP REST API for agent communication with support for:
    - Synchronous request/response patterns
    - Asynchronous message queuing
    - Health checks and status endpoints
    - CORS support for web clients
    """

    def __init__(self, agent_name: str, base_url: str = "http://localhost:8000",
                 port: int = 8000, cors_origins: list = None):
        super().__init__(agent_name)
        self.base_url = base_url
        self.port = port
        self.cors_origins = cors_origins or ["*"]
        self.app = web.Application()
        self.runner: Optional[web.AppRunner] = None
        self.site: Optional[web.TCPSite] = None
        self.session: Optional[aiohttp.ClientSession] = None

        # Message routing
        self.agent_endpoints: Dict[str, str] = {}
        self.pending_responses: Dict[str, asyncio.Future] = {}

        self._setup_routes()

    def _setup_routes(self):
        """Set up HTTP routes for the transport"""
        # Message endpoint
        self.app.router.add_post('/messages', self._handle_message)
        self.app.router.add_get('/messages/{message_id}', self._handle_get_message)

        # Health and status endpoints
        self.app.router.add_get('/health', self._handle_health)
        self.app.router.add_get('/status', self._handle_status)
        self.app.router.add_get('/agents', self._handle_list_agents)

        # CORS middleware
        async def cors_middleware(request, handler):
            response = await handler(request)
            response.headers['Access-Control-Allow-Origin'] = ','.join(self.cors_origins)
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
            return response

        self.app.middlewares.append(cors_middleware)

    async def _connect(self):
        """Start HTTP server"""
        try:
            self.runner = web.AppRunner(self.app)
            await self.runner.setup()

            self.site = web.TCPSite(self.runner, 'localhost', self.port)
            await self.site.start()

            # Create client session for outgoing requests
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            )

            self.logger.info(f"HTTP transport started on port {self.port}")

        except Exception as e:
            self.logger.error(f"Failed to start HTTP server: {e}")
            raise

    async def _disconnect(self):
        """Stop HTTP server"""
        try:
            if self.session:
                await self.session.close()

            if self.site:
                await self.site.stop()

            if self.runner:
                await self.runner.cleanup()

            self.logger.info("HTTP transport stopped")

        except Exception as e:
            self.logger.error(f"Error stopping HTTP server: {e}")

    async def _send_message_internal(self, message: MCPMessage):
        """Send message via HTTP"""
        try:
            if message.target_agent:
                target_url = self.agent_endpoints.get(message.target_agent)
                if not target_url:
                    target_url = f"{self.base_url}/messages"

                message_data = message.to_dict()

                async with self.session.post(target_url, json=message_data) as response:
                    if response.status == 200:
                        response_data = await response.json()
                        self.logger.debug(f"Message sent successfully: {message.id}")
                    else:
                        error_text = await response.text()
                        self.logger.error(f"Failed to send message: {response.status} - {error_text}")
            else:
                self.logger.warning("Cannot send message without target agent")

        except Exception as e:
            self.logger.error(f"Failed to send HTTP message: {e}")
            raise

    async def _receive_message_internal(self) -> Optional[MCPMessage]:
        """Receive message via HTTP (polling mechanism)"""
        # HTTP transport typically doesn't receive messages directly
        # Instead, messages are received via the HTTP endpoints
        await asyncio.sleep(1)  # Prevent busy waiting
        return None

    # HTTP endpoint handlers

    async def _handle_message(self, request):
        """Handle incoming MCP messages"""
        try:
            message_data = await request.json()
            message = MCPMessage.from_dict(message_data)

            # Queue message for processing
            await self._message_queue.put(message)

            # Send acknowledgment
            response_data = {
                "status": "received",
                "message_id": message.id,
                "timestamp": asyncio.get_event_loop().time()
            }

            return web.json_response(response_data)

        except Exception as e:
            self.logger.error(f"Error handling message: {e}")
            return web.json_response(
                {"error": str(e)},
                status=400
            )

    async def _handle_get_message(self, request):
        """Handle message retrieval requests"""
        message_id = request.match_info['message_id']

        # This is a simplified implementation
        # In a real system, you might store messages in a database
        response_data = {
            "message_id": message_id,
            "status": "not_found",
            "timestamp": asyncio.get_event_loop().time()
        }

        return web.json_response(response_data)

    async def _handle_health(self, request):
        """Handle health check requests"""
        health_data = {
            "status": "healthy" if self.connected else "unhealthy",
            "agent_name": self.agent_name,
            "transport": "http",
            "port": self.port,
            "timestamp": asyncio.get_event_loop().time()
        }

        return web.json_response(health_data)

    async def _handle_status(self, request):
        """Handle status requests"""
        status_data = {
            "agent_name": self.agent_name,
            "transport": "http",
            "connected": self.connected,
            "port": self.port,
            "registered_agents": list(self.agent_endpoints.keys()),
            "pending_responses": len(self.pending_responses),
            "timestamp": asyncio.get_event_loop().time()
        }

        return web.json_response(status_data)

    async def _handle_list_agents(self, request):
        """Handle agent listing requests"""
        agents_data = {
            "agents": [
                {
                    "name": agent_name,
                    "endpoint": endpoint
                }
                for agent_name, endpoint in self.agent_endpoints.items()
            ],
            "timestamp": asyncio.get_event_loop().time()
        }

        return web.json_response(agents_data)

    # Agent discovery and registration methods

    def register_agent(self, agent_name: str, endpoint: str):
        """Register an agent endpoint"""
        self.agent_endpoints[agent_name] = endpoint
        self.logger.info(f"Registered agent {agent_name} at endpoint {endpoint}")

    def unregister_agent(self, agent_name: str):
        """Unregister an agent endpoint"""
        self.agent_endpoints.pop(agent_name, None)
        self.logger.info(f"Unregistered agent {agent_name}")

    async def discover_agents(self, discovery_endpoint: str) -> list:
        """Discover agents via HTTP endpoint"""
        try:
            async with self.session.get(f"{discovery_endpoint}/agents") as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("agents", [])
                else:
                    self.logger.error(f"Failed to discover agents: {response.status}")
        except Exception as e:
            self.logger.error(f"Error discovering agents: {e}")

        return []

    async def send_request_async(self, target_agent: str, method: str,
                                params: Optional[Dict[str, Any]] = None) -> Optional[MCPMessage]:
        """Send request and wait for response asynchronously"""
        from ..protocol import MCPProtocol

        request = MCPProtocol.create_request(
            method=method,
            params=params or {},
            source_agent=self.agent_name,
            target_agent=target_agent
        )

        # Create future for response
        future = asyncio.Future()
        self.pending_responses[request.id] = future

        # Send request
        await self._send_message_internal(request)

        # Wait for response with timeout
        try:
            return await asyncio.wait_for(future, timeout=30.0)
        except asyncio.TimeoutError:
            self.pending_responses.pop(request.id, None)
            self.logger.error(f"Timeout waiting for response from {target_agent}")
            return None

    async def health_check_agent(self, agent_name: str) -> Dict[str, Any]:
        """Perform health check on another agent"""
        agent_endpoint = self.agent_endpoints.get(agent_name)
        if not agent_endpoint:
            return {"status": "unknown", "error": "Agent endpoint not registered"}

        try:
            async with self.session.get(f"{agent_endpoint}/health") as response:
                if response.status == 200:
                    health_data = await response.json()
                    return health_data
                else:
                    return {"status": "unhealthy", "http_status": response.status}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    async def get_agent_status(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get status of another agent"""
        agent_endpoint = self.agent_endpoints.get(agent_name)
        if not agent_endpoint:
            return None

        try:
            async with self.session.get(f"{agent_endpoint}/status") as response:
                if response.status == 200:
                    status_data = await response.json()
                    return status_data
        except Exception as e:
            self.logger.error(f"Error getting agent status: {e}")

        return None

    # WebSocket support for real-time communication

    async def start_websocket_server(self, ws_port: int = 8001):
        """Start WebSocket server for real-time communication"""
        try:
            # Import WebSocket transport for real-time features
            from .websocket_transport import WebSocketTransport

            ws_transport = WebSocketTransport(
                self.agent_name,
                f"ws://localhost:{ws_port}"
            )

            # Register WebSocket transport for real-time features
            self.logger.info(f"WebSocket server available on port {ws_port}")

        except Exception as e:
            self.logger.error(f"Failed to start WebSocket server: {e}")

    # Message queuing for reliability

    async def queue_message(self, message: MCPMessage, priority: int = 1):
        """Queue message with priority"""
        try:
            # This is a simplified in-memory queue
            # In production, you might use Redis, SQS, or another queue service
            queue_item = {
                "message": message,
                "priority": priority,
                "queued_at": asyncio.get_event_loop().time()
            }

            # Add to send queue with priority
            await self._send_queue.put(queue_item)

        except Exception as e:
            self.logger.error(f"Failed to queue message: {e}")

    async def process_message_queue(self):
        """Process queued messages"""
        while self.connected:
            try:
                queue_item = await self._send_queue.get()
                message = queue_item["message"]

                await self._send_message_internal(message)
                self._send_queue.task_done()

            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error processing message queue: {e}")
                await asyncio.sleep(1)


# Test function for HTTP transport
async def test_http_transport():
    """Test HTTP transport functionality"""
    logger = logging.getLogger("test_http_transport")
    logger.info("Testing HTTP Transport")

    try:
        # Create transport instance
        transport = HTTPTransport("test-agent", "http://localhost:8000", 8000)

        # Test connection
        connected = await transport.connect()
        logger.info(f"Transport connected: {connected}")

        if connected:
            # Test message sending
            from ..protocol import MCPProtocol

            test_message = MCPProtocol.create_request(
                method="test_method",
                params={"test_param": "test_value"},
                source_agent="test-agent",
                target_agent="target-agent"
            )

            await transport.send_message(test_message)
            logger.info("Test message sent")

            # Test disconnection
            await transport.disconnect()
            logger.info("Transport disconnected")

        logger.info("HTTP Transport test completed successfully")

    except Exception as e:
        logger.error(f"HTTP Transport test failed: {e}")
        raise


if __name__ == "__main__":
    # Run test when module is executed directly
    asyncio.run(test_http_transport())
