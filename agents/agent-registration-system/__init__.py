"""
Agent Registration System for GroceryOptima

This module provides a comprehensive agent registration and discovery system
that manages agent metadata, capabilities, health status, and routing information
in PostgreSQL. It enables dynamic agent discovery, load balancing, and health monitoring.
"""

import asyncio
import logging
import json
import uuid
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from contextlib import asynccontextmanager
import hashlib
import secrets

# Database imports
import asyncpg
import psycopg2
from psycopg2.extras import RealDictCursor

# Import MCP Framework
from ..mcp-framework import (
    MCPProtocol, MCPMessage, MessageType, ErrorCode,
    BaseAgent, AgentConfig, AgentType
)

__version__ = "1.0.0"
__author__ = "GroceryOptima Team"
__description__ = "Agent registration and discovery system for GroceryOptima"

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentStatus(Enum):
    """Agent registration status"""
    REGISTERED = "registered"
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    MAINTENANCE = "maintenance"
    DEPRECATED = "deprecated"


class HealthStatus(Enum):
    """Agent health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class AgentCapability(Enum):
    """Standard agent capabilities"""
    ITEM_PARSING = "item_parsing"
    CATALOG_MATCHING = "catalog_matching"
    PRICE_AVAILABILITY = "price_availability"
    ROUTING_COST = "routing_cost"
    MULTI_STORE_OPTIMIZATION = "multi_store_optimization"
    STORE_INTEGRATION = "store_integration"
    ORCHESTRATION = "orchestration"
    WORKFLOW_MANAGEMENT = "workflow_management"
    DATA_PROCESSING = "data_processing"
    ANALYTICS = "analytics"


@dataclass
class AgentMetadata:
    """Agent metadata and configuration"""
    agent_id: str
    name: str
    type: AgentType
    version: str
    description: str
    capabilities: List[str]
    endpoints: Dict[str, str]  # endpoint_name -> url
    configuration: Dict[str, Any]
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    # System fields
    registered_at: Optional[datetime] = None
    last_updated: Optional[datetime] = None
    registered_by: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        data = asdict(self)
        # Convert enums to values
        data['type'] = self.type.value
        # Convert datetime objects to ISO format
        if self.registered_at:
            data['registered_at'] = self.registered_at.isoformat()
        if self.last_updated:
            data['last_updated'] = self.last_updated.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentMetadata':
        """Create from dictionary (database record)"""
        # Convert string back to enum
        data['type'] = AgentType(data['type'])
        # Convert ISO strings back to datetime
        if data.get('registered_at'):
            data['registered_at'] = datetime.fromisoformat(data['registered_at'])
        if data.get('last_updated'):
            data['last_updated'] = datetime.fromisoformat(data['last_updated'])
        return cls(**data)


@dataclass
class AgentInstance:
    """Agent instance information"""
    instance_id: str
    agent_id: str
    host: str
    port: int
    status: AgentStatus = AgentStatus.REGISTERED
    health_status: HealthStatus = HealthStatus.UNKNOWN
    load_score: float = 0.0  # 0.0 (idle) to 1.0 (fully loaded)

    # Connection details
    protocol: str = "http"
    api_key: Optional[str] = None
    jwt_token: Optional[str] = None

    # Health monitoring
    last_health_check: Optional[datetime] = None
    consecutive_failures: int = 0
    total_requests: int = 0
    successful_requests: int = 0

    # System fields
    registered_at: Optional[datetime] = None
    last_updated: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        data = asdict(self)
        # Convert enums to values
        data['status'] = self.status.value
        data['health_status'] = self.health_status.value
        # Convert datetime objects to ISO format
        if self.registered_at:
            data['registered_at'] = self.registered_at.isoformat()
        if self.last_updated:
            data['last_updated'] = self.last_updated.isoformat()
        if self.last_health_check:
            data['last_health_check'] = self.last_health_check.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentInstance':
        """Create from dictionary (database record)"""
        # Convert string back to enum
        data['status'] = AgentStatus(data['status'])
        data['health_status'] = HealthStatus(data['health_status'])
        # Convert ISO strings back to datetime
        for field in ['registered_at', 'last_updated', 'last_health_check']:
            if data.get(field):
                data[field] = datetime.fromisoformat(data[field])
        return cls(**data)

    @property
    def base_url(self) -> str:
        """Get the base URL for this agent instance"""
        return f"{self.protocol}://{self.host}:{self.port}"

    @property
    def health_score(self) -> float:
        """Calculate health score (0.0 to 1.0)"""
        if self.health_status == HealthStatus.HEALTHY:
            return 1.0
        elif self.health_status == HealthStatus.DEGRADED:
            return 0.5
        elif self.health_status == HealthStatus.UNHEALTHY:
            return 0.0
        else:
            return 0.0

    @property
    def success_rate(self) -> float:
        """Calculate request success rate"""
        if self.total_requests == 0:
            return 1.0
        return self.successful_requests / self.total_requests


@dataclass
class HealthCheckResult:
    """Result of an agent health check"""
    instance_id: str
    agent_id: str
    status: HealthStatus
    response_time: float  # seconds
    error_message: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)
    checked_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        data = asdict(self)
        data['status'] = self.status.value
        data['checked_at'] = self.checked_at.isoformat()
        return data


@dataclass
class AgentMetrics:
    """Agent performance metrics"""
    agent_id: str
    instance_id: str
    metric_name: str
    metric_value: Union[int, float]
    unit: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    labels: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


class DatabaseConnection:
    """Database connection manager for agent registration"""

    def __init__(self, config):
        self.config = config
        self.pool: Optional[asyncpg.Pool] = None
        self.sync_connection = None

    async def initialize(self):
        """Initialize database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                host=self.config.db_host,
                port=self.config.db_port,
                database=self.config.db_name,
                user=self.config.db_user,
                password=self.config.db_password,
                min_size=self.config.pool_min_size,
                max_size=self.config.pool_max_size,
                command_timeout=self.config.command_timeout,
                server_settings={'application_name': 'agent-registration-system'}
            )
            logger.info("Database connection pool initialized")
        except Exception as e:
            logger.error(f"Failed to initialize database connection pool: {e}")
            raise

    async def close(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Database connection pool closed")

    @asynccontextmanager
    async def get_connection(self):
        """Get database connection from pool"""
        if not self.pool:
            raise Exception("Database connection pool not initialized")

        async with self.pool.acquire() as connection:
            yield connection

    def get_sync_connection(self):
        """Get synchronous database connection"""
        if not self.sync_connection:
            self.sync_connection = psycopg2.connect(
                host=self.config.db_host,
                port=self.config.db_port,
                database=self.config.db_name,
                user=self.config.db_user,
                password=self.config.db_password
            )
            self.sync_connection.autocommit = True
        return self.sync_connection


class AgentRegistry:
    """
    Agent Registry for managing agent registration, discovery, and health monitoring
    """

    def __init__(self, config):
        self.config = config
        self.db = DatabaseConnection(config)
        self.cache: Dict[str, Any] = {}
        self.health_monitor_task: Optional[asyncio.Task] = None

        # Initialize MCP message handlers
        self.message_handlers = {
            'register_agent': self.register_agent_handler,
            'unregister_agent': self.unregister_agent_handler,
            'update_agent_status': self.update_agent_status_handler,
            'discover_agents': self.discover_agents_handler,
            'get_agent_health': self.get_agent_health_handler,
            'get_agent_metrics': self.get_agent_metrics_handler,
            'report_health': self.report_health_handler,
            'report_metrics': self.report_metrics_handler
        }

    async def initialize(self):
        """Initialize the agent registry"""
        await self.db.initialize()

        # Ensure database schema exists
        await self._ensure_schema()

        # Start health monitoring
        if self.config.enable_health_monitoring:
            self.health_monitor_task = asyncio.create_task(self._health_monitoring_loop())

        logger.info("Agent Registry initialized")

    async def close(self):
        """Close the agent registry"""
        if self.health_monitor_task:
            self.health_monitor_task.cancel()
            try:
                await self.health_monitor_task
            except asyncio.CancelledError:
                pass

        await self.db.close()
        logger.info("Agent Registry closed")

    async def _ensure_schema(self):
        """Ensure database schema exists"""
        schema_sql = """
        -- Create schema if it doesn't exist
        CREATE SCHEMA IF NOT EXISTS agents;

        -- Create agent status and health status types
        DO $$ BEGIN
            CREATE TYPE agents.agent_status AS ENUM ('registered', 'active', 'inactive', 'suspended', 'maintenance', 'deprecated');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;

        DO $$ BEGIN
            CREATE TYPE agents.health_status AS ENUM ('healthy', 'degraded', 'unhealthy', 'unknown');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;

        -- Create registry table
        CREATE TABLE IF NOT EXISTS agents.registry (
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

        -- Create instances table
        CREATE TABLE IF NOT EXISTS agents.instances (
            instance_id VARCHAR(255) PRIMARY KEY,
            agent_id VARCHAR(255) NOT NULL REFERENCES agents.registry(agent_id) ON DELETE CASCADE,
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
            last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            UNIQUE(agent_id, host, port)
        );

        -- Create health checks table
        CREATE TABLE IF NOT EXISTS agents.health_checks (
            id SERIAL PRIMARY KEY,
            instance_id VARCHAR(255) NOT NULL REFERENCES agents.instances(instance_id) ON DELETE CASCADE,
            agent_id VARCHAR(255) NOT NULL,
            status agents.health_status NOT NULL,
            response_time REAL NOT NULL,
            error_message TEXT,
            details JSONB DEFAULT '{}'::jsonb,
            checked_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );

        -- Create metrics table
        CREATE TABLE IF NOT EXISTS agents.metrics (
            id SERIAL PRIMARY KEY,
            agent_id VARCHAR(255) NOT NULL,
            instance_id VARCHAR(255) NOT NULL REFERENCES agents.instances(instance_id) ON DELETE CASCADE,
            metric_name VARCHAR(255) NOT NULL,
            metric_value REAL NOT NULL,
            unit VARCHAR(50) NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            labels JSONB DEFAULT '{}'::jsonb
        );

        -- Create indexes for performance
        CREATE INDEX IF NOT EXISTS idx_registry_type ON agents.registry(type);
        CREATE INDEX IF NOT EXISTS idx_registry_capabilities ON agents.registry USING GIN(capabilities);
        CREATE INDEX IF NOT EXISTS idx_registry_tags ON agents.registry USING GIN(tags);
        CREATE INDEX IF NOT EXISTS idx_instances_agent_id ON agents.instances(agent_id);
        CREATE INDEX IF NOT EXISTS idx_instances_status ON agents.instances(status);
        CREATE INDEX IF NOT EXISTS idx_instances_health ON agents.instances(health_status);
        CREATE INDEX IF NOT EXISTS idx_health_checks_instance_id ON agents.health_checks(instance_id);
        CREATE INDEX IF NOT EXISTS idx_health_checks_checked_at ON agents.health_checks(checked_at);
        CREATE INDEX IF NOT EXISTS idx_metrics_agent_id ON agents.metrics(agent_id);
        CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON agents.metrics(timestamp);
        CREATE INDEX IF NOT EXISTS idx_metrics_name ON agents.metrics(metric_name);

        -- Create updated_at trigger function
        CREATE OR REPLACE FUNCTION agents.update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.last_updated = NOW();
            RETURN NEW;
        END;
        $$ language 'plpgsql';

        -- Create triggers for updated_at
        DROP TRIGGER IF EXISTS update_registry_updated_at ON agents.registry;
        CREATE TRIGGER update_registry_updated_at
            BEFORE UPDATE ON agents.registry
            FOR EACH ROW EXECUTE FUNCTION agents.update_updated_at_column();

        DROP TRIGGER IF EXISTS update_instances_updated_at ON agents.instances;
        CREATE TRIGGER update_instances_updated_at
            BEFORE UPDATE ON agents.instances
            FOR EACH ROW EXECUTE FUNCTION agents.update_updated_at_column();

        -- Insert default agent records if they don't exist
        INSERT INTO agents.registry (agent_id, name, type, version, description, capabilities, endpoints, configuration)
        VALUES
            ('item-parser-agent', 'Item Parser Agent', 'SPECIALIZED', '1.0.0', 'NLP-powered grocery list parsing',
             '["item_parsing", "data_processing"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 30}'::jsonb),
            ('catalog-matching-agent', 'Catalog Matching Agent', 'SPECIALIZED', '1.0.0', 'Fuzzy product matching across stores',
             '["catalog_matching", "data_processing"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 45}'::jsonb),
            ('price-availability-agent', 'Price & Availability Agent', 'SPECIALIZED', '1.0.0', 'Real-time pricing and stock checking',
             '["price_availability", "data_processing"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 30}'::jsonb),
            ('routing-cost-agent', 'Routing & Cost Agent', 'SPECIALIZED', '1.0.0', 'Multi-stop route optimization',
             '["routing_cost", "data_processing"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 60}'::jsonb),
            ('multi-store-optimization-agent', 'Multi-Store Optimization Agent', 'SPECIALIZED', '1.0.0', 'Combinatorial shopping optimization',
             '["multi_store_optimization", "analytics"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 90}'::jsonb),
            ('store-integration-agent', 'Store Integration Agent', 'SPECIALIZED', '1.0.0', 'Cart management and order placement',
             '["store_integration", "data_processing"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 30}'::jsonb),
            ('orchestration-agent', 'Orchestration Agent', 'ORCHESTRATION', '1.0.0', 'Master workflow coordinator',
             '["orchestration", "workflow_management"]'::jsonb,
             '{"api": "/api/v1"}'::jsonb, '{"timeout": 300}'::jsonb)
        ON CONFLICT (agent_id) DO NOTHING;
        """

        async with self.db.get_connection() as conn:
            await conn.execute(schema_sql)

    # Agent Registration Methods

    async def register_agent(self, metadata: AgentMetadata, instance: AgentInstance) -> bool:
        """Register an agent and its instance"""
        try:
            async with self.db.get_connection() as conn:
                # Register agent metadata
                await conn.execute("""
                    INSERT INTO agents.registry (
                        agent_id, name, type, version, description, capabilities,
                        endpoints, configuration, tags, metadata, registered_by
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                    ON CONFLICT (agent_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        type = EXCLUDED.type,
                        version = EXCLUDED.version,
                        description = EXCLUDED.description,
                        capabilities = EXCLUDED.capabilities,
                        endpoints = EXCLUDED.endpoints,
                        configuration = EXCLUDED.configuration,
                        tags = EXCLUDED.tags,
                        metadata = EXCLUDED.metadata,
                        last_updated = NOW()
                """,
                metadata.agent_id, metadata.name, metadata.type.value, metadata.version,
                metadata.description, json.dumps(metadata.capabilities),
                json.dumps(metadata.endpoints), json.dumps(metadata.configuration),
                metadata.tags, json.dumps(metadata.metadata), metadata.registered_by
                )

                # Register agent instance
                await conn.execute("""
                    INSERT INTO agents.instances (
                        instance_id, agent_id, host, port, status, protocol,
                        api_key, jwt_token
                    ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                    ON CONFLICT (instance_id) DO UPDATE SET
                        status = EXCLUDED.status,
                        last_updated = NOW()
                """,
                instance.instance_id, instance.agent_id, instance.host, instance.port,
                instance.status.value, instance.protocol, instance.api_key, instance.jwt_token
                )

                # Clear cache
                self._clear_cache()

                logger.info(f"Agent {metadata.agent_id} registered successfully")
                return True

        except Exception as e:
            logger.error(f"Failed to register agent {metadata.agent_id}: {e}")
            return False

    async def unregister_agent(self, agent_id: str, instance_id: Optional[str] = None) -> bool:
        """Unregister an agent or specific instance"""
        try:
            async with self.db.get_connection() as conn:
                if instance_id:
                    # Unregister specific instance
                    result = await conn.execute("""
                        DELETE FROM agents.instances
                        WHERE agent_id = $1 AND instance_id = $2
                    """, agent_id, instance_id)
                else:
                    # Unregister all instances and metadata
                    await conn.execute("DELETE FROM agents.instances WHERE agent_id = $1", agent_id)
                    await conn.execute("DELETE FROM agents.registry WHERE agent_id = $1", agent_id)

                # Clear cache
                self._clear_cache()

                logger.info(f"Agent {agent_id} unregistered successfully")
                return True

        except Exception as e:
            logger.error(f"Failed to unregister agent {agent_id}: {e}")
            return False

    async def discover_agents(self, capability_filter: Optional[List[str]] = None,
                            type_filter: Optional[AgentType] = None,
                            tag_filter: Optional[List[str]] = None,
                            include_inactive: bool = False) -> List[Dict[str, Any]]:
        """Discover agents based on filters"""
        try:
            async with self.db.get_connection() as conn:
                query = """
                    SELECT r.*, i.instance_id, i.host, i.port, i.status as instance_status,
                           i.health_status, i.load_score, i.protocol, i.last_health_check,
                           i.total_requests, i.successful_requests
                    FROM agents.registry r
                    LEFT JOIN agents.instances i ON r.agent_id = i.agent_id
                    WHERE 1=1
                """
                params = []

                if not include_inactive:
                    query += " AND (i.status IS NULL OR i.status IN ('registered', 'active'))"
                    query += " AND (i.health_status IS NULL OR i.health_status IN ('healthy', 'degraded'))"

                if capability_filter:
                    query += " AND r.capabilities ?| $1"
                    params.append(capability_filter)

                if type_filter:
                    query += f" AND r.type = ${len(params) + 1}"
                    params.append(type_filter.value)

                if tag_filter:
                    query += f" AND r.tags && ${len(params) + 1}"
                    params.append(tag_filter)

                query += " ORDER BY r.agent_id, i.load_score ASC"

                rows = await conn.fetch(query, *params)

                agents = {}
                for row in rows:
                    agent_id = row['agent_id']
                    if agent_id not in agents:
                        agents[agent_id] = {
                            'metadata': dict(row),
                            'instances': []
                        }
                        # Clean up metadata
                        for key in ['instance_id', 'host', 'port', 'instance_status',
                                  'health_status', 'load_score', 'protocol', 'last_health_check',
                                  'total_requests', 'successful_requests']:
                            agents[agent_id]['metadata'].pop(key, None)

                    if row['instance_id']:
                        agents[agent_id]['instances'].append({
                            'instance_id': row['instance_id'],
                            'host': row['host'],
                            'port': row['port'],
                            'status': row['instance_status'],
                            'health_status': row['health_status'],
                            'load_score': row['load_score'],
                            'protocol': row['protocol'],
                            'last_health_check': row['last_health_check'],
                            'total_requests': row['total_requests'],
                            'successful_requests': row['successful_requests']
                        })

                return list(agents.values())

        except Exception as e:
            logger.error(f"Failed to discover agents: {e}")
            return []

    async def get_agent_instances(self, agent_id: str, include_inactive: bool = False) -> List[AgentInstance]:
        """Get all instances of an agent"""
        try:
            async with self.db.get_connection() as conn:
                query = """
                    SELECT * FROM agents.instances
                    WHERE agent_id = $1
                """
                params = [agent_id]

                if not include_inactive:
                    query += " AND status IN ('registered', 'active')"
                    query += " AND health_status IN ('healthy', 'degraded')"

                query += " ORDER BY load_score ASC"

                rows = await conn.fetch(query, *params)

                instances = []
                for row in rows:
                    instance = AgentInstance.from_dict(dict(row))
                    instances.append(instance)

                return instances

        except Exception as e:
            logger.error(f"Failed to get agent instances for {agent_id}: {e}")
            return []

    async def select_best_instance(self, agent_id: str) -> Optional[AgentInstance]:
        """Select the best available instance for an agent"""
        instances = await self.get_agent_instances(agent_id)

        if not instances:
            return None

        # Score instances based on health, load, and recent activity
        scored_instances = []
        for instance in instances:
            score = (
                instance.health_score * 0.5 +  # 50% health
                (1 - instance.load_score) * 0.3 +  # 30% load (inverted)
                instance.success_rate * 0.2  # 20% success rate
            )
            scored_instances.append((instance, score))

        # Return instance with highest score
        if scored_instances:
            return max(scored_instances, key=lambda x: x[1])[0]

        return instances[0]  # Fallback to first instance

    # Health Monitoring Methods

    async def perform_health_check(self, instance_id: str) -> Optional[HealthCheckResult]:
        """Perform health check on an agent instance"""
        try:
            async with self.db.get_connection() as conn:
                # Get instance details
                row = await conn.fetchrow("""
                    SELECT * FROM agents.instances WHERE instance_id = $1
                """, instance_id)

                if not row:
                    return None

                instance = AgentInstance.from_dict(dict(row))
                start_time = datetime.utcnow()

                # Perform health check
                health_status, error_msg, details = await self._check_instance_health(instance)

                response_time = (datetime.utcnow() - start_time).total_seconds()

                # Create health check result
                result = HealthCheckResult(
                    instance_id=instance_id,
                    agent_id=instance.agent_id,
                    status=health_status,
                    response_time=response_time,
                    error_message=error_msg,
                    details=details
                )

                # Store health check result
                await conn.execute("""
                    INSERT INTO agents.health_checks (
                        instance_id, agent_id, status, response_time,
                        error_message, details
                    ) VALUES ($1, $2, $3, $4, $5, $6)
                """,
                result.instance_id, result.agent_id, result.status.value,
                result.response_time, result.error_message, json.dumps(result.details)
                )

                # Update instance health status
                await conn.execute("""
                    UPDATE agents.instances
                    SET health_status = $1, last_health_check = $2,
                        consecutive_failures = CASE
                            WHEN $1 IN ('healthy', 'degraded') THEN 0
                            ELSE consecutive_failures + 1
                        END
                    WHERE instance_id = $3
                """, health_status.value, datetime.utcnow(), instance_id)

                return result

        except Exception as e:
            logger.error(f"Failed to perform health check for {instance_id}: {e}")
            return None

    async def _check_instance_health(self, instance: AgentInstance) -> Tuple[HealthStatus, Optional[str], Dict[str, Any]]:
        """Check the health of an agent instance"""
        try:
            import aiohttp

            url = f"{instance.base_url}/health"
            headers = {}
            if instance.api_key:
                headers['X-API-Key'] = instance.api_key

            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        return HealthStatus.HEALTHY, None, data
                    elif response.status == 503:
                        return HealthStatus.DEGRADED, f"Service degraded ({response.status})", {}
                    else:
                        return HealthStatus.UNHEALTHY, f"HTTP {response.status}", {}

        except asyncio.TimeoutError:
            return HealthStatus.UNHEALTHY, "Health check timeout", {}
        except Exception as e:
            return HealthStatus.UNHEALTHY, str(e), {}

    async def _health_monitoring_loop(self):
        """Continuous health monitoring loop"""
        while True:
            try:
                async with self.db.get_connection() as conn:
                    # Get all active instances
                    rows = await conn.fetch("""
                        SELECT instance_id FROM agents.instances
                        WHERE status IN ('registered', 'active')
                    """)

                    for row in rows:
                        await self.perform_health_check(row['instance_id'])

                await asyncio.sleep(self.config.health_check_interval)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Health monitoring error: {e}")
                await asyncio.sleep(60)  # Wait before retry

    # Metrics Methods

    async def record_metric(self, agent_id: str, instance_id: str, metric_name: str,
                          metric_value: Union[int, float], unit: str,
                          labels: Optional[Dict[str, str]] = None):
        """Record a metric for an agent instance"""
        try:
            async with self.db.get_connection() as conn:
                await conn.execute("""
                    INSERT INTO agents.metrics (
                        agent_id, instance_id, metric_name, metric_value, unit, labels
                    ) VALUES ($1, $2, $3, $4, $5, $6)
                """,
                agent_id, instance_id, metric_name, metric_value, unit,
                json.dumps(labels or {})
                )

        except Exception as e:
            logger.error(f"Failed to record metric {metric_name} for {agent_id}: {e}")

    async def get_metrics(self, agent_id: str, metric_name: Optional[str] = None,
                         start_time: Optional[datetime] = None,
                         end_time: Optional[datetime] = None) -> List[AgentMetrics]:
        """Get metrics for an agent"""
        try:
            async with self.db.get_connection() as conn:
                query = """
                    SELECT * FROM agents.metrics
                    WHERE agent_id = $1
                """
                params = [agent_id]

                if metric_name:
                    query += f" AND metric_name = ${len(params) + 1}"
                    params.append(metric_name)

                if start_time:
                    query += f" AND timestamp >= ${len(params) + 1}"
                    params.append(start_time)

                if end_time:
                    query += f" AND timestamp <= ${len(params) + 1}"
                    params.append(end_time)

                query += " ORDER BY timestamp DESC"

                rows = await conn.fetch(query, *params)

                metrics = []
                for row in rows:
                    metric = AgentMetrics(
                        agent_id=row['agent_id'],
                        instance_id=row['instance_id'],
                        metric_name=row['metric_name'],
                        metric_value=row['metric_value'],
                        unit=row['unit'],
                        timestamp=row['timestamp'],
                        labels=dict(row['labels']) if row['labels'] else {}
                    )
                    metrics.append(metric)

                return metrics

        except Exception as e:
            logger.error(f"Failed to get metrics for {agent_id}: {e}")
            return []

    # Cache Management

    def _clear_cache(self):
        """Clear the cache"""
        self.cache.clear()

    def _get_cache_key(self, prefix: str, *args) -> str:
        """Generate cache key"""
        key_parts = [prefix] + [str(arg) for arg in args]
        return hashlib.md5(':'.join(key_parts).encode()).hexdigest()

    # MCP Message Handlers

    async def register_agent_handler(self, message) -> Dict[str, Any]:
        """Handle agent registration via MCP"""
        try:
            data = message.params

            # Create metadata
            metadata = AgentMetadata(
                agent_id=data['agent_id'],
                name=data['name'],
                type=AgentType(data['type']),
                version=data['version'],
                description=data.get('description', ''),
                capabilities=data.get('capabilities', []),
                endpoints=data.get('endpoints', {}),
                configuration=data.get('configuration', {}),
                tags=data.get('tags', []),
                registered_by=data.get('registered_by', 'system')
            )

            # Create instance
            instance = AgentInstance(
                instance_id=data.get('instance_id', str(uuid.uuid4())),
                agent_id=data['agent_id'],
                host=data['host'],
                port=data['port'],
                protocol=data.get('protocol', 'http'),
                api_key=data.get('api_key'),
                status=AgentStatus(data.get('status', 'registered'))
            )

            success = await self.register_agent(metadata, instance)

            return {
                'success': success,
                'agent_id': data['agent_id'],
                'instance_id': instance.instance_id
            }

        except Exception as e:
            logger.error(f"Error in register_agent_handler: {e}")
            return {'success': False, 'error': str(e)}

    async def unregister_agent_handler(self, message) -> Dict[str, Any]:
        """Handle agent unregistration via MCP"""
        try:
            agent_id = message.params['agent_id']
            instance_id = message.params.get('instance_id')

            success = await self.unregister_agent(agent_id, instance_id)

            return {
                'success': success,
                'agent_id': agent_id,
                'instance_id': instance_id
            }

        except Exception as e:
            logger.error(f"Error in unregister_agent_handler: {e}")
            return {'success': False, 'error': str(e)}

    async def discover_agents_handler(self, message) -> Dict[str, Any]:
        """Handle agent discovery via MCP"""
        try:
            capability_filter = message.params.get('capability_filter')
            type_filter = message.params.get('type_filter')
            tag_filter = message.params.get('tag_filter')
            include_inactive = message.params.get('include_inactive', False)

            if type_filter:
                type_filter = AgentType(type_filter)

            agents = await self.discover_agents(
                capability_filter, type_filter, tag_filter, include_inactive
            )

            return {'agents': agents}

        except Exception as e:
            logger.error(f"Error in discover_agents_handler: {e}")
            return {'agents': [], 'error': str(e)}

    async def get_agent_health_handler(self, message) -> Dict[str, Any]:
        """Handle agent health check via MCP"""
        try:
            instance_id = message.params.get('instance_id')
            agent_id = message.params.get('agent_id')

            if instance_id:
                result = await self.perform_health_check(instance_id)
                return {'health_check': result.to_dict() if result else None}
            elif agent_id:
                instances = await self.get_agent_instances(agent_id)
                health_statuses = []
                for instance in instances:
                    result = await self.perform_health_check(instance.instance_id)
                    if result:
                        health_statuses.append(result.to_dict())
                return {'health_checks': health_statuses}
            else:
                return {'error': 'Either instance_id or agent_id required'}

        except Exception as e:
            logger.error(f"Error in get_agent_health_handler: {e}")
            return {'error': str(e)}

    async def report_health_handler(self, message) -> Dict[str, Any]:
        """Handle health status reporting from agents"""
        try:
            instance_id = message.params['instance_id']
            health_status = HealthStatus(message.params['status'])
            details = message.params.get('details', {})

            async with self.db.get_connection() as conn:
                await conn.execute("""
                    UPDATE agents.instances
                    SET health_status = $1, last_health_check = NOW(),
                        consecutive_failures = CASE
                            WHEN $1 IN ('healthy', 'degraded') THEN 0
                            ELSE consecutive_failures + 1
                        END
                    WHERE instance_id = $2
                """, health_status.value, instance_id)

            return {'success': True}

        except Exception as e:
            logger.error(f"Error in report_health_handler: {e}")
            return {'success': False, 'error': str(e)}

    async def report_metrics_handler(self, message) -> Dict[str, Any]:
        """Handle metrics reporting from agents"""
        try:
            agent_id = message.params['agent_id']
            instance_id = message.params['instance_id']
            metrics = message.params['metrics']

            for metric in metrics:
                await self.record_metric(
                    agent_id=agent_id,
                    instance_id=instance_id,
                    metric_name=metric['name'],
                    metric_value=metric['value'],
                    unit=metric['unit'],
                    labels=metric.get('labels', {})
                )

            return {'success': True}

        except Exception as e:
            logger.error(f"Error in report_metrics_handler: {e}")
            return {'success': False, 'error': str(e)}


# Example usage and demonstration functions
async def demo_agent_registration():
    """Comprehensive demo of agent registration system"""
    print("=== Agent Registration System Demo ===")

    from .config import AgentRegistrationConfig

    # Create configuration
    config = AgentRegistrationConfig()

    # Create registry
    registry = AgentRegistry(config)
    await registry.initialize()

    try:
        # Demo 1: Register agents
        print("\n--- Demo 1: Agent Registration ---")

        # Register Item Parser Agent
        item_parser_metadata = AgentMetadata(
            agent_id="item-parser-agent",
            name="Item Parser Agent",
            type=AgentType.SPECIALIZED,
            version="1.0.0",
            description="NLP-powered grocery list parsing",
            capabilities=["item_parsing", "data_processing"],
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 30, "max_batch_size": 100}
        )

        item_parser_instance = AgentInstance(
            instance_id="item-parser-001",
            agent_id="item-parser-agent",
            host="localhost",
            port=8001,
            status=AgentStatus.ACTIVE,
            protocol="http",
            api_key="item_parser_key_123"
        )

        success = await registry.register_agent(item_parser_metadata, item_parser_instance)
        print(f"Item Parser Agent registered: {success}")

        # Register Orchestration Agent
        orchestration_metadata = AgentMetadata(
            agent_id="orchestration-agent",
            name="Orchestration Agent",
            type=AgentType.ORCHESTRATION,
            version="1.0.0",
            description="Master workflow coordinator",
            capabilities=["orchestration", "workflow_management"],
            endpoints={"api": "/api/v1", "health": "/health"},
            configuration={"timeout": 300, "max_concurrent_workflows": 50}
        )

        orchestration_instance = AgentInstance(
            instance_id="orchestration-001",
            agent_id="orchestration-agent",
            host="localhost",
            port=8000,
            status=AgentStatus.ACTIVE,
            protocol="http",
            api_key="orchestration_key_456"
        )

        success = await registry.register_agent(orchestration_metadata, orchestration_instance)
        print(f"Orchestration Agent registered: {success}")

        # Demo 2: Agent Discovery
        print("\n--- Demo 2: Agent Discovery ---")

        # Discover all agents
        all_agents = await registry.discover_agents()
        print(f"Total registered agents: {len(all_agents)}")

        for agent in all_agents:
            print(f"  • {agent['metadata']['name']} ({agent['metadata']['agent_id']})")
            print(f"    Type: {agent['metadata']['type']}")
            print(f"    Version: {agent['metadata']['version']}")
            print(f"    Capabilities: {', '.join(agent['metadata']['capabilities'])}")
            print(f"    Instances: {len(agent['instances'])}")

        # Discover agents by capability
        parsing_agents = await registry.discover_agents(capability_filter=["item_parsing"])
        print(f"\nAgents with item_parsing capability: {len(parsing_agents)}")

        # Discover agents by type
        orchestration_agents = await registry.discover_agents(type_filter=AgentType.ORCHESTRATION)
        print(f"Orchestration agents: {len(orchestration_agents)}")

        # Demo 3: Instance Selection
        print("\n--- Demo 3: Instance Selection ---")

        best_instance = await registry.select_best_instance("item-parser-agent")
        if best_instance:
            print(f"Best Item Parser instance: {best_instance.instance_id}")
            print(f"  Host: {best_instance.host}:{best_instance.port}")
            print(f"  Health: {best_instance.health_status.value}")
            print(f"  Load: {best_instance.load_score:.2f}")
            print(f"  URL: {best_instance.base_url}")

        # Demo 4: Health Monitoring
        print("\n--- Demo 4: Health Monitoring ---")

        health_result = await registry.perform_health_check("item-parser-001")
        if health_result:
            print(f"Health check result for item-parser-001:")
            print(f"  Status: {health_result.status.value}")
            print(f"  Response Time: {health_result.response_time:.3f}s")
            if health_result.error_message:
                print(f"  Error: {health_result.error_message}")

        # Demo 5: Metrics Recording
        print("\n--- Demo 5: Metrics Recording ---")

        await registry.record_metric(
            agent_id="item-parser-agent",
            instance_id="item-parser-001",
            metric_name="requests_per_second",
            metric_value=25.5,
            unit="requests/second",
            labels={"endpoint": "/api/v1/parse"}
        )

        await registry.record_metric(
            agent_id="item-parser-agent",
            instance_id="item-parser-001",
            metric_name="memory_usage",
            metric_value=85.2,
            unit="percent",
            labels={"type": "heap"}
        )

        print("Metrics recorded successfully")

        # Demo 6: MCP Message Handling
        print("\n--- Demo 6: MCP Message Handling ---")

        # Register another agent via MCP
        register_message = {
            "method": "register_agent",
            "params": {
                "agent_id": "demo-agent",
                "name": "Demo Agent",
                "type": "SPECIALIZED",
                "version": "1.0.0",
                "description": "Demo agent for testing",
                "capabilities": ["demo"],
                "endpoints": {"api": "/api/v1"},
                "host": "localhost",
                "port": 9999,
                "protocol": "http"
            }
        }

        response = await registry.register_agent_handler(register_message)
        print(f"MCP Register Response: {response}")

        # Discover agents via MCP
        discover_message = {
            "method": "discover_agents",
            "params": {"capability_filter": ["demo"]}
        }

        response = await registry.discover_agents_handler(discover_message)
        print(f"MCP Discover Response: Found {len(response['agents'])} agents")

        # Demo 7: Cleanup
        print("\n--- Demo 7: Cleanup ---")

        # Unregister demo agent
        unregister_result = await registry.unregister_agent("demo-agent")
        print(f"Demo agent unregistered: {unregister_result}")

        print("\n=== Demo Complete ===")
        print("Agent Registration System demonstrated:")
        print("  • Agent registration and discovery")
        print("  • Instance management and selection")
        print("  • Health monitoring and metrics")
        print("  • MCP protocol integration")
        print("  • Database persistence and querying")

    finally:
        await registry.close()


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_agent_registration())
