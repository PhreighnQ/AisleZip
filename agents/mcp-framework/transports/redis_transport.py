"""
Redis-based Transport for MCP Communication

This module provides a Redis Pub/Sub transport mechanism for MCP agents.
It supports both direct messaging and pub/sub patterns for agent communication.
"""

import json
import asyncio
import logging
from typing import Optional, Dict, Any, Callable
import redis.asyncio as redis

from ..protocol import MCPMessage
from .base import AsyncMCPTransport


class RedisTransport(AsyncMCPTransport):
    """
    Redis-based MCP Transport

    Uses Redis Pub/Sub for agent communication with support for:
    - Direct agent-to-agent messaging
    - Broadcast messaging
    - Message queuing and persistence
    - Health monitoring and reconnection
    """

    def __init__(self, agent_name: str, redis_url: str = "redis://localhost:6379",
                 channel_prefix: str = "mcp:", message_ttl: int = 3600):
        super().__init__(agent_name)
        self.redis_url = redis_url
        self.channel_prefix = channel_prefix
        self.message_ttl = message_ttl
        self.redis: Optional[redis.Redis] = None
        self.pubsub: Optional[redis.Redis.pubsub] = None
        self.agent_channel = f"{channel_prefix}agent:{agent_name}"
        self.broadcast_channel = f"{channel_prefix}broadcast"
        self.registry_channel = f"{channel_prefix}registry"
        self._subscribed_channels = set()

        # Message handlers for different channel types
        self._channel_handlers: Dict[str, Callable] = {}

    async def _connect(self):
        """Connect to Redis and set up pub/sub"""
        try:
            # Connect to Redis
            self.redis = redis.from_url(self.redis_url, decode_responses=True)
            await self.redis.ping()

            # Create pub/sub object
            self.pubsub = self.redis.pubsub()

            # Register channel handlers
            self._setup_channel_handlers()

            # Subscribe to channels
            await self._subscribe_to_channels()

            self.logger.info(f"Connected to Redis and subscribed to channels for agent {self.agent_name}")

        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            raise

    async def _disconnect(self):
        """Disconnect from Redis and clean up"""
        try:
            if self.pubsub:
                # Unsubscribe from all channels
                if self._subscribed_channels:
                    await self.pubsub.unsubscribe(*self._subscribed_channels)
                await self.pubsub.close()

            if self.redis:
                await self.redis.close()

            self.logger.info(f"Disconnected from Redis for agent {self.agent_name}")

        except Exception as e:
            self.logger.error(f"Error during Redis disconnect: {e}")

    def _setup_channel_handlers(self):
        """Set up handlers for different channel types"""
        self._channel_handlers = {
            self.agent_channel: self._handle_direct_message,
            self.broadcast_channel: self._handle_broadcast_message,
            self.registry_channel: self._handle_registry_message,
        }

    async def _subscribe_to_channels(self):
        """Subscribe to relevant channels"""
        channels_to_subscribe = [
            self.agent_channel,
            self.broadcast_channel,
            self.registry_channel
        ]

        await self.pubsub.subscribe(*channels_to_subscribe)
        self._subscribed_channels.update(channels_to_subscribe)

        self.logger.info(f"Subscribed to channels: {channels_to_subscribe}")

    async def _send_message_internal(self, message: MCPMessage):
        """Send message via Redis"""
        try:
            message_json = message.to_json()

            # Store message for potential redelivery
            message_key = f"{self.channel_prefix}messages:{message.id}"
            await self.redis.setex(message_key, self.message_ttl, message_json)

            # Determine target channel
            if message.target_agent:
                target_channel = f"{self.channel_prefix}agent:{message.target_agent}"
            else:
                # Broadcast message
                target_channel = self.broadcast_channel

            # Publish message
            await self.redis.publish(target_channel, message_json)

            self.logger.debug(f"Sent message {message.id} to channel {target_channel}")

        except Exception as e:
            self.logger.error(f"Failed to send message via Redis: {e}")
            raise

    async def _receive_message_internal(self) -> Optional[MCPMessage]:
        """Receive message from Redis pub/sub"""
        try:
            # Get message from pub/sub
            message_data = await self.pubsub.get_message(ignore_subscribe_messages=True)

            if message_data:
                channel = message_data['channel']
                message_json = message_data['data']

                # Parse message
                message_dict = json.loads(message_json)
                message = MCPMessage.from_dict(message_dict)

                # Handle message based on channel
                if channel in self._channel_handlers:
                    handler = self._channel_handlers[channel]
                    await handler(message)
                else:
                    self.logger.warning(f"No handler for channel: {channel}")

                return message

        except Exception as e:
            self.logger.error(f"Failed to receive message from Redis: {e}")

        return None

    async def _handle_direct_message(self, message: MCPMessage):
        """Handle direct messages to this agent"""
        self.logger.debug(f"Received direct message: {message.id}")

        # Acknowledge receipt if it's a request
        if message.type.value == "request":
            await self._send_acknowledgment(message)

    async def _handle_broadcast_message(self, message: MCPMessage):
        """Handle broadcast messages"""
        self.logger.debug(f"Received broadcast message: {message.id}")

        # Process broadcast message
        # Implementation depends on specific broadcast message types

    async def _handle_registry_message(self, message: MCPMessage):
        """Handle registry-related messages"""
        self.logger.debug(f"Received registry message: {message.id}")

        # Handle agent registration/discovery messages
        if message.method == "agent_discovery":
            await self._handle_agent_discovery(message)

    async def _send_acknowledgment(self, request_message: MCPMessage):
        """Send acknowledgment for received request"""
        try:
            ack_message = MCPMessage(
                id=f"ack-{request_message.id}",
                type=MessageType.RESPONSE,
                result={"acknowledged": True, "timestamp": asyncio.get_event_loop().time()},
                source_agent=self.agent_name,
                target_agent=request_message.source_agent,
                correlation_id=request_message.correlation_id
            )

            await self._send_message_internal(ack_message)

        except Exception as e:
            self.logger.error(f"Failed to send acknowledgment: {e}")

    async def _handle_agent_discovery(self, message: MCPMessage):
        """Handle agent discovery requests"""
        if message.method == "discover_agents":
            # Respond with agent information
            response = MCPMessage(
                id=f"response-{message.id}",
                type=MessageType.RESPONSE,
                result={
                    "agent_name": self.agent_name,
                    "status": "active",
                    "timestamp": asyncio.get_event_loop().time()
                },
                source_agent=self.agent_name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            )

            await self._send_message_internal(response)

    # Additional Redis-specific methods

    async def store_message_history(self, agent_name: str, message: MCPMessage):
        """Store message in history for an agent"""
        try:
            history_key = f"{self.channel_prefix}history:{agent_name}"
            message_data = {
                "message_id": message.id,
                "timestamp": message.timestamp,
                "type": message.type.value,
                "method": message.method,
                "source_agent": message.source_agent,
                "target_agent": message.target_agent
            }

            await self.redis.lpush(history_key, json.dumps(message_data))
            await self.redis.ltrim(history_key, 0, 99)  # Keep last 100 messages

        except Exception as e:
            self.logger.error(f"Failed to store message history: {e}")

    async def get_message_history(self, agent_name: str, limit: int = 10) -> list:
        """Get message history for an agent"""
        try:
            history_key = f"{self.channel_prefix}history:{agent_name}"
            messages = await self.redis.lrange(history_key, 0, limit - 1)

            history = []
            for msg_json in messages:
                history.append(json.loads(msg_json))

            return history

        except Exception as e:
            self.logger.error(f"Failed to get message history: {e}")
            return []

    async def publish_event(self, event_type: str, event_data: Dict[str, Any]):
        """Publish an event to the event channel"""
        try:
            event_channel = f"{self.channel_prefix}events"
            event_message = {
                "event_type": event_type,
                "event_data": event_data,
                "source_agent": self.agent_name,
                "timestamp": asyncio.get_event_loop().time()
            }

            await self.redis.publish(event_channel, json.dumps(event_message))

        except Exception as e:
            self.logger.error(f"Failed to publish event: {e}")

    async def get_agent_status(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get status information for an agent"""
        try:
            status_key = f"{self.channel_prefix}status:{agent_name}"
            status_data = await self.redis.get(status_key)

            if status_data:
                return json.loads(status_data)

        except Exception as e:
            self.logger.error(f"Failed to get agent status: {e}")

        return None

    async def update_agent_status(self, status_data: Dict[str, Any]):
        """Update status information for this agent"""
        try:
            status_key = f"{self.channel_prefix}status:{self.agent_name}"
            status_data["timestamp"] = asyncio.get_event_loop().time()

            await self.redis.setex(status_key, 300, json.dumps(status_data))  # 5 minute TTL

        except Exception as e:
            self.logger.error(f"Failed to update agent status: {e}")

    async def get_active_agents(self) -> list:
        """Get list of active agents"""
        try:
            active_agents = []
            status_pattern = f"{self.channel_prefix}status:*"

            keys = await self.redis.keys(status_pattern)

            for key in keys:
                agent_name = key.replace(f"{self.channel_prefix}status:", "")
                status = await self.get_agent_status(agent_name)
                if status:
                    active_agents.append({
                        "name": agent_name,
                        "status": status
                    })

            return active_agents

        except Exception as e:
            self.logger.error(f"Failed to get active agents: {e}")
            return []

    async def send_heartbeat(self):
        """Send heartbeat to indicate agent is alive"""
        try:
            heartbeat_key = f"{self.channel_prefix}heartbeat:{self.agent_name}"
            heartbeat_data = {
                "agent_name": self.agent_name,
                "timestamp": asyncio.get_event_loop().time(),
                "status": "alive"
            }

            await self.redis.setex(heartbeat_key, 60, json.dumps(heartbeat_data))  # 1 minute TTL

        except Exception as e:
            self.logger.error(f"Failed to send heartbeat: {e}")

    async def check_agent_heartbeat(self, agent_name: str) -> bool:
        """Check if an agent is sending heartbeats"""
        try:
            heartbeat_key = f"{self.channel_prefix}heartbeat:{agent_name}"
            heartbeat_data = await self.redis.get(heartbeat_key)

            if heartbeat_data:
                heartbeat = json.loads(heartbeat_data)
                current_time = asyncio.get_event_loop().time()
                time_diff = current_time - heartbeat.get("timestamp", 0)

                # Consider agent alive if heartbeat is less than 2 minutes old
                return time_diff < 120

        except Exception as e:
            self.logger.error(f"Failed to check agent heartbeat: {e}")

        return False

    # Message queue methods for reliability

    async def queue_message(self, message: MCPMessage, queue_name: str = "default"):
        """Queue a message for processing"""
        try:
            queue_key = f"{self.channel_prefix}queue:{queue_name}"
            message_data = {
                "message": message.to_dict(),
                "queued_at": asyncio.get_event_loop().time(),
                "attempts": 0
            }

            await self.redis.lpush(queue_key, json.dumps(message_data))

        except Exception as e:
            self.logger.error(f"Failed to queue message: {e}")

    async def dequeue_message(self, queue_name: str = "default") -> Optional[MCPMessage]:
        """Dequeue a message for processing"""
        try:
            queue_key = f"{self.channel_prefix}queue:{queue_name}"
            message_data_json = await self.redis.rpop(queue_key)

            if message_data_json:
                message_data = json.loads(message_data_json)
                message_dict = message_data["message"]

                # Increment attempts
                message_data["attempts"] += 1
                message_data["last_attempt"] = asyncio.get_event_loop().time()

                # Re-queue if attempts < max_attempts
                max_attempts = 3
                if message_data["attempts"] < max_attempts:
                    await self.redis.lpush(queue_key, json.dumps(message_data))
                else:
                    # Move to dead letter queue
                    dlq_key = f"{self.channel_prefix}dlq:{queue_name}"
                    await self.redis.lpush(dlq_key, message_data_json)

                return MCPMessage.from_dict(message_dict)

        except Exception as e:
            self.logger.error(f"Failed to dequeue message: {e}")

        return None

    async def get_queue_length(self, queue_name: str = "default") -> int:
        """Get the length of a message queue"""
        try:
            queue_key = f"{self.channel_prefix}queue:{queue_name}"
            return await self.redis.llen(queue_key)
        except Exception as e:
            self.logger.error(f"Failed to get queue length: {e}")
            return 0


# Test function for Redis transport
async def test_redis_transport():
    """Test Redis transport functionality"""
    logger = logging.getLogger("test_redis_transport")
    logger.info("Testing Redis Transport")

    try:
        # Create transport instance
        transport = RedisTransport("test-agent", "redis://localhost:6379")

        # Test connection
        connected = await transport.connect()
        logger.info(f"Transport connected: {connected}")

        if connected:
            # Test message sending
            from ..protocol import MCPProtocol, MessageType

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

        logger.info("Redis Transport test completed successfully")

    except Exception as e:
        logger.error(f"Redis Transport test failed: {e}")
        raise


if __name__ == "__main__":
    # Run test when module is executed directly
    asyncio.run(test_redis_transport())
