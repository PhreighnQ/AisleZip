"""
WebSocket-based Transport for MCP Communication

This module provides a WebSocket transport mechanism for MCP agents.
It supports real-time, bidirectional communication for agent-to-agent messaging.
"""

import json
import asyncio
import logging
from typing import Optional, Dict, Any, Set
import aiohttp
from aiohttp import web, WSMsgType

from ..protocol import MCPMessage
from .base import AsyncMCPTransport


class WebSocketTransport(AsyncMCPTransport):
    """
    WebSocket-based MCP Transport

    Uses WebSocket connections for real-time agent communication with support for:
    - Bidirectional messaging
    - Connection multiplexing
    - Heartbeat and keepalive
    - Automatic reconnection
    - Message broadcasting
    """

    def __init__(self, agent_name: str, ws_url: str = "ws://localhost:8001",
                 heartbeat_interval: int = 30, max_reconnect_attempts: int = 5):
        super().__init__(agent_name)
        self.ws_url = ws_url
        self.heartbeat_interval = heartbeat_interval
        self.max_reconnect_attempts = max_reconnect_attempts

        # WebSocket connections
        self.ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self.server_ws_connections: Set[web.WebSocketResponse] = set()

        # Connection management
        self.reconnect_attempts = 0
        self.last_heartbeat = 0
        self.heartbeat_task: Optional[asyncio.Task] = None

        # Message routing
        self.agent_connections: Dict[str, aiohttp.ClientWebSocketResponse] = {}
        self.connection_registry: Dict[str, str] = {}  # agent_name -> connection_id

    async def _connect(self):
        """Establish WebSocket connection"""
        try:
            # Start WebSocket server
            await self._start_websocket_server()

            # Connect as client if connecting to another agent
            if self.ws_url and not self.ws_url.startswith("ws://localhost"):
                await self._connect_as_client()

            self.logger.info(f"WebSocket transport connected for agent {self.agent_name}")

        except Exception as e:
            self.logger.error(f"Failed to connect WebSocket transport: {e}")
            raise

    async def _disconnect(self):
        """Close WebSocket connections"""
        try:
            # Cancel heartbeat task
            if self.heartbeat_task:
                self.heartbeat_task.cancel()
                try:
                    await self.heartbeat_task
                except asyncio.CancelledError:
                    pass

            # Close client connection
            if self.ws and not self.ws.closed:
                await self.ws.close()

            # Close server connections
            for ws in self.server_ws_connections.copy():
                if not ws.closed:
                    await ws.close()

            self.server_ws_connections.clear()
            self.agent_connections.clear()

            self.logger.info(f"WebSocket transport disconnected for agent {self.agent_name}")

        except Exception as e:
            self.logger.error(f"Error during WebSocket disconnect: {e}")

    def _setup_websocket_server(self):
        """Set up WebSocket server routes"""
        app = web.Application()

        # WebSocket endpoint
        app.router.add_get('/ws', self._handle_websocket_connection)

        # Health endpoint
        app.router.add_get('/health', self._handle_health)

        return app

    async def _start_websocket_server(self):
        """Start WebSocket server"""
        try:
            app = self._setup_websocket_server()
            runner = web.AppRunner(app)
            await runner.setup()

            # Extract port from ws_url
            port = 8001  # Default port
            if ":" in self.ws_url:
                port_part = self.ws_url.split(":")[-1]
                if port_part.isdigit():
                    port = int(port_part)

            site = web.TCPSite(runner, 'localhost', port)
            await site.start()

            self.logger.info(f"WebSocket server started on port {port}")

        except Exception as e:
            self.logger.error(f"Failed to start WebSocket server: {e}")
            raise

    async def _connect_as_client(self):
        """Connect as WebSocket client"""
        try:
            session = aiohttp.ClientSession()
            self.ws = await session.ws_connect(self.ws_url)

            # Send registration message
            registration_msg = {
                "type": "registration",
                "agent_name": self.agent_name,
                "timestamp": asyncio.get_event_loop().time()
            }

            await self.ws.send_json(registration_msg)

            # Start heartbeat
            self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())

            self.logger.info(f"Connected as WebSocket client to {self.ws_url}")

        except Exception as e:
            self.logger.error(f"Failed to connect as WebSocket client: {e}")
            raise

    async def _handle_websocket_connection(self, request):
        """Handle incoming WebSocket connections"""
        ws = web.WebSocketResponse()
        await ws.prepare(request)

        self.server_ws_connections.add(ws)

        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    try:
                        data = json.loads(msg.data)
                        await self._handle_websocket_message(ws, data)
                    except json.JSONDecodeError:
                        self.logger.error(f"Invalid JSON received: {msg.data}")
                elif msg.type == WSMsgType.ERROR:
                    self.logger.error(f"WebSocket error: {ws.exception()}")
        finally:
            self.server_ws_connections.discard(ws)

        return ws

    async def _handle_websocket_message(self, ws: web.WebSocketResponse, data: Dict[str, Any]):
        """Handle incoming WebSocket message"""
        try:
            if data.get("type") == "registration":
                # Handle agent registration
                agent_name = data.get("agent_name")
                if agent_name:
                    self.agent_connections[agent_name] = ws
                    self.connection_registry[agent_name] = str(id(ws))
                    self.logger.info(f"Registered agent connection: {agent_name}")

                    # Send acknowledgment
                    ack_msg = {
                        "type": "registration_ack",
                        "agent_name": self.agent_name,
                        "timestamp": asyncio.get_event_loop().time()
                    }
                    await ws.send_json(ack_msg)

            elif data.get("type") == "mcp_message":
                # Handle MCP message
                message_data = data.get("message", {})
                message = MCPMessage.from_dict(message_data)

                # Queue message for processing
                await self._message_queue.put(message)

            elif data.get("type") == "heartbeat":
                # Handle heartbeat
                await ws.send_json({
                    "type": "heartbeat_ack",
                    "agent_name": self.agent_name,
                    "timestamp": asyncio.get_event_loop().time()
                })

        except Exception as e:
            self.logger.error(f"Error handling WebSocket message: {e}")

    async def _send_message_internal(self, message: MCPMessage):
        """Send message via WebSocket"""
        try:
            message_data = {
                "type": "mcp_message",
                "message": message.to_dict(),
                "timestamp": asyncio.get_event_loop().time()
            }

            # Send to specific agent if target is specified
            if message.target_agent:
                if message.target_agent in self.agent_connections:
                    ws = self.agent_connections[message.target_agent]
                    if not ws.closed:
                        await ws.send_json(message_data)
                    else:
                        # Remove closed connection
                        self.agent_connections.pop(message.target_agent, None)
                else:
                    self.logger.warning(f"No active connection for agent: {message.target_agent}")
            else:
                # Broadcast to all connected agents
                for agent_name, ws in self.agent_connections.items():
                    if not ws.closed:
                        await ws.send_json(message_data)

            self.logger.debug(f"Sent WebSocket message: {message.id}")

        except Exception as e:
            self.logger.error(f"Failed to send WebSocket message: {e}")
            raise

    async def _receive_message_internal(self) -> Optional[MCPMessage]:
        """Receive message from WebSocket"""
        # Messages are received via the WebSocket connection handler
        # This method primarily handles client-side receiving
        if self.ws and not self.ws.closed:
            try:
                msg = await self.ws.receive()

                if msg.type == WSMsgType.TEXT:
                    data = json.loads(msg.data)

                    if data.get("type") == "mcp_message":
                        message_data = data.get("message", {})
                        return MCPMessage.from_dict(message_data)

            except Exception as e:
                self.logger.error(f"Error receiving WebSocket message: {e}")

        return None

    async def _heartbeat_loop(self):
        """Send periodic heartbeats to maintain connection"""
        while self.connected and self.ws and not self.ws.closed:
            try:
                heartbeat_msg = {
                    "type": "heartbeat",
                    "agent_name": self.agent_name,
                    "timestamp": asyncio.get_event_loop().time()
                }

                await self.ws.send_json(heartbeat_msg)
                self.last_heartbeat = asyncio.get_event_loop().time()

                await asyncio.sleep(self.heartbeat_interval)

            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in heartbeat loop: {e}")
                break

    async def _handle_health(self, request):
        """Handle health check requests"""
        health_data = {
            "status": "healthy" if self.connected else "unhealthy",
            "agent_name": self.agent_name,
            "transport": "websocket",
            "active_connections": len(self.server_ws_connections),
            "registered_agents": list(self.agent_connections.keys()),
            "timestamp": asyncio.get_event_loop().time()
        }

        return web.json_response(health_data)

    # Advanced WebSocket features

    async def send_to_agent(self, target_agent: str, message: MCPMessage) -> bool:
        """Send message to specific agent"""
        if target_agent in self.agent_connections:
            ws = self.agent_connections[target_agent]
            if not ws.closed:
                message_data = {
                    "type": "mcp_message",
                    "message": message.to_dict(),
                    "timestamp": asyncio.get_event_loop().time()
                }
                await ws.send_json(message_data)
                return True

        return False

    async def broadcast_message(self, message: MCPMessage):
        """Broadcast message to all connected agents"""
        message_data = {
            "type": "mcp_message",
            "message": message.to_dict(),
            "timestamp": asyncio.get_event_loop().time()
        }

        for agent_name, ws in self.agent_connections.items():
            if not ws.closed:
                try:
                    await ws.send_json(message_data)
                except Exception as e:
                    self.logger.error(f"Failed to broadcast to {agent_name}: {e}")

    async def get_connected_agents(self) -> list:
        """Get list of currently connected agents"""
        return list(self.agent_connections.keys())

    async def disconnect_agent(self, agent_name: str):
        """Disconnect specific agent"""
        if agent_name in self.agent_connections:
            ws = self.agent_connections[agent_name]
            if not ws.closed:
                await ws.close()
            self.agent_connections.pop(agent_name, None)
            self.connection_registry.pop(agent_name, None)
            self.logger.info(f"Disconnected agent: {agent_name}")

    async def monitor_connections(self):
        """Monitor and clean up dead connections"""
        while self.connected:
            try:
                # Check for closed connections
                dead_agents = []
                for agent_name, ws in self.agent_connections.items():
                    if ws.closed:
                        dead_agents.append(agent_name)

                # Remove dead connections
                for agent_name in dead_agents:
                    self.agent_connections.pop(agent_name, None)
                    self.connection_registry.pop(agent_name, None)
                    self.logger.info(f"Cleaned up dead connection for agent: {agent_name}")

                await asyncio.sleep(60)  # Check every minute

            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error monitoring connections: {e}")
                await asyncio.sleep(60)

    # Message queuing and reliability features

    async def queue_message(self, message: MCPMessage, priority: int = 1):
        """Queue message with priority for guaranteed delivery"""
        try:
            queue_item = {
                "message": message,
                "priority": priority,
                "queued_at": asyncio.get_event_loop().time(),
                "attempts": 0,
                "max_attempts": 3
            }

            await self._send_queue.put(queue_item)

        except Exception as e:
            self.logger.error(f"Failed to queue message: {e}")

    async def process_message_queue(self):
        """Process queued messages with retry logic"""
        while self.connected:
            try:
                queue_item = await self._send_queue.get()
                message = queue_item["message"]
                attempts = queue_item["attempts"]
                max_attempts = queue_item["max_attempts"]

                try:
                    await self._send_message_internal(message)
                    self.logger.debug(f"Successfully sent queued message: {message.id}")
                except Exception as e:
                    attempts += 1
                    if attempts < max_attempts:
                        # Re-queue with incremented attempts
                        queue_item["attempts"] = attempts
                        await self._send_queue.put(queue_item)
                        self.logger.warning(f"Failed to send message (attempt {attempts}/{max_attempts}): {e}")
                    else:
                        self.logger.error(f"Failed to send message after {max_attempts} attempts: {e}")

                self._send_queue.task_done()

            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error processing message queue: {e}")
                await asyncio.sleep(1)

    # Connection management features

    async def attempt_reconnection(self):
        """Attempt to reconnect after connection loss"""
        for attempt in range(self.max_reconnect_attempts):
            try:
                self.logger.info(f"Attempting reconnection {attempt + 1}/{self.max_reconnect_attempts}")
                await self._connect_as_client()
                self.logger.info("Successfully reconnected")
                return True
            except Exception as e:
                self.logger.warning(f"Reconnection attempt {attempt + 1} failed: {e}")
                if attempt < self.max_reconnect_attempts - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff

        self.logger.error("Failed to reconnect after maximum attempts")
        return False


# Test function for WebSocket transport
async def test_websocket_transport():
    """Test WebSocket transport functionality"""
    logger = logging.getLogger("test_websocket_transport")
    logger.info("Testing WebSocket Transport")

    try:
        # Create transport instance
        transport = WebSocketTransport("test-agent", "ws://localhost:8001")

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

            # Wait a bit for message processing
            await asyncio.sleep(2)

            # Test disconnection
            await transport.disconnect()
            logger.info("Transport disconnected")

        logger.info("WebSocket Transport test completed successfully")

    except Exception as e:
        logger.error(f"WebSocket Transport test failed: {e}")
        raise


if __name__ == "__main__":
    # Run test when module is executed directly
    asyncio.run(test_websocket_transport())
