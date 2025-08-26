-- GroceryOptima High-Level Architecture Database Schema
-- PostgreSQL initialization script for agent metadata and user data

-- Create database (run this manually if needed)
-- CREATE DATABASE groceryoptima;
-- \c groceryoptima;

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "btree_gist";

-- Create custom types
CREATE TYPE agent_status AS ENUM ('active', 'inactive', 'error', 'maintenance');
CREATE TYPE agent_type AS ENUM ('item_parser', 'catalog_matching', 'price_availability', 'routing_cost', 'multi_store_optimization', 'store_integration', 'orchestration');
CREATE TYPE execution_status AS ENUM ('pending', 'running', 'completed', 'failed', 'cancelled');
CREATE TYPE user_role AS ENUM ('admin', 'user', 'agent_developer');

-- Create schemas for better organization
CREATE SCHEMA IF NOT EXISTS agents;
CREATE SCHEMA IF NOT EXISTS users;
CREATE SCHEMA IF NOT EXISTS shopping;
CREATE SCHEMA IF NOT EXISTS audit;

-- ========================================
-- AGENTS SCHEMA
-- ========================================

-- Agent Registry Table
CREATE TABLE agents.registry (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    agent_name VARCHAR(255) NOT NULL,
    agent_type agent_type NOT NULL,
    description TEXT,
    version VARCHAR(50) DEFAULT '1.0.0',
    status agent_status DEFAULT 'inactive',
    bedrock_agent_arn VARCHAR(500),
    configuration JSONB DEFAULT '{}',
    capabilities JSONB DEFAULT '[]',
    dependencies JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_health_check TIMESTAMP WITH TIME ZONE,
    health_status JSONB DEFAULT '{}'
);

-- Agent Health Monitoring
CREATE TABLE agents.health_checks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id VARCHAR(100) REFERENCES agents.registry(agent_id),
    check_time TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR(50) NOT NULL,
    response_time_ms INTEGER,
    error_message TEXT,
    metrics JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent Execution History
CREATE TABLE agents.executions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    execution_id VARCHAR(100) UNIQUE NOT NULL,
    agent_id VARCHAR(100) REFERENCES agents.registry(agent_id),
    parent_execution_id VARCHAR(100),
    status execution_status DEFAULT 'pending',
    input_data JSONB DEFAULT '{}',
    output_data JSONB DEFAULT '{}',
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration_ms INTEGER GENERATED ALWAYS AS (
        CASE
            WHEN completed_at IS NOT NULL AND started_at IS NOT NULL
            THEN EXTRACT(EPOCH FROM (completed_at - started_at)) * 1000
            ELSE NULL
        END
    ) STORED,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Agent Metrics
CREATE TABLE agents.metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id VARCHAR(100) REFERENCES agents.registry(agent_id),
    metric_name VARCHAR(255) NOT NULL,
    metric_value NUMERIC,
    metric_type VARCHAR(50) DEFAULT 'counter',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    dimensions JSONB DEFAULT '{}'
);

-- ========================================
-- USERS SCHEMA
-- ========================================

-- User Profiles
CREATE TABLE users.profiles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cognito_user_id VARCHAR(255) UNIQUE,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role user_role DEFAULT 'user',
    preferences JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);

-- User Sessions
CREATE TABLE users.sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users.profiles(id),
    session_token VARCHAR(500) UNIQUE NOT NULL,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    is_active BOOLEAN DEFAULT true
);

-- ========================================
-- SHOPPING SCHEMA
-- ========================================

-- Shopping Lists
CREATE TABLE shopping.lists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users.profiles(id),
    list_name VARCHAR(255) NOT NULL,
    description TEXT,
    is_template BOOLEAN DEFAULT false,
    is_shared BOOLEAN DEFAULT false,
    share_token VARCHAR(100) UNIQUE,
    tags TEXT[] DEFAULT ARRAY[]::TEXT[],
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_accessed TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Shopping List Items
CREATE TABLE shopping.items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    list_id UUID REFERENCES shopping.lists(id) ON DELETE CASCADE,
    product_name VARCHAR(500) NOT NULL,
    quantity DECIMAL(10,3) DEFAULT 1,
    unit VARCHAR(50),
    category VARCHAR(100),
    estimated_price DECIMAL(10,2),
    store_preference JSONB DEFAULT '{}',
    notes TEXT,
    is_completed BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Optimization Results
CREATE TABLE shopping.optimizations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    list_id UUID REFERENCES shopping.lists(id),
    user_id UUID REFERENCES users.profiles(id),
    execution_id VARCHAR(100),
    optimization_data JSONB DEFAULT '{}',
    total_estimated_cost DECIMAL(10,2),
    total_estimated_time INTEGER, -- in minutes
    recommended_stores JSONB DEFAULT '[]',
    route_optimization JSONB DEFAULT '{}',
    substitution_suggestions JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Product Catalog Cache
CREATE TABLE shopping.product_cache (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_name VARCHAR(500) NOT NULL,
    store_id VARCHAR(100) NOT NULL,
    store_name VARCHAR(255),
    price DECIMAL(10,2),
    unit VARCHAR(50),
    category VARCHAR(100),
    availability_status VARCHAR(50) DEFAULT 'available',
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source_agent VARCHAR(100),
    metadata JSONB DEFAULT '{}',
    UNIQUE(product_name, store_id)
);

-- Store Information
CREATE TABLE shopping.stores (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    store_id VARCHAR(100) UNIQUE NOT NULL,
    store_name VARCHAR(255) NOT NULL,
    store_type VARCHAR(50),
    address JSONB DEFAULT '{}',
    coordinates POINT,
    operating_hours JSONB DEFAULT '{}',
    contact_info JSONB DEFAULT '{}',
    services_offered TEXT[] DEFAULT ARRAY[]::TEXT[],
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ========================================
-- AUDIT SCHEMA
-- ========================================

-- Audit Log
CREATE TABLE audit.events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    event_category VARCHAR(50) DEFAULT 'general',
    user_id UUID REFERENCES users.profiles(id),
    agent_id VARCHAR(100),
    resource_type VARCHAR(100),
    resource_id VARCHAR(255),
    action VARCHAR(100) NOT NULL,
    old_values JSONB,
    new_values JSONB,
    metadata JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ========================================
-- INDEXES
-- ========================================

-- Agent indexes
CREATE INDEX idx_agents_registry_status ON agents.registry(status);
CREATE INDEX idx_agents_registry_type ON agents.registry(agent_type);
CREATE INDEX idx_agents_executions_agent_status ON agents.executions(agent_id, status);
CREATE INDEX idx_agents_executions_started ON agents.executions(started_at);
CREATE INDEX idx_agents_metrics_agent_name ON agents.metrics(agent_id, metric_name);
CREATE INDEX idx_agents_metrics_timestamp ON agents.metrics(timestamp);

-- User indexes
CREATE INDEX idx_users_profiles_email ON users.profiles(email);
CREATE INDEX idx_users_profiles_cognito ON users.profiles(cognito_user_id);
CREATE INDEX idx_users_sessions_token ON users.sessions(session_token);
CREATE INDEX idx_users_sessions_expires ON users.sessions(expires_at);

-- Shopping indexes
CREATE INDEX idx_shopping_lists_user ON shopping.lists(user_id);
CREATE INDEX idx_shopping_lists_template ON shopping.lists(is_template);
CREATE INDEX idx_shopping_items_list ON shopping.items(list_id);
CREATE INDEX idx_shopping_optimizations_list ON shopping.optimizations(list_id);
CREATE INDEX idx_shopping_product_cache_product_store ON shopping.product_cache(product_name, store_id);
CREATE INDEX idx_shopping_product_cache_updated ON shopping.product_cache(last_updated);
CREATE INDEX idx_shopping_stores_coordinates ON shopping.stores USING GIST(coordinates);

-- Audit indexes
CREATE INDEX idx_audit_events_type ON audit.events(event_type);
CREATE INDEX idx_audit_events_user ON audit.events(user_id);
CREATE INDEX idx_audit_events_created ON audit.events(created_at);

-- ========================================
-- FUNCTIONS
-- ========================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Function to generate share token
CREATE OR REPLACE FUNCTION generate_share_token()
RETURNS TEXT AS $$
BEGIN
    RETURN encode(gen_random_bytes(32), 'base64url');
END;
$$ language 'plpgsql';

-- ========================================
-- TRIGGERS
-- ========================================

-- Update timestamps
CREATE TRIGGER update_agents_registry_updated_at BEFORE UPDATE ON agents.registry
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_profiles_updated_at BEFORE UPDATE ON users.profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_shopping_lists_updated_at BEFORE UPDATE ON shopping.lists
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_shopping_items_updated_at BEFORE UPDATE ON shopping.items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Generate share token for shared lists
CREATE OR REPLACE FUNCTION generate_list_share_token()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.is_shared AND (OLD IS NULL OR NOT OLD.is_shared) THEN
        NEW.share_token = generate_share_token();
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER generate_share_token_trigger BEFORE INSERT OR UPDATE ON shopping.lists
    FOR EACH ROW EXECUTE FUNCTION generate_list_share_token();

-- ========================================
-- VIEWS
-- ========================================

-- Active agents view
CREATE VIEW agents.active_agents AS
SELECT
    ar.*,
    ah.status as health_status,
    ah.check_time as last_health_check
FROM agents.registry ar
LEFT JOIN agents.health_checks ah ON ar.agent_id = ah.agent_id
WHERE ar.status = 'active'
ORDER BY ar.agent_type, ar.agent_name;

-- Recent executions view
CREATE VIEW agents.recent_executions AS
SELECT
    ae.*,
    ar.agent_name,
    ar.agent_type
FROM agents.executions ae
JOIN agents.registry ar ON ae.agent_id = ar.agent_id
WHERE ae.created_at >= NOW() - INTERVAL '24 hours'
ORDER BY ae.created_at DESC;

-- User activity view
CREATE VIEW users.recent_activity AS
SELECT
    up.*,
    COUNT(sl.id) as total_lists,
    COUNT(CASE WHEN sl.is_template THEN 1 END) as template_lists,
    MAX(sl.last_accessed) as last_list_access
FROM users.profiles up
LEFT JOIN shopping.lists sl ON up.id = sl.user_id
WHERE up.is_active = true
GROUP BY up.id
ORDER BY up.last_login DESC NULLS LAST;

-- ========================================
-- ROW LEVEL SECURITY (RLS)
-- ========================================

-- Enable RLS on sensitive tables
ALTER TABLE users.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE users.sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE shopping.lists ENABLE ROW LEVEL SECURITY;
ALTER TABLE shopping.items ENABLE ROW LEVEL SECURITY;
ALTER TABLE shopping.optimizations ENABLE ROW LEVEL SECURITY;

-- Create policies (these will be managed by the application)
-- Example policy for shopping lists
CREATE POLICY user_own_lists ON shopping.lists
    FOR ALL USING (user_id::text = current_setting('app.current_user_id', true));

-- ========================================
-- INITIAL DATA
-- ========================================

-- Insert some default agent types (will be populated by application)
INSERT INTO agents.registry (agent_id, agent_name, agent_type, description, status) VALUES
('orchestration-agent-001', 'Orchestration Agent', 'orchestration', 'Main orchestration agent for coordinating all sub-agents', 'active'),
('item-parser-agent-001', 'Item Parser Agent', 'item_parser', 'NLP agent for parsing grocery list items', 'active'),
('catalog-matching-agent-001', 'Catalog Matching Agent', 'catalog_matching', 'Agent for matching products across store catalogs', 'active'),
('price-availability-agent-001', 'Price & Availability Agent', 'price_availability', 'Agent for checking real-time prices and availability', 'active'),
('routing-cost-agent-001', 'Routing & Cost Agent', 'routing_cost', 'Agent for calculating optimal routes and costs', 'active'),
('multi-store-optimization-agent-001', 'Multi-Store Optimization Agent', 'multi_store_optimization', 'Agent for optimizing shopping across multiple stores', 'active'),
('store-integration-agent-001', 'Store Integration Agent', 'store_integration', 'Agent for integrating with store APIs and cart management', 'active');

-- Insert some sample stores
INSERT INTO shopping.stores (store_id, store_name, store_type, address) VALUES
('walmart-001', 'Walmart Supercenter', 'supercenter', '{"street": "123 Main St", "city": "Anytown", "state": "NY", "zip": "12345"}'),
('target-001', 'Target', 'discount', '{"street": "456 Oak Ave", "city": "Anytown", "state": "NY", "zip": "12345"}'),
('whole-foods-001', 'Whole Foods Market', 'grocery', '{"street": "789 Elm St", "city": "Anytown", "state": "NY", "zip": "12345"}'),
('costco-001', 'Costco Wholesale', 'warehouse', '{"street": "321 Pine Rd", "city": "Anytown", "state": "NY", "zip": "12345"}'),
('kroger-001', 'Kroger', 'grocery', '{"street": "654 Cedar Ln", "city": "Anytown", "state": "NY", "zip": "12345"}');

-- ========================================
-- COMMENTS
-- ========================================

COMMENT ON SCHEMA agents IS 'Schema for agent-related data including registry, health checks, executions, and metrics';
COMMENT ON SCHEMA users IS 'Schema for user profiles, sessions, and authentication data';
COMMENT ON SCHEMA shopping IS 'Schema for shopping lists, items, optimizations, and product catalog data';
COMMENT ON SCHEMA audit IS 'Schema for audit logging and compliance tracking';

COMMENT ON TABLE agents.registry IS 'Central registry of all MCP agents in the system';
COMMENT ON TABLE agents.executions IS 'Execution history and tracking for all agent operations';
COMMENT ON TABLE users.profiles IS 'User profiles integrated with AWS Cognito';
COMMENT ON TABLE shopping.lists IS 'User shopping lists with template and sharing capabilities';
COMMENT ON TABLE shopping.optimizations IS 'Results of shopping trip optimizations across multiple stores';

-- ========================================
-- GRANTS
-- ========================================

-- Create a read-only role for monitoring
CREATE ROLE groceryoptima_monitor;
GRANT USAGE ON SCHEMA agents, users, shopping, audit TO groceryoptima_monitor;
GRANT SELECT ON ALL TABLES IN SCHEMA agents, users, shopping, audit TO groceryoptima_monitor;

-- Create an application role with full access to data schemas
CREATE ROLE groceryoptima_app;
GRANT ALL PRIVILEGES ON SCHEMA agents, users, shopping, audit TO groceryoptima_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA agents, users, shopping, audit TO groceryoptima_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA agents, users, shopping, audit TO groceryoptima_app;

-- Note: Passwords and connection details will be managed through AWS Secrets Manager
-- and IAM authentication will be used for RDS connections
