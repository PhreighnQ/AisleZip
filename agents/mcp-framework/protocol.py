"""
Model Context Protocol (MCP) Implementation for GroceryOptima

This module provides the core MCP protocol implementation that enables
communication between different AI agents in the GroceryOptima system.

MCP Protocol Version: 1.0
Supports: Request/Response, Streaming, Pub/Sub patterns
"""

import json
import asyncio
import uuid
import logging
from typing import Dict, Any, Optional, List, Callable, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MessageType(Enum):
    """MCP Message Types"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"
    STREAM_START = "stream_start"
    STREAM_DATA = "stream_data"
    STREAM_END = "stream_end"


class ErrorCode(Enum):
    """Standard MCP Error Codes"""
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    SERVER_ERROR = -32000
    TIMEOUT_ERROR = -32001
    NETWORK_ERROR = -32002


@dataclass
class MCPMessage:
    """Base MCP Message Structure"""
    id: str
    type: MessageType
    method: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    timestamp: Optional[str] = None
    source_agent: Optional[str] = None
    target_agent: Optional[str] = None
    correlation_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow().isoformat() + 'Z'
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.correlation_id is None:
            self.correlation_id = self.id

    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary for serialization"""
        data = asdict(self)
        data['type'] = self.type.value
        if self.error and 'code' in self.error and isinstance(self.error['code'], ErrorCode):
            data['error']['code'] = self.error['code'].value
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MCPMessage':
        """Create message from dictionary"""
        data['type'] = MessageType(data['type'])
        if 'error' in data and data['error'] and 'code' in data['error']:
            data['error']['code'] = ErrorCode(data['error']['code'])
        return cls(**data)

    def to_json(self) -> str:
        """Convert message to JSON string"""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'MCPMessage':
        """Create message from JSON string"""
        return cls.from_dict(json.loads(json_str))


class MCPProtocol:
    """
    Core MCP Protocol Implementation

    Provides methods for creating, parsing, and handling MCP messages
    with support for request/response patterns, streaming, and error handling.
    """

    @staticmethod
    def create_request(method: str, params: Optional[Dict[str, Any]] = None,
                      source_agent: Optional[str] = None, target_agent: Optional[str] = None,
                      correlation_id: Optional[str] = None) -> MCPMessage:
        """Create a new MCP request message"""
        return MCPMessage(
            id=str(uuid.uuid4()),
            type=MessageType.REQUEST,
            method=method,
            params=params or {},
            source_agent=source_agent,
            target_agent=target_agent,
            correlation_id=correlation_id
        )

    @staticmethod
    def create_response(request_id: str, result: Any = None,
                       source_agent: Optional[str] = None, target_agent: Optional[str] = None,
                       correlation_id: Optional[str] = None) -> MCPMessage:
        """Create a response message for a request"""
        return MCPMessage(
            id=request_id,
            type=MessageType.RESPONSE,
            result=result,
            source_agent=source_agent,
            target_agent=target_agent,
            correlation_id=correlation_id
        )

    @staticmethod
    def create_error(request_id: str, error_code: ErrorCode, message: str,
                    data: Optional[Any] = None, source_agent: Optional[str] = None,
                    target_agent: Optional[str] = None, correlation_id: Optional[str] = None) -> MCPMessage:
        """Create an error response message"""
        return MCPMessage(
            id=request_id,
            type=MessageType.ERROR,
            error={
                'code': error_code,
                'message': message,
                'data': data
            },
            source_agent=source_agent,
            target_agent=target_agent,
            correlation_id=correlation_id
        )

    @staticmethod
    def create_notification(method: str, params: Optional[Dict[str, Any]] = None,
                           source_agent: Optional[str] = None, target_agent: Optional[str] = None) -> MCPMessage:
        """Create a notification message (no response expected)"""
        return MCPMessage(
            id=str(uuid.uuid4()),
            type=MessageType.NOTIFICATION,
            method=method,
            params=params or {},
            source_agent=source_agent,
            target_agent=target_agent
        )

    @staticmethod
    def create_stream_start(request_id: str, stream_id: str,
                           source_agent: Optional[str] = None, target_agent: Optional[str] = None,
                           correlation_id: Optional[str] = None) -> MCPMessage:
        """Create a stream start message"""
        return MCPMessage(
            id=request_id,
            type=MessageType.STREAM_START,
            params={'stream_id': stream_id},
            source_agent=source_agent,
            target_agent=target_agent,
            correlation_id=correlation_id
        )

    @staticmethod
    def create_stream_data(request_id: str, stream_id: str, data: Any,
                          source_agent: Optional[str] = None, target_agent: Optional[str] = None,
                          correlation_id: Optional[str] = None) -> MCPMessage:
        """Create a stream data message"""
        return MCPMessage(
            id=request_id,
            type=MessageType.STREAM_DATA,
            params={'stream_id': stream_id, 'data': data},
            source_agent=source_agent,
            target_agent=target_agent,
            correlation_id=correlation_id
        )

    @staticmethod
    def create_stream_end(request_id: str, stream_id: str,
                         source_agent: Optional[str] = None, target_agent: Optional[str] = None,
                         correlation_id: Optional[str] = None) -> MCPMessage:
        """Create a stream end message"""
        return MCPMessage(
            id=request_id,
            type=MessageType.STREAM_END,
            params={'stream_id': stream_id},
            source_agent=source_agent,
            target_agent=target_agent,
            correlation_id=correlation_id
        )


class MCPTransport:
    """
    Base class for MCP transport mechanisms

    Supports different transport protocols (HTTP, WebSocket, Redis Pub/Sub, etc.)
    """

    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.logger = logging.getLogger(f"{self.__class__.__name__}.{agent_name}")

    async def send_message(self, message: MCPMessage) -> bool:
        """Send an MCP message"""
        raise NotImplementedError("Subclasses must implement send_message")

    async def receive_message(self) -> Optional[MCPMessage]:
        """Receive an MCP message"""
        raise NotImplementedError("Subclasses must implement receive_message")

    async def connect(self) -> bool:
        """Establish connection"""
        raise NotImplementedError("Subclasses must implement connect")

    async def disconnect(self) -> bool:
        """Close connection"""
        raise NotImplementedError("Subclasses must implement disconnect")

    def is_connected(self) -> bool:
        """Check if transport is connected"""
        raise NotImplementedError("Subclasses must implement is_connected")


class MCPAgent:
    """
    Base class for MCP-compatible agents

    Provides common functionality for agent registration, message handling,
    and lifecycle management.
    """

    def __init__(self, name: str, capabilities: List[str] = None):
        self.name = name
        self.capabilities = capabilities or []
        self.transport: Optional[MCPTransport] = None
        self.running = False
        self.logger = logging.getLogger(f"MCPAgent.{name}")
        self.message_handlers: Dict[str, Callable] = {}
        self.pending_requests: Dict[str, asyncio.Future] = {}
        self.request_timeout = timedelta(seconds=30)

        # Register default message handlers
        self._register_default_handlers()

    def _register_default_handlers(self):
        """Register default message handlers"""
        self.register_handler("ping", self._handle_ping)
        self.register_handler("capabilities", self._handle_capabilities)
        self.register_handler("health", self._handle_health)

    def register_handler(self, method: str, handler: Callable):
        """Register a message handler for a specific method"""
        self.message_handlers[method] = handler
        self.logger.info(f"Registered handler for method: {method}")

    async def _handle_ping(self, message: MCPMessage) -> Any:
        """Handle ping requests"""
        return {"status": "pong", "timestamp": datetime.utcnow().isoformat() + 'Z'}

    async def _handle_capabilities(self, message: MCPMessage) -> Any:
        """Handle capabilities requests"""
        return {
            "agent_name": self.name,
            "capabilities": self.capabilities,
            "supported_methods": list(self.message_handlers.keys()),
            "version": "1.0"
        }

    async def _handle_health(self, message: MCPMessage) -> Any:
        """Handle health check requests"""
        return {
            "status": "healthy" if self.running else "unhealthy",
            "agent_name": self.name,
            "uptime": "unknown",  # Could be enhanced with actual uptime tracking
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

    async def handle_message(self, message: MCPMessage) -> Optional[MCPMessage]:
        """Handle incoming MCP message"""
        try:
            if message.type == MessageType.REQUEST:
                # Handle request messages
                if message.method in self.message_handlers:
                    handler = self.message_handlers[message.method]
                    try:
                        result = await handler(message)
                        return MCPProtocol.create_response(
                            request_id=message.id,
                            result=result,
                            source_agent=self.name,
                            target_agent=message.source_agent,
                            correlation_id=message.correlation_id
                        )
                    except Exception as e:
                        self.logger.error(f"Error handling method {message.method}: {e}")
                        return MCPProtocol.create_error(
                            request_id=message.id,
                            error_code=ErrorCode.INTERNAL_ERROR,
                            message=str(e),
                            source_agent=self.name,
                            target_agent=message.source_agent,
                            correlation_id=message.correlation_id
                        )
                else:
                    return MCPProtocol.create_error(
                        request_id=message.id,
                        error_code=ErrorCode.METHOD_NOT_FOUND,
                        message=f"Method not found: {message.method}",
                        source_agent=self.name,
                        target_agent=message.source_agent,
                        correlation_id=message.correlation_id
                    )

            elif message.type == MessageType.RESPONSE:
                # Handle response messages
                if message.id in self.pending_requests:
                    future = self.pending_requests.pop(message.id)
                    if message.error:
                        future.set_exception(Exception(f"MCP Error: {message.error.get('message', 'Unknown error')}"))
                    else:
                        future.set_result(message.result)
                else:
                    self.logger.warning(f"Received response for unknown request: {message.id}")

            elif message.type == MessageType.NOTIFICATION:
                # Handle notification messages (fire and forget)
                if message.method in self.message_handlers:
                    handler = self.message_handlers[message.method]
                    try:
                        await handler(message)
                    except Exception as e:
                        self.logger.error(f"Error handling notification {message.method}: {e}")

            elif message.type in [MessageType.STREAM_START, MessageType.STREAM_DATA, MessageType.STREAM_END]:
                # Handle streaming messages
                await self.handle_stream_message(message)

        except Exception as e:
            self.logger.error(f"Error processing message: {e}")
            if message.type == MessageType.REQUEST:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INTERNAL_ERROR,
                    message=str(e),
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                )

        return None

    async def handle_stream_message(self, message: MCPMessage):
        """Handle streaming messages - override in subclasses if needed"""
        self.logger.info(f"Received stream message: {message.type.value} for stream {message.params.get('stream_id', 'unknown')}")

    async def send_request(self, target_agent: str, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Send a request to another agent and wait for response"""
        if not self.transport:
            raise Exception("No transport configured")

        request = MCPProtocol.create_request(
            method=method,
            params=params,
            source_agent=self.name,
            target_agent=target_agent
        )

        # Create a future for the response
        future = asyncio.Future()
        self.pending_requests[request.id] = future

        # Send the request
        await self.transport.send_message(request)

        # Wait for response with timeout
        try:
            return await asyncio.wait_for(future, timeout=self.request_timeout.total_seconds())
        except asyncio.TimeoutError:
            # Remove from pending requests
            self.pending_requests.pop(request.id, None)
            raise Exception(f"Request timeout waiting for response from {target_agent}")

    async def send_notification(self, target_agent: str, method: str, params: Optional[Dict[str, Any]] = None):
        """Send a notification to another agent (no response expected)"""
        if not self.transport:
            raise Exception("No transport configured")

        notification = MCPProtocol.create_notification(
            method=method,
            params=params,
            source_agent=self.name,
            target_agent=target_agent
        )

        await self.transport.send_message(notification)

    async def start(self, transport: MCPTransport):
        """Start the agent with the given transport"""
        self.transport = transport
        self.running = True
        self.logger.info(f"Agent {self.name} started")

        # Connect transport
        await self.transport.connect()

        # Send registration notification
        await self.send_notification("agent-registry", "register", {
            "agent_name": self.name,
            "capabilities": self.capabilities,
            "supported_methods": list(self.message_handlers.keys())
        })

    async def stop(self):
        """Stop the agent"""
        self.running = False

        if self.transport:
            # Send unregistration notification
            try:
                await self.send_notification("agent-registry", "unregister", {
                    "agent_name": self.name
                })
            except Exception as e:
                self.logger.warning(f"Failed to send unregister notification: {e}")

            await self.transport.disconnect()

        self.logger.info(f"Agent {self.name} stopped")

    async def run_message_loop(self):
        """Main message processing loop"""
        if not self.transport:
            raise Exception("No transport configured")

        self.logger.info(f"Starting message loop for agent {self.name}")

        while self.running:
            try:
                # Receive message
                message = await self.transport.receive_message()
                if message:
                    # Handle message
                    response = await self.handle_message(message)
                    if response:
                        await self.transport.send_message(response)

            except Exception as e:
                self.logger.error(f"Error in message loop: {e}")
                await asyncio.sleep(1)  # Prevent tight error loop

    def get_status(self) -> Dict[str, Any]:
        """Get agent status information"""
        return {
            "name": self.name,
            "running": self.running,
            "capabilities": self.capabilities,
            "supported_methods": list(self.message_handlers.keys()),
            "pending_requests": len(self.pending_requests),
            "transport_connected": self.transport.is_connected() if self.transport else False
        }


# Example usage and testing utilities
async def example_agent_interaction():
    """Example of how agents interact using MCP"""

    # This would be used for testing and documentation
    logger.info("MCP Protocol example interaction")

    # Create a request message
    request = MCPProtocol.create_request(
        method="parse_grocery_list",
        params={"text": "I need milk, bread, and eggs"},
        source_agent="frontend",
        target_agent="item-parser"
    )

    logger.info(f"Created request: {request.to_json()}")

    # Simulate response
    response = MCPProtocol.create_response(
        request_id=request.id,
        result={"items": ["milk", "bread", "eggs"]},
        source_agent="item-parser",
        target_agent="frontend",
        correlation_id=request.correlation_id
    )

    logger.info(f"Created response: {response.to_json()}")


if __name__ == "__main__":
    # Run example when module is executed directly
    asyncio.run(example_agent_interaction())
