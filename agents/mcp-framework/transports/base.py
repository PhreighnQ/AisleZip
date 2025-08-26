"""
Base Transport Classes for MCP Communication

This module defines the base transport interface and common functionality
for different MCP transport mechanisms.
"""

import asyncio
import logging
from typing import Optional
from abc import ABC, abstractmethod

from ..protocol import MCPMessage, MCPTransport


class AsyncMCPTransport(MCPTransport, ABC):
    """
    Enhanced MCP Transport with async support

    Base class for transport mechanisms that support async operations.
    """

    def __init__(self, agent_name: str):
        super().__init__(agent_name)
        self._connected = False
        self._message_queue = asyncio.Queue()
        self._send_queue = asyncio.Queue()
        self._background_tasks = set()

    @property
    def connected(self) -> bool:
        """Check if transport is connected"""
        return self._connected

    def is_connected(self) -> bool:
        """Override base method"""
        return self.connected

    async def connect(self) -> bool:
        """Connect with async support"""
        try:
            await self._connect()
            self._connected = True
            self.logger.info(f"Transport connected for agent {self.agent_name}")

            # Start background tasks
            self._start_background_tasks()

            return True
        except Exception as e:
            self.logger.error(f"Failed to connect transport: {e}")
            return False

    async def disconnect(self) -> bool:
        """Disconnect with async support"""
        try:
            # Stop background tasks
            self._stop_background_tasks()

            await self._disconnect()
            self._connected = False
            self.logger.info(f"Transport disconnected for agent {self.agent_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to disconnect transport: {e}")
            return False

    async def send_message(self, message: MCPMessage) -> bool:
        """Send message with async support"""
        if not self.connected:
            self.logger.warning("Cannot send message: transport not connected")
            return False

        try:
            await self._send_queue.put(message)
            return True
        except Exception as e:
            self.logger.error(f"Failed to queue message for sending: {e}")
            return False

    async def receive_message(self) -> Optional[MCPMessage]:
        """Receive message with async support"""
        try:
            return await self._message_queue.get()
        except Exception as e:
            self.logger.error(f"Failed to receive message: {e}")
            return None

    def _start_background_tasks(self):
        """Start background processing tasks"""
        # Start sender task
        sender_task = asyncio.create_task(self._process_send_queue())
        self._background_tasks.add(sender_task)
        sender_task.add_done_callback(self._background_tasks.discard)

        # Start receiver task
        receiver_task = asyncio.create_task(self._process_receive_queue())
        self._background_tasks.add(receiver_task)
        receiver_task.add_done_callback(self._background_tasks.discard)

    def _stop_background_tasks(self):
        """Stop background processing tasks"""
        for task in self._background_tasks:
            task.cancel()

        # Wait for tasks to complete
        if self._background_tasks:
            asyncio.gather(*self._background_tasks, return_exceptions=True)

    async def _process_send_queue(self):
        """Process messages to be sent"""
        while self.connected:
            try:
                message = await self._send_queue.get()
                await self._send_message_internal(message)
                self._send_queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error processing send queue: {e}")
                await asyncio.sleep(1)

    async def _process_receive_queue(self):
        """Process received messages"""
        while self.connected:
            try:
                message = await self._receive_message_internal()
                if message:
                    await self._message_queue.put(message)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error processing receive queue: {e}")
                await asyncio.sleep(1)

    @abstractmethod
    async def _connect(self):
        """Internal connect method - must be implemented by subclasses"""
        pass

    @abstractmethod
    async def _disconnect(self):
        """Internal disconnect method - must be implemented by subclasses"""
        pass

    @abstractmethod
    async def _send_message_internal(self, message: MCPMessage):
        """Internal send message method - must be implemented by subclasses"""
        pass

    @abstractmethod
    async def _receive_message_internal(self) -> Optional[MCPMessage]:
        """Internal receive message method - must be implemented by subclasses"""
        pass


class MessageRouter:
    """
    Message router for directing messages to appropriate agents

    Provides routing logic based on agent names, capabilities, and message types.
    """

    def __init__(self):
        self.logger = logging.getLogger("MessageRouter")
        self.routes: dict = {}
        self.agent_locations: dict = {}

    def register_agent(self, agent_name: str, transport_info: dict):
        """Register an agent with its transport information"""
        self.agent_locations[agent_name] = transport_info
        self.logger.info(f"Registered agent {agent_name} with transport info: {transport_info}")

    def unregister_agent(self, agent_name: str):
        """Unregister an agent"""
        self.agent_locations.pop(agent_name, None)
        self.logger.info(f"Unregistered agent {agent_name}")

    def get_agent_location(self, agent_name: str) -> Optional[dict]:
        """Get transport information for an agent"""
        return self.agent_locations.get(agent_name)

    def list_agents(self) -> list:
        """List all registered agents"""
        return list(self.agent_locations.keys())

    def route_message(self, message: MCPMessage) -> Optional[str]:
        """Determine the best route for a message"""
        if message.target_agent and message.target_agent in self.agent_locations:
            return message.target_agent

        # Implement routing logic based on message content
        # This could be enhanced with capability-based routing
        return message.target_agent


class TransportFactory:
    """
    Factory for creating transport instances

    Provides a centralized way to create different types of transports
    with consistent configuration.
    """

    @staticmethod
    def create_redis_transport(agent_name: str, redis_url: str = "redis://localhost:6379") -> 'RedisTransport':
        """Create a Redis-based transport"""
        from .redis_transport import RedisTransport
        return RedisTransport(agent_name, redis_url)

    @staticmethod
    def create_http_transport(agent_name: str, base_url: str = "http://localhost:8000") -> 'HTTPTransport':
        """Create an HTTP-based transport"""
        from .http_transport import HTTPTransport
        return HTTPTransport(agent_name, base_url)

    @staticmethod
    def create_websocket_transport(agent_name: str, ws_url: str = "ws://localhost:8000") -> 'WebSocketTransport':
        """Create a WebSocket-based transport"""
        from .websocket_transport import WebSocketTransport
        return WebSocketTransport(agent_name, ws_url)

    @staticmethod
    def create_transport(agent_name: str, transport_type: str = "redis", **kwargs) -> MCPTransport:
        """Create a transport based on type"""
        if transport_type == "redis":
            return TransportFactory.create_redis_transport(agent_name, **kwargs)
        elif transport_type == "http":
            return TransportFactory.create_http_transport(agent_name, **kwargs)
        elif transport_type == "websocket":
            return TransportFactory.create_websocket_transport(agent_name, **kwargs)
        else:
            raise ValueError(f"Unknown transport type: {transport_type}")


# Health monitoring for transports
class TransportHealthMonitor:
    """
    Health monitor for transport connections

    Monitors transport health and handles reconnections.
    """

    def __init__(self, transport: AsyncMCPTransport, check_interval: int = 30):
        self.transport = transport
        self.check_interval = check_interval
        self.logger = logging.getLogger(f"TransportHealthMonitor.{transport.agent_name}")
        self._monitoring = False
        self._monitor_task: Optional[asyncio.Task] = None

    async def start_monitoring(self):
        """Start health monitoring"""
        if self._monitoring:
            return

        self._monitoring = True
        self._monitor_task = asyncio.create_task(self._monitor_loop())
        self.logger.info("Started transport health monitoring")

    async def stop_monitoring(self):
        """Stop health monitoring"""
        if not self._monitoring:
            return

        self._monitoring = False
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass

        self.logger.info("Stopped transport health monitoring")

    async def _monitor_loop(self):
        """Main monitoring loop"""
        while self._monitoring:
            try:
                if not self.transport.is_connected():
                    self.logger.warning("Transport not connected, attempting reconnection")
                    await self.transport.connect()

                await asyncio.sleep(self.check_interval)

            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in health monitoring loop: {e}")
                await asyncio.sleep(self.check_interval)
