# GroceryOptima: Multi-Store Shopping Optimization Platform

## Executive Summary

GroceryOptima is an intelligent grocery shopping optimization platform that helps users minimize costs and travel time by strategically shopping across multiple stores. Users input their complete grocery list and specify how many stores they're willing to visit (1-5). The system uses advanced agent orchestration to analyze prices across local stores, optimize item distribution, and generate efficient multi-stop shopping routes.

**Key Value Propositions:**
- **Multi-store optimization**: Save 15-30% on groceries by shopping strategically across 2-3 stores
- **Time-aware planning**: Balance cost savings with travel time based on user preferences
- **Real-time optimization**: Current prices, traffic conditions, and store availability
- **Interactive route planning**: Visual maps with optimized routes and savings breakdown
- **Flexible constraints**: Configure maximum stores, distance, time, and cost/time preferences

**Target Users:** Cost-conscious families, busy professionals, and anyone looking to optimize their grocery shopping across multiple stores while staying within time and distance constraints.

## Table of Contents

1. [Problem & Outcome](#1-problem--outcome)
2. [High-Level Architecture](#2-high-level-architecture)
3. [System Components](#3-system-components)
4. [Agent Architecture](#4-agent-architecture)
5. [Agent Registration System](#5-agent-registration-system)
6. [User Experience Flow](#6-user-experience-flow)
7. [Multi-Store Optimization Architecture](#7-multi-store-optimization-architecture)
8. [Maps Integration with Multi-Store Routes](#8-maps-integration-with-multi-store-routes)
9. [Agent Configuration System](#9-agent-configuration-system)
10. [Data Flow & State Management](#10-data-flow--state-management)
11. [Implementation Timeline](#11-implementation-timeline)
12. [Technology Stack](#12-technology-stack)
13. [Security Considerations](#13-security-considerations)
14. [Monitoring & Observability](#14-monitoring--observability)
15. [Cost Optimization](#15-cost-optimization)
16. [Testing Strategy](#16-testing-strategy)
17. [Deployment Strategy](#17-deployment-strategy)

## 1) Problem & Outcome

**Goal:** Create an intelligent agent orchestration system that optimizes grocery shopping across multiple stores. Users input their complete grocery list and specify how many stores they're willing to visit. The system finds the optimal combination of stores that minimizes total cost (groceries + travel) and travel time.

**Primary outcomes:**
- Multi-store grocery list optimization with user-defined store limits
- Cost vs. time trade-off analysis with Pareto frontier visualization
- Dynamic route optimization for visiting multiple stores efficiently
- Real-time price comparison and availability checking across stores
- Interactive maps showing optimal shopping routes
- Modular agent architecture with pluggable MCP tools

## 2) High-Level Architecture

```
[NextJS Frontend - AWS EKS]
       ↓ WebSocket/HTTP
[AWS API Gateway + ALB]
       ↓
[AWS Bedrock AgentCore]
├── Orchestration Agent (Primary)
├── Item Parser Agent (MCP Server)
├── Catalog Matching Agent (MCP Server)
├── Price/Availability Agent (MCP Server)
├── Routing & Cost Agent (MCP Server)
├── Multi-Store Optimization Agent (MCP Server)
├── Store Integration Agent (MCP Server)
└── External MCP Agents (HTTP Streamable)
       ↓
[AWS Services: RDS, ElastiCache, OpenSearch]
```

## 3) System Components

### 3.1 Chat Interface (NextJS on AWS EKS)
- **Framework**: NextJS 14+ with App Router
- **UI**: Tailwind CSS + shadcn/ui components
- **Real-time**: WebSocket connection for streaming responses
- **Authentication**: AWS Cognito integration
- **Deployment**: AWS EKS with managed node groups
- **Maps**: Google Maps JavaScript API with route visualization
- **Features**:
  - Comprehensive grocery list input (paste, type, or voice)
  - Multi-store optimization with configurable store limits (1-5 stores)
  - Cost vs. time preference slider
  - Interactive map with multi-stop route visualization
  - Store markers with individual and combined savings
  - Pareto frontier chart showing optimal trade-offs
  - Shopping list distribution across selected stores
  - Real-time agent status indicators
  - Response streaming with optimization progress

### 3.2 AWS Bedrock AgentCore Architecture
- **Primary Orchestration Agent**: Claude 3.5 Sonnet or GPT-4
- **Framework**: Strands-based orchestration with MCP integration
- **Agent Hosting**: All agents run as managed MCP servers within Bedrock AgentCore
- **Responsibilities**:
  - Host and manage all MCP server agents
  - Route tool calls between orchestration and sub-agents
  - Handle agent lifecycle, scaling, and health monitoring
  - Provide secure inter-agent communication
  - Maintain agent registry and permissions

### 3.3 MCP Agent Architecture (All Hosted in Bedrock AgentCore)
Each agent runs as a managed MCP server within AWS Bedrock AgentCore:

#### Item Parser Agent
```python
# MCP Tools Exposed:
- parse_grocery_list(raw_text: str) -> List[NormalizedItem]
- normalize_quantities(items: List[Item]) -> List[NormalizedItem]
- extract_preferences(text: str) -> UserPreferences
```

#### Catalog Matching Agent
```python
# MCP Tools Exposed:
- match_products(items: List[NormalizedItem], store_id: str) -> List[ProductMatch]
- find_substitutes(item: NormalizedItem, store_id: str) -> List[ProductMatch]
- get_product_details(product_id: str, store_id: str) -> ProductDetails
```

#### Price & Availability Agent
```python
# MCP Tools Exposed:
- fetch_current_prices(product_ids: List[str], store_id: str) -> List[PriceInfo]
- check_availability(product_ids: List[str], store_id: str) -> List[AvailabilityInfo]
- get_store_fees(store_id: str, order_type: str) -> FeeStructure
```

#### Routing & Cost Agent
```python
# MCP Tools Exposed:
- calculate_travel_time(origin: Location, destinations: List[Location]) -> List[TravelInfo]
- get_route_details(origin: Location, destination: Location) -> RouteDetails
- estimate_fuel_cost(distance_miles: float, mpg: float) -> float
- get_tax_rates(zip_code: str) -> TaxInfo
- estimate_shopping_time(item_count: int, store_type: str) -> float
- optimize_multi_store_route(origin: Location, stores: List[Location]) -> OptimizedRoute
```

#### Multi-Store Optimization Agent
```python
# MCP Tools Exposed:
- optimize_shopping_plan(items: List[NormalizedItem], max_stores: int, preferences: OptimizationPrefs) -> List[ShoppingPlan]
- calculate_pareto_frontier(items: List[NormalizedItem], stores: List[Store]) -> ParetoFrontier
- distribute_items_across_stores(items: List[NormalizedItem], selected_stores: List[Store]) -> ItemDistribution
- evaluate_store_combinations(items: List[NormalizedItem], store_combinations: List[List[Store]]) -> List[CombinationScore]
- rebalance_shopping_plan(current_plan: ShoppingPlan, constraints: PlanConstraints) -> ShoppingPlan
```

#### Store Integration Agent
```python
# MCP Tools Exposed:
- list_available_stores(location: Location, max_distance: float) -> List[Store]
- create_cart(store_id: str, items: List[CartItem]) -> CartResponse
- schedule_pickup(store_id: str, cart_id: str, time_slot: str) -> ScheduleResponse
- check_store_capacity(store_id: str, time_slot: str) -> CapacityInfo
```

### 3.4 Agent Registration System
- **Database**: AWS RDS (PostgreSQL)
- **Configuration Management**: AWS Systems Manager Parameter Store
- **User Management**: Per-user agent availability and preferences

**Tables:**
```sql
-- Agent registry
agents (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    description TEXT,
    mcp_endpoint URL,
    tools JSONB,
    status ENUM('active', 'inactive', 'maintenance'),
    version VARCHAR(50),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- User agent permissions
user_agent_config (
    user_id UUID,
    agent_id UUID,
    enabled BOOLEAN DEFAULT true,
    config JSONB,
    PRIMARY KEY (user_id, agent_id)
);

-- Agent health monitoring
agent_health (
    agent_id UUID,
    endpoint URL,
    last_ping TIMESTAMP,
    response_time_ms INTEGER,
    error_count INTEGER,
    status ENUM('healthy', 'degraded', 'unhealthy')
);
```

## 4) Bedrock AgentCore MCP Integration

### 4.1 Bedrock-Hosted MCP Agents
```python
# Each agent deployed as a Bedrock AgentCore MCP server
# Using Bedrock's native MCP server framework

from bedrock_mcp import BedrockMCPServer
from pydantic import BaseModel

class ItemParserAgent(BedrockMCPServer):
    def __init__(self):
        super().__init__(
            name="item-parser-agent",
            description="Parses and normalizes grocery lists"
        )

    @self.tool("parse_grocery_list")
    def parse_grocery_list(self, raw_text: str) -> List[GroceryItem]:
        """Parse natural language grocery list into structured items."""
        # Implementation using Bedrock's LLM integration
        pass

    @self.tool("normalize_quantities") 
    def normalize_quantities(self, items: List[Item]) -> List[NormalizedItem]:
        """Normalize quantities and units across items."""
        pass
```

### 4.2 Agent-to-Agent Communication (Internal MCP)
```python
# Orchestration agent calls other agents via Bedrock's MCP framework
class OrchestrationAgent(BedrockMCPServer):
    def __init__(self):
        super().__init__(name="orchestration-agent")
        self.mcp_client = BedrockMCPClient()
    
    async def process_grocery_request(self, user_request: str, preferences: dict):
        # Call Item Parser Agent
        parsed_items = await self.mcp_client.call_agent(
            "item-parser-agent", 
            "parse_grocery_list", 
            raw_text=user_request
        )
        
        # Call Multi-Store Optimization Agent  
        optimized_plans = await self.mcp_client.call_agent(
            "optimization-agent",
            "optimize_shopping_plan",
            items=parsed_items,
            preferences=preferences
        )
        
        # Call Route Agent for each plan
        for plan in optimized_plans:
            route_details = await self.mcp_client.call_agent(
                "routing-agent",
                "optimize_multi_store_route", 
                stores=plan.store_visits
            )
            plan.route = route_details
        
        return optimized_plans
```

### 4.3 External Agent Integration (HTTP Streamable MCP)
```python
# For external agents not hosted in Bedrock
class ExternalAgentProxy(BedrockMCPServer):
    def __init__(self, external_endpoint: str):
        super().__init__(name="external-agent-proxy")
        self.external_client = HTTPMCPClient(
            endpoint=external_endpoint,
            streaming=True
        )
    
    async def proxy_tool_call(self, tool_name: str, **kwargs):
        """Proxy tool calls to external MCP agents via HTTP."""
        return await self.external_client.call_tool(tool_name, **kwargs)
```

### 4.4 Bedrock AgentCore Benefits
- **Managed Infrastructure**: No need to manage containers, scaling, or health checks
- **Integrated Security**: Built-in IAM, VPC, and encryption
- **Auto-scaling**: Agents scale based on demand automatically  
- **Monitoring**: Native CloudWatch integration for all agents
- **Cost Optimization**: Pay per use, no idle infrastructure costs
- **Agent Discovery**: Built-in registry for agent-to-agent communication

## 5) AWS Infrastructure

### 5.1 Core Services
- **AWS Bedrock AgentCore**: Orchestration agent hosting
- **AWS EKS**: NextJS application and FastMCP servers
- **AWS RDS (PostgreSQL)**: User data, agent registry, and transactional data
- **AWS ElastiCache (Redis)**: Session state, caching, and pub/sub
- **AWS OpenSearch**: Product catalogs and vector search
- **AWS API Gateway**: WebSocket and REST API management
- **AWS Cognito**: User authentication and authorization
- **AWS Systems Manager**: Configuration and secrets management

### 5.2 Deployment Architecture
```yaml
# AWS Services Layout
AWS Bedrock AgentCore:
├── orchestration-agent (Primary Strands agent)
├── item-parser-agent (MCP Server)
├── catalog-matching-agent (MCP Server)  
├── price-availability-agent (MCP Server)
├── routing-cost-agent (MCP Server)
├── optimization-agent (MCP Server)
├── store-integration-agent (MCP Server)
└── external-agent-proxies (HTTP MCP bridges)

AWS EKS (Single Cluster):
├── nextjs-frontend (React app)
└── agent-registry-service (Management API - optional)

AWS Managed Services:
├── RDS PostgreSQL (Agent registry & user data)
├── ElastiCache Redis (Caching & sessions)
├── OpenSearch (Product catalog search)
├── API Gateway (WebSocket & REST endpoints)
├── Cognito (Authentication)
└── Systems Manager (Configuration)
```

### 5.3 Networking & Security
- **VPC**: Private subnets for agents, public subnets for ALB
- **Security Groups**: Restricted communication between components
- **IAM Roles**: Fine-grained permissions per service
- **Secrets**: AWS Secrets Manager for API keys and credentials

## 6) User Experience Flow

### 6.1 Multi-Store Optimization Workflow
1. **Grocery List Input**: User pastes or types comprehensive grocery list (20-50 items)
2. **Preference Setting**: Configure maximum stores (1-5), distance limit, cost/time priority
3. **Time Constraint**: Optional maximum total shopping time
4. **Agent Orchestration**: System analyzes all store combinations and item distributions
5. **Optimization Results**: Present 3-5 Pareto-optimal plans with trade-off analysis
6. **Interactive Selection**: User explores options on map with route visualization
7. **Final Plan**: Select preferred option with detailed breakdown and shopping list distribution

### 6.2 Example User Flow
```
User: "Here's my grocery list for the week: [pastes 25 items]. I'm willing to visit up to 3 stores to get the best deals, but I don't want to spend more than 2 hours total including travel time."

Agent: "I'll optimize your 25-item grocery list across up to 3 stores within your 2-hour limit. Let me analyze prices and calculate the best combinations..."

[Multi-Store Optimization Agent runs combinatorial analysis]
[Price Agent fetches current prices from 8 nearby stores]  
[Route Agent calculates travel times for all store combinations]

Agent: "I found several great options! Here are the top 3 combinations:

**Option 1: 2 stores, $67.34 total, 1h 15min**
- Walmart (18 items): $52.15 + 25min shopping + 12min drive
- Aldi (7 items): $15.19 + 15min shopping + 23min round-trip
- Total savings: $18.43 vs single store

**Option 2: 3 stores, $61.89 total, 1h 45min** 
- Costco (bulk items): $31.20 + 20min + 18min drive
- Kroger (produce): $18.44 + 18min + 15min drive  
- Target (specialty): $12.25 + 12min + 32min drive
- Total savings: $23.88 vs single store

**Option 3: 1 store, $85.77 total, 52min**
- Whole Foods (all items): convenience option

The map shows your optimal routes. Which option interests you most?"

[Interactive map displays all three route options with color coding]
```

## 7) Multi-Store Optimization Architecture

### 7.1 Optimization Data Models
```python
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple

class OptimizationObjective(Enum):
    MINIMIZE_COST = "minimize_cost"
    MINIMIZE_TIME = "minimize_time"
    BALANCED = "balanced"

@dataclass
class OptimizationPreferences:
    max_stores: int  # 1-5 stores user is willing to visit
    max_total_time_minutes: Optional[int]  # Total time constraint
    cost_weight: float = 0.7  # 0.0-1.0, higher = prioritize cost savings
    time_weight: float = 0.3  # 0.0-1.0, higher = prioritize time savings
    max_distance_miles: float = 10.0
    preferred_stores: List[str] = []
    avoid_stores: List[str] = []

@dataclass
class StoreVisit:
    store_id: str
    store_name: str
    items: List[NormalizedItem]
    subtotal: float
    estimated_shopping_time: float
    store_fees: float

@dataclass
class ShoppingPlan:
    plan_id: str
    store_visits: List[StoreVisit]
    route: OptimizedRoute
    total_cost: float  # Items + fees + fuel
    total_time: float  # Travel + shopping
    total_savings: float  # Compared to single best store
    efficiency_score: float  # Cost savings per minute spent
    pareto_optimal: bool

@dataclass
class ParetoFrontier:
    optimal_plans: List[ShoppingPlan]
    dominated_plans: List[ShoppingPlan]
    cost_range: Tuple[float, float]
    time_range: Tuple[float, float]

@dataclass
class ItemDistribution:
    item_assignments: Dict[str, str]  # item_id -> store_id
    store_item_counts: Dict[str, int]
    unavailable_items: List[NormalizedItem]
    substitution_suggestions: List[SubstitutionSuggestion]
```

### 7.2 Multi-Store Optimization Algorithm
```python
class MultiStoreOptimizer:
    def __init__(self, route_optimizer: RouteOptimizer):
        self.route_optimizer = route_optimizer
        self.cache = {}
    
    async def optimize_shopping_plan(
        self, 
        items: List[NormalizedItem], 
        available_stores: List[Store],
        user_location: Location,
        preferences: OptimizationPreferences
    ) -> List[ShoppingPlan]:
        """
        Find optimal shopping plans using multi-objective optimization.
        Returns Pareto-optimal solutions ranked by user preferences.
        """
        
        # Step 1: Get item prices and availability at all stores
        store_catalogs = await self._fetch_store_catalogs(items, available_stores)
        
        # Step 2: Generate feasible store combinations up to max_stores
        store_combinations = self._generate_store_combinations(
            available_stores, preferences.max_stores
        )
        
        # Step 3: For each combination, solve item assignment problem
        candidate_plans = []
        for stores in store_combinations:
            plan = await self._optimize_items_for_stores(
                items, stores, store_catalogs, user_location, preferences
            )
            if plan and self._meets_constraints(plan, preferences):
                candidate_plans.append(plan)
        
        # Step 4: Calculate Pareto frontier
        pareto_frontier = self._calculate_pareto_frontier(candidate_plans)
        
        # Step 5: Rank by user preferences
        return self._rank_by_preferences(pareto_frontier.optimal_plans, preferences)
    
    def _generate_store_combinations(self, stores: List[Store], max_stores: int) -> List[List[Store]]:
        """Generate all feasible combinations of stores up to max_stores."""
        from itertools import combinations
        
        combinations_list = []
        for r in range(1, max_stores + 1):
            for combo in combinations(stores, r):
                combinations_list.append(list(combo))
        
        return combinations_list
    
    async def _optimize_items_for_stores(
        self,
        items: List[NormalizedItem],
        stores: List[Store], 
        store_catalogs: Dict[str, StoreCatalog],
        user_location: Location,
        preferences: OptimizationPreferences
    ) -> Optional[ShoppingPlan]:
        """
        For a given set of stores, find optimal assignment of items to stores.
        This is a variant of the multi-dimensional knapsack problem.
        """
        
        # Build cost matrix: items x stores
        cost_matrix = {}
        availability_matrix = {}
        
        for item in items:
            cost_matrix[item.id] = {}
            availability_matrix[item.id] = {}
            for store in stores:
                catalog = store_catalogs[store.id]
                if item.id in catalog.items:
                    product = catalog.items[item.id]
                    cost_matrix[item.id][store.id] = product.price * item.quantity
                    availability_matrix[item.id][store.id] = product.available
                else:
                    cost_matrix[item.id][store.id] = float('inf')
                    availability_matrix[item.id][store.id] = False
        
        # Solve assignment using dynamic programming or greedy heuristic
        assignment = self._solve_item_assignment(cost_matrix, availability_matrix, stores)
        
        if not assignment:
            return None
            
        # Build store visits
        store_visits = []
        for store in stores:
            assigned_items = [item for item in items if assignment.get(item.id) == store.id]
            if assigned_items:
                subtotal = sum(cost_matrix[item.id][store.id] for item in assigned_items)
                shopping_time = self._estimate_shopping_time(len(assigned_items), store.type)
                
                store_visits.append(StoreVisit(
                    store_id=store.id,
                    store_name=store.name,
                    items=assigned_items,
                    subtotal=subtotal,
                    estimated_shopping_time=shopping_time,
                    store_fees=await self._get_store_fees(store.id)
                ))
        
        # Calculate optimal route
        route = await self.route_optimizer.optimize_multi_store_route(
            user_location,
            [StoreVisit(sv.store_id, Store.from_id(sv.store_id).location, sv.items, sv.estimated_shopping_time) 
             for sv in store_visits]
        )
        
        # Calculate totals
        total_cost = sum(sv.subtotal + sv.store_fees for sv in store_visits) + route.total_fuel_cost
        total_time = route.total_time
        
        # Calculate savings vs best single store
        best_single_store_cost = await self._get_best_single_store_cost(items, available_stores)
        total_savings = max(0, best_single_store_cost - total_cost)
        
        efficiency_score = total_savings / total_time if total_time > 0 else 0
        
        return ShoppingPlan(
            plan_id=f"plan_{hash((tuple(stores), tuple(items)))}",
            store_visits=store_visits,
            route=route,
            total_cost=total_cost,
            total_time=total_time,
            total_savings=total_savings,
            efficiency_score=efficiency_score,
            pareto_optimal=False  # Will be set later
        )
    
    def _solve_item_assignment(
        self, 
        cost_matrix: Dict, 
        availability_matrix: Dict, 
        stores: List[Store]
    ) -> Dict[str, str]:
        """
        Solve item-to-store assignment problem.
        Uses greedy heuristic: assign each item to cheapest available store.
        """
        assignment = {}
        
        for item_id, store_costs in cost_matrix.items():
            best_store = None
            best_cost = float('inf')
            
            for store in stores:
                store_id = store.id
                if (availability_matrix[item_id].get(store_id, False) and 
                    store_costs.get(store_id, float('inf')) < best_cost):
                    best_cost = store_costs[store_id]
                    best_store = store_id
            
            if best_store:
                assignment[item_id] = best_store
        
        return assignment
    
    def _calculate_pareto_frontier(self, plans: List[ShoppingPlan]) -> ParetoFrontier:
        """Calculate Pareto frontier for cost vs time trade-off."""
        if not plans:
            return ParetoFrontier([], [], (0, 0), (0, 0))
        
        # Sort plans by cost
        plans_by_cost = sorted(plans, key=lambda p: p.total_cost)
        
        optimal_plans = []
        dominated_plans = []
        
        for plan in plans_by_cost:
            is_dominated = False
            for optimal in optimal_plans:
                if (optimal.total_cost <= plan.total_cost and 
                    optimal.total_time <= plan.total_time and
                    (optimal.total_cost < plan.total_cost or optimal.total_time < plan.total_time)):
                    is_dominated = True
                    break
            
            if not is_dominated:
                # Remove any existing optimal plans that this plan dominates
                optimal_plans = [p for p in optimal_plans 
                               if not (plan.total_cost <= p.total_cost and 
                                      plan.total_time <= p.total_time and
                                      (plan.total_cost < p.total_cost or plan.total_time < p.total_time))]
                optimal_plans.append(plan)
                plan.pareto_optimal = True
            else:
                dominated_plans.append(plan)
        
        cost_range = (min(p.total_cost for p in plans), max(p.total_cost for p in plans))
        time_range = (min(p.total_time for p in plans), max(p.total_time for p in plans))
        
        return ParetoFrontier(optimal_plans, dominated_plans, cost_range, time_range)
    
    def _rank_by_preferences(self, plans: List[ShoppingPlan], prefs: OptimizationPreferences) -> List[ShoppingPlan]:
        """Rank Pareto-optimal plans by user preferences."""
        def score_plan(plan: ShoppingPlan) -> float:
            # Normalize cost and time to 0-1 range for comparison
            max_cost = max(p.total_cost for p in plans) if plans else 1
            max_time = max(p.total_time for p in plans) if plans else 1
            
            normalized_cost = 1 - (plan.total_cost / max_cost)  # Higher is better (lower cost)
            normalized_time = 1 - (plan.total_time / max_time)  # Higher is better (lower time)
            
            return (prefs.cost_weight * normalized_cost + 
                   prefs.time_weight * normalized_time +
                   0.1 * (plan.efficiency_score / 100))  # Bonus for efficiency
        
        return sorted(plans, key=score_plan, reverse=True)
```

### 7.3 Frontend Optimization Interface
```typescript
// components/OptimizationInterface.tsx
interface OptimizationPreferences {
  maxStores: number;
  maxTotalTimeMinutes?: number;
  costWeight: number;
  timeWeight: number;
  maxDistanceMiles: number;
}

interface ShoppingPlanResult {
  planId: string;
  storeVisits: StoreVisit[];
  route: OptimizedRoute;
  totalCost: number;
  totalTime: number;
  totalSavings: number;
  efficiencyScore: number;
  paretoOptimal: boolean;
}

export function OptimizationInterface({ groceryList }: { groceryList: string[] }) {
  const [preferences, setPreferences] = useState<OptimizationPreferences>({
    maxStores: 2,
    costWeight: 0.7,
    timeWeight: 0.3,
    maxDistanceMiles: 10
  });
  
  const [optimizationResults, setOptimizationResults] = useState<ShoppingPlanResult[]>([]);
  const [selectedPlan, setSelectedPlan] = useState<string | null>(null);
  const [isOptimizing, setIsOptimizing] = useState(false);

  const handleOptimize = async () => {
    setIsOptimizing(true);
    try {
      const response = await fetch('/api/optimize-shopping', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          items: groceryList,
          preferences,
          userLocation: await getUserLocation()
        })
      });
      
      const results = await response.json();
      setOptimizationResults(results.plans);
      if (results.plans.length > 0) {
        setSelectedPlan(results.plans[0].planId);
      }
    } catch (error) {
      console.error('Optimization failed:', error);
    } finally {
      setIsOptimizing(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Preferences Panel */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Shopping Preferences</h3>
        
        <div className="grid grid-cols-2 gap-6">
          <div>
            <Label>Maximum stores to visit: {preferences.maxStores}</Label>
            <Slider
              value={[preferences.maxStores]}
              onValueChange={([value]) => setPreferences(p => ({ ...p, maxStores: value }))}
              min={1}
              max={5}
              step={1}
              className="mt-2"
            />
          </div>
          
          <div>
            <Label>Maximum distance: {preferences.maxDistanceMiles} miles</Label>
            <Slider
              value={[preferences.maxDistanceMiles]}
              onValueChange={([value]) => setPreferences(p => ({ ...p, maxDistanceMiles: value }))}
              min={1}
              max={25}
              step={0.5}
              className="mt-2"
            />
          </div>
          
          <div>
            <Label>Priority: Cost vs Time</Label>
            <div className="flex items-center space-x-2 mt-2">
              <span className="text-sm">Cost</span>
              <Slider
                value={[preferences.costWeight]}
                onValueChange={([value]) => setPreferences(p => ({ 
                  ...p, 
                  costWeight: value, 
                  timeWeight: 1 - value 
                }))}
                min={0}
                max={1}
                step={0.1}
                className="flex-1"
              />
              <span className="text-sm">Time</span>
            </div>
          </div>
          
          <div>
            <Label>Maximum total time (optional)</Label>
            <Input
              type="number"
              placeholder="e.g., 120 minutes"
              value={preferences.maxTotalTimeMinutes || ''}
              onChange={(e) => setPreferences(p => ({ 
                ...p, 
                maxTotalTimeMinutes: e.target.value ? parseInt(e.target.value) : undefined 
              }))}
            />
          </div>
        </div>
        
        <Button 
          onClick={handleOptimize} 
          disabled={isOptimizing || groceryList.length === 0}
          className="mt-4 w-full"
        >
          {isOptimizing ? 'Optimizing...' : 'Find Best Shopping Plans'}
        </Button>
      </Card>

      {/* Results */}
      {optimizationResults.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Plans List */}
          <Card className="p-4">
            <h3 className="font-semibold mb-4">Shopping Options</h3>
            <div className="space-y-3">
              {optimizationResults.map((plan, index) => (
                <div
                  key={plan.planId}
                  className={`p-3 rounded border cursor-pointer transition-colors ${
                    selectedPlan === plan.planId 
                      ? 'border-blue-500 bg-blue-50' 
                      : 'border-gray-200 hover:bg-gray-50'
                  }`}
                  onClick={() => setSelectedPlan(plan.planId)}
                >
                  <div className="flex justify-between items-start mb-2">
                    <span className="font-medium">Option {index + 1}</span>
                    {plan.paretoOptimal && (
                      <Badge variant="secondary">Optimal</Badge>
                    )}
                  </div>
                  
                  <div className="text-sm text-gray-600 space-y-1">
                    <div>{plan.storeVisits.length} store{plan.storeVisits.length > 1 ? 's' : ''}</div>
                    <div className="font-medium text-green-600">
                      ${plan.totalCost.toFixed(2)} total