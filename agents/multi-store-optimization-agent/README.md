# Multi-Store Optimization Agent for GroceryOptima

The Multi-Store Optimization Agent is an advanced combinatorial optimization service that intelligently distributes grocery shopping across multiple stores to achieve optimal cost, time, and convenience trade-offs. It uses sophisticated algorithms to solve complex shopping optimization problems while respecting user constraints and preferences.

## 🚀 Features

- **Advanced Combinatorial Algorithms**: Greedy, Genetic, Dynamic Programming, and Hybrid optimization
- **Multi-Objective Optimization**: Simultaneous optimization of cost, time, environmental impact, and convenience
- **Constraint-Based Optimization**: Hard and soft constraints for budgets, time limits, store hours, and preferences
- **Real-Time Integration**: Seamless integration with Item Parser, Catalog Matching, Price & Availability, and Routing & Cost agents
- **Alternative Solution Generation**: Multiple shopping strategies with detailed trade-off analysis
- **Intelligent Product Distribution**: Optimal assignment of products to stores based on availability, price, and logistics
- **Learning & Adaptation**: Continuous improvement from user preferences and shopping patterns
- **Batch Processing**: Efficient optimization of multiple shopping scenarios simultaneously

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Optimization Algorithms](#optimization-algorithms)
- [Multi-Objective Optimization](#multi-objective-optimization)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Performance](#performance)
- [Examples](#examples)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- MCP Framework (already installed)
- NumPy (for advanced algorithms)
- Optional: scikit-learn (for machine learning features)

### Installation

```bash
# Navigate to the Multi-Store Optimization Agent directory
cd agents/multi-store-optimization-agent

# Install dependencies
pip install -r ../mcp-framework/requirements.txt
pip install numpy

# For advanced features
pip install scikit-learn pandas
```

## 🚀 Quick Start

### Basic Shopping Optimization

```python
from agents.multi_store_optimization_agent import (
    MultiStoreOptimizationAgent, OptimizationRequest,
    ProductRequirement, StoreInfo, OptimizationObjective
)

# Create the agent
agent = MultiStoreOptimizationAgent()
await agent.initialize()

# Define products to purchase
products = [
    ProductRequirement("milk", 1, "gallon", must_have=True),
    ProductRequirement("bread", 1, "loaf", must_have=True),
    ProductRequirement("eggs", 1, "dozen", must_have=True),
    ProductRequirement("bananas", 6, "count", must_have=False)
]

# Define available stores
stores = [
    StoreInfo("walmart", "Walmart", {"lat": 40.7128, "lng": -74.0060}),
    StoreInfo("target", "Target", {"lat": 40.7589, "lng": -73.9851}),
    StoreInfo("whole_foods", "Whole Foods", {"lat": 40.7505, "lng": -73.9934})
]

# Create optimization request
request = OptimizationRequest(
    products=products,
    available_stores=stores,
    user_location={"lat": 40.7282, "lng": -73.7949},
    optimization_objective=OptimizationObjective.BEST_VALUE,
    max_solutions=3
)

# Optimize shopping plan
result = await agent.optimize_shopping(request)

print(f"Optimal cost: ${result.optimal_solution.total_cost:.2f}")
print(f"Total time: {result.optimal_solution.total_time:.0f} minutes")
print(f"Stores to visit: {', '.join(result.optimal_solution.stores)}")
```

### Constraint-Based Optimization

```python
from agents.multi_store_optimization_agent import OptimizationConstraint, ConstraintType

# Add budget constraint
budget_constraint = OptimizationConstraint(
    constraint_type=ConstraintType.BUDGET,
    value=50.0,
    hard_constraint=True
)

# Add time constraint
time_constraint = OptimizationConstraint(
    constraint_type=ConstraintType.TIME_LIMIT,
    value=90.0,  # 90 minutes
    hard_constraint=False
)

request = OptimizationRequest(
    products=products,
    available_stores=stores,
    user_location=user_location,
    constraints=[budget_constraint, time_constraint],
    optimization_objective=OptimizationObjective.BEST_VALUE
)

result = await agent.optimize_shopping(request)

print(f"Cost within budget: ${result.optimal_solution.total_cost:.2f}")
print(f"Time within limit: {result.optimal_solution.total_time <= 90}")
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Optimization   │ -> │   Algorithm      │ -> │   Solution      │
│    Request      │    │   Selection      │    │   Generation    │
│                 │    │                  │    │                 │
│ • Products      │    │ • Greedy         │    │ • Product       │
│ • Constraints   │    │ • Genetic        │    │   Assignment    │
│ • Objectives    │    │ • Dynamic Prog   │    │ • Route Opt     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Constraint     │    │  Objective       │    │  Trade-off      │
│  Validation     │    │  Evaluation      │    │  Analysis       │
│                 │    │                  │    │                 │
│ • Hard/Soft     │    │ • Multi-Obj      │    │ • Pareto Front  │
│ • Feasibility   │    │  Optimization    │    │ • Sensitivity   │
│ • Penalty Calc  │    │ • Score Comb     │    │ • Alternatives  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │  Optimized Plan    │
                    │                    │
                    │ • Shopping Route   │
                    │ • Cost Breakdown   │
                    │ • Recommendations  │
                    │ • Alternative      │
                    │   Strategies       │
                    └────────────────────┘
```

### Optimization Flow

1. **Request Processing**: Parse products, stores, constraints, and objectives
2. **Data Integration**: Gather pricing, availability, and routing data from other agents
3. **Algorithm Selection**: Choose appropriate optimization algorithm based on problem complexity
4. **Solution Generation**: Apply combinatorial algorithms to find optimal product-store assignments
5. **Constraint Validation**: Check hard and soft constraints, apply penalties for violations
6. **Objective Evaluation**: Calculate multi-objective scores and trade-offs
7. **Alternative Generation**: Create alternative solutions for user choice
8. **Result Compilation**: Generate comprehensive shopping plan with recommendations

## 🎯 Optimization Algorithms

### Available Algorithms

#### 1. Greedy Algorithm (`greedy`)
- **Approach**: Make locally optimal choices at each step
- **Best For**: Fast optimization, good results for simple scenarios
- **Speed**: Very fast (< 1 second)
- **Use Case**: Basic shopping optimization with straightforward constraints

#### 2. Genetic Algorithm (`genetic_algorithm`)
- **Approach**: Evolutionary optimization using population-based search
- **Best For**: Complex multi-objective problems, constraint satisfaction
- **Speed**: Moderate (10-30 seconds)
- **Use Case**: Advanced optimization with multiple competing objectives

#### 3. Dynamic Programming (`dynamic_programming`)
- **Approach**: Break down complex problems into simpler subproblems
- **Best For**: Optimal solutions with limited product/store combinations
- **Speed**: Fast to moderate depending on state space
- **Use Case**: Small to medium optimization problems with exact solutions needed

#### 4. Simulated Annealing (`simulated_annealing`)
- **Approach**: Probabilistic optimization inspired by annealing process
- **Best For**: Escaping local optima, constraint optimization
- **Speed**: Moderate (5-20 seconds)
- **Use Case**: Complex constraint satisfaction problems

### Algorithm Selection Logic

```python
# Automatic algorithm selection based on problem characteristics
def select_algorithm(products, stores, constraints):
    n_products = len(products)
    n_stores = len(stores)
    n_constraints = len([c for c in constraints if c.hard_constraint])

    if n_products <= 5 and n_stores <= 3:
        return OptimizationAlgorithm.GREEDY
    elif n_constraints > 2 or n_products > 10:
        return OptimizationAlgorithm.GENETIC_ALGORITHM
    elif n_products <= 15 and n_stores <= 8:
        return OptimizationAlgorithm.DYNAMIC_PROGRAMMING
    else:
        return OptimizationAlgorithm.SIMULATED_ANNEALING
```

## 🎯 Multi-Objective Optimization

### Supported Objectives

#### Primary Objectives
- **Minimum Cost**: Minimize total shopping cost including fuel and tolls
- **Minimum Time**: Minimize total shopping time including travel and shopping
- **Best Value**: Balance cost and quality for maximum value
- **Environmental**: Minimize environmental impact (CO2, transportation efficiency)
- **Convenience**: Maximize convenience (store proximity, parking, hours)

#### Multi-Objective Framework
```python
# Weighted objective combination
objectives = {
    "cost": 0.35,           # 35% weight
    "time": 0.30,           # 30% weight
    "convenience": 0.20,    # 20% weight
    "environmental": 0.10,  # 10% weight
    "quality": 0.05         # 5% weight
}

# Calculate combined score
total_score = sum(
    normalized_score(objective) * weight
    for objective, weight in objectives.items()
)
```

### Pareto Optimization

```python
# Find Pareto-optimal solutions (no solution dominates another)
pareto_front = []
for solution in all_solutions:
    is_dominated = False
    for other in all_solutions:
        if (other.cost <= solution.cost and other.time <= solution.time and
            other != solution and (other.cost < solution.cost or other.time < solution.time)):
            is_dominated = True
            break

    if not is_dominated:
        pareto_front.append(solution)
```

## 🔧 API Reference

### Core Classes

#### OptimizationRequest
```python
@dataclass
class OptimizationRequest:
    products: List[ProductRequirement]              # Products to optimize
    available_stores: List[StoreInfo]              # Available stores
    user_location: Dict[str, float]                # User coordinates
    user_preferences: Dict[str, Any] = {}          # User preferences
    constraints: List[OptimizationConstraint] = [] # Optimization constraints
    optimization_objective: OptimizationObjective = BEST_VALUE
    algorithm: OptimizationAlgorithm = GREEDY      # Algorithm to use
    max_solutions: int = 3                         # Max alternative solutions
    time_limit_seconds: int = 30                   # Time limit
    include_alternatives: bool = True              # Generate alternatives
    detailed_analysis: bool = False                # Detailed analysis
```

#### OptimizationResult
```python
@dataclass
class OptimizationResult:
    optimal_solution: ShoppingTrip                 # Best shopping plan
    alternative_solutions: List[ShoppingTrip] = [] # Alternative plans
    optimization_score: float = 0.0                # Quality score
    total_savings: float = 0.0                     # Savings vs average
    processing_time: float = 0.0                   # Computation time
    algorithm_used: OptimizationAlgorithm = GREEDY
    constraints_satisfied: Dict[str, bool] = {}    # Constraint status
    trade_off_analysis: Dict[str, Any] = {}        # Trade-off data
    recommendations: List[str] = []                # Recommendations
```

#### ProductRequirement
```python
@dataclass
class ProductRequirement:
    product_name: str                              # Product name
    quantity: float = 1.0                          # Required quantity
    unit: str = "item"                             # Unit of measure
    preferred_brands: List[str] = []               # Brand preferences
    acceptable_substitutes: List[str] = []         # Acceptable substitutes
    dietary_restrictions: List[str] = []           # Dietary constraints
    max_price_per_unit: Optional[float] = None     # Maximum price
    min_quality_score: float = 0.0                 # Minimum quality
    must_have: bool = True                         # Required product
    category: Optional[str] = None                 # Product category
```

### MCP Message Handlers

#### `optimize_shopping`
Optimize shopping across multiple stores.

```json
{
  "method": "optimize_shopping",
  "params": {
    "products": [
      {
        "name": "milk",
        "quantity": 1,
        "unit": "gallon",
        "must_have": true,
        "category": "dairy"
      }
    ],
    "available_stores": [
      {
        "store_id": "walmart",
        "store_name": "Walmart",
        "location": {"lat": 40.7128, "lng": -74.0060}
      }
    ],
    "user_location": {"lat": 40.7282, "lng": -73.7949},
    "optimization_objective": "best_value",
    "constraints": [
      {
        "type": "budget",
        "value": 50.0,
        "hard_constraint": true
      }
    ]
  }
}
```

#### `compare_optimization_strategies`
Compare different optimization strategies.

```json
{
  "method": "compare_optimization_strategies",
  "params": {
    "products": [...],
    "available_stores": [...],
    "user_location": {...},
    "strategies": ["minimum_cost", "minimum_time", "best_value"]
  }
}
```

#### `optimize_with_constraints`
Optimize with specific constraints.

```json
{
  "method": "optimize_with_constraints",
  "params": {
    "products": [...],
    "available_stores": [...],
    "user_location": {...},
    "constraints": [
      {
        "type": "budget",
        "value": 100.0,
        "hard_constraint": true
      },
      {
        "type": "time_limit",
        "value": 120.0,
        "hard_constraint": false
      }
    ]
  }
}
```

#### `analyze_trade_offs`
Analyze trade-offs between objectives.

```json
{
  "method": "analyze_trade_offs",
  "params": {
    "products": [...],
    "available_stores": [...],
    "user_location": {...}
  }
}
```

#### `find_best_stores`
Find optimal stores for specific products.

```json
{
  "method": "find_best_stores",
  "params": {
    "products": [...],
    "available_stores": [...],
    "user_location": {...},
    "criteria": "price"
  }
}
```

#### `batch_optimize`
Process multiple optimization requests.

```json
{
  "method": "batch_optimize",
  "params": {
    "optimization_requests": [
      {
        "products": [...],
        "available_stores": [...],
        "user_location": {...}
      }
    ]
  }
}
```

## ⚙️ Configuration

### Environment Variables

```bash
# Algorithm Configuration
export OPTIMIZATION_DEFAULT_ALGORITHM="greedy"
export OPTIMIZATION_MAX_COMPUTATION_TIME=30
export OPTIMIZATION_MAX_ITERATIONS=10000

# Objective Configuration
export OPTIMIZATION_NORMALIZE_OBJECTIVES="true"
export OPTIMIZATION_MAX_PARETO_SOLUTIONS=5

# Constraint Configuration
export OPTIMIZATION_MAX_PRODUCTS=50
export OPTIMIZATION_MAX_STORES=20
export OPTIMIZATION_BUDGET_BUFFER=10.0

# Performance Configuration
export OPTIMIZATION_MAX_CONCURRENT=20
export OPTIMIZATION_ENABLE_CACHING="true"
export OPTIMIZATION_CACHE_SIZE=1000

# Learning Configuration
export OPTIMIZATION_LEARNING="true"
export OPTIMIZATION_ENABLE_RECOMMENDATIONS="true"
```

### Configuration File

```python
from agents.multi_store_optimization_agent.config import MultiStoreOptimizationConfig

config = MultiStoreOptimizationConfig(
    algorithm=AlgorithmConfig(
        default_algorithm="greedy",
        max_computation_time_seconds=30,
        genetic_algorithm=GeneticAlgorithmConfig(
            population_size=50,
            generations=100,
            mutation_rate=0.1
        )
    ),
    constraints=ConstraintConfig(
        supported_constraints=["budget", "time_limit", "store_hours"],
        hard_constraints=["budget", "product_availability"],
        default_budget_buffer_percent=10.0
    ),
    objectives=ObjectiveConfig(
        supported_objectives=["minimum_cost", "minimum_time", "best_value"],
        normalize_objectives=True,
        default_weights={
            "cost": 0.4,
            "time": 0.3,
            "convenience": 0.3
        }
    ),
    performance=PerformanceConfig(
        max_concurrent_optimizations=20,
        enable_caching=True,
        cache_ttl_seconds=300
    )
)
```

### Advanced Algorithm Configuration

```python
# Genetic Algorithm Configuration
config.algorithm.genetic_algorithm = {
    "population_size": 100,
    "generations": 200,
    "mutation_rate": 0.15,
    "crossover_rate": 0.85,
    "tournament_size": 5,
    "elitism_rate": 0.1
}

# Multi-Objective Configuration
config.objectives.multi_objective_enabled = True
config.objectives.pareto_optimization = True
config.objectives.objective_weights = {
    "cost": 0.35,
    "time": 0.30,
    "convenience": 0.20,
    "environmental": 0.10,
    "quality": 0.05
}
```

## 📊 Performance

### Algorithm Performance

| Algorithm | Problem Size | Time Complexity | Typical Time | Optimality |
|-----------|--------------|-----------------|--------------|------------|
| Greedy | Any | O(n²) | < 1s | Good (80-90%) |
| Genetic | < 50 products | O(pop × gen × n) | 10-30s | Very Good (90-95%) |
| Dynamic Prog | < 25 products | O(n × m × 2ᶜ) | 5-60s | Optimal |
| Simulated Annealing | Any | O(iter × n) | 5-20s | Good (85-95%) |

### Benchmarks

- **Small Problem (5 products, 3 stores)**: < 500ms
- **Medium Problem (15 products, 8 stores)**: < 5s
- **Large Problem (30 products, 15 stores)**: < 30s
- **Batch Processing (10 requests)**: < 60s
- **Cache Hit Rate**: 70-90% for repeated scenarios

### Performance Optimization Features

- **Intelligent Algorithm Selection**: Automatic choice based on problem characteristics
- **Early Termination**: Stop when good enough solution found
- **Parallel Processing**: Concurrent evaluation of multiple solutions
- **Memory Optimization**: Efficient data structures for large problems
- **Incremental Computation**: Resume optimization from previous results

## 💡 Examples

### Basic Shopping Optimization

```python
# Create products and stores
products = [
    ProductRequirement("milk", 1, "gallon", must_have=True),
    ProductRequirement("bread", 1, "loaf", must_have=True),
    ProductRequirement("eggs", 1, "dozen", must_have=True)
]

stores = [
    StoreInfo("walmart", "Walmart", {"lat": 40.7128, "lng": -74.0060}),
    StoreInfo("target", "Target", {"lat": 40.7589, "lng": -73.9851}),
    StoreInfo("whole_foods", "Whole Foods", {"lat": 40.7505, "lng": -73.9934})
]

# Optimize for best value
request = OptimizationRequest(
    products=products,
    available_stores=stores,
    user_location={"lat": 40.7282, "lng": -73.7949},
    optimization_objective=OptimizationObjective.BEST_VALUE
)

result = await agent.optimize_shopping(request)

print(f"Optimal cost: ${result.optimal_solution.total_cost:.2f}")
print(f"Stores to visit: {', '.join(result.optimal_solution.stores)}")
```

### Budget-Constrained Optimization

```python
# Add budget constraint
budget_constraint = OptimizationConstraint(
    constraint_type=ConstraintType.BUDGET,
    value=75.0,
    hard_constraint=True
)

time_constraint = OptimizationConstraint(
    constraint_type=ConstraintType.TIME_LIMIT,
    value=90.0,
    hard_constraint=False
)

request = OptimizationRequest(
    products=products,
    available_stores=stores,
    user_location=user_location,
    constraints=[budget_constraint, time_constraint],
    optimization_objective=OptimizationObjective.BEST_VALUE
)

result = await agent.optimize_shopping(request)

print(f"Cost within budget: ${result.optimal_solution.total_cost:.2f}")
print(f"Time within limit: {result.optimal_solution.total_time:.0f} min")
```

### Multi-Objective Trade-off Analysis

```python
# Compare different objectives
objectives = [OptimizationObjective.MINIMUM_COST, OptimizationObjective.MINIMUM_TIME]

results = {}
for objective in objectives:
    request.optimization_objective = objective
    result = await agent.optimize_shopping(request)
    results[objective.value] = {
        "cost": result.optimal_solution.total_cost,
        "time": result.optimal_solution.total_time,
        "stores": result.optimal_solution.stores
    }

print("Objective Comparison:")
for obj, data in results.items():
    print(f"  {obj}: ${data['cost']:.2f}, {data['time']:.0f}min")
```

### Genetic Algorithm for Complex Optimization

```python
# Use genetic algorithm for complex scenarios
request = OptimizationRequest(
    products=larger_product_list,
    available_stores=more_stores,
    user_location=user_location,
    algorithm=OptimizationAlgorithm.GENETIC_ALGORITHM,
    constraints=complex_constraints,
    time_limit_seconds=45
)

result = await agent.optimize_shopping(request)

print(f"Genetic algorithm result: ${result.optimal_solution.total_cost:.2f}")
print(f"Processing time: {result.processing_time:.2f}s")
```

### Batch Processing Multiple Scenarios

```python
# Optimize multiple shopping scenarios
scenarios = [
    {
        "products": basic_groceries,
        "user_location": home_location,
        "constraints": [budget_constraint]
    },
    {
        "products": weekly_groceries,
        "user_location": work_location,
        "constraints": [time_constraint]
    }
]

batch_request = {
    "method": "batch_optimize",
    "params": {
        "optimization_requests": scenarios
    }
}

batch_result = await agent.handle_message(batch_request)

for i, result in enumerate(batch_result["batch_results"]):
    print(f"Scenario {i+1}: ${result['optimal_solution']['total_cost']:.2f}")
```

## 🎯 Best Practices

### Problem Formulation

1. **Define Clear Objectives**: Choose the right optimization objective for your needs
2. **Set Realistic Constraints**: Use hard constraints for must-have requirements
3. **Provide Complete Data**: Include all relevant stores and product information
4. **Consider Trade-offs**: Use multi-objective optimization for complex scenarios

### Algorithm Selection

```python
# Choose algorithm based on problem characteristics
def choose_algorithm(n_products, n_stores, constraints):
    if n_products <= 5 and n_stores <= 3:
        return OptimizationAlgorithm.GREEDY
    elif len([c for c in constraints if c.hard_constraint]) > 2:
        return OptimizationAlgorithm.GENETIC_ALGORITHM
    elif n_products <= 15 and n_stores <= 8:
        return OptimizationAlgorithm.DYNAMIC_PROGRAMMING
    else:
        return OptimizationAlgorithm.SIMULATED_ANNEALING
```

### Constraint Management

```python
# Effective constraint setting
constraints = [
    # Hard constraints (must be satisfied)
    OptimizationConstraint(ConstraintType.BUDGET, 100.0, hard_constraint=True),
    OptimizationConstraint(ConstraintType.PRODUCT_AVAILABILITY, 0.9, hard_constraint=True),

    # Soft constraints (preferences)
    OptimizationConstraint(ConstraintType.TIME_LIMIT, 120.0, weight=0.8, hard_constraint=False),
    OptimizationConstraint(ConstraintType.STORE_DISTANCE, 25.0, weight=0.6, hard_constraint=False)
]
```

### Performance Optimization

```python
# Configure for performance
config = MultiStoreOptimizationConfig(
    performance=PerformanceConfig(
        max_concurrent_optimizations=20,
        enable_caching=True,
        cache_ttl_seconds=600,
        enable_batch_processing=True,
        max_batch_size=25
    ),
    algorithm=AlgorithmConfig(
        early_termination_enabled=True,
        early_termination_threshold=0.95,
        max_computation_time_seconds=30
    )
)
```

### Error Handling and Validation

```python
# Implement comprehensive error handling
async def safe_optimization(agent, request):
    try:
        result = await agent.optimize_shopping(request)

        if result.optimal_solution.total_cost > 1000:
            logger.warning("Unusually high cost detected")

        return result

    except Exception as e:
        logger.error(f"Optimization failed: {e}")
        # Return fallback solution
        return create_fallback_solution(request)
```

### Result Interpretation

```python
# Analyze optimization results
result = await agent.optimize_shopping(request)

print(f"Optimization Score: {result.optimization_score:.2f}")
print(f"Constraints Satisfied: {sum(result.constraints_satisfied.values())}/{len(result.constraints_satisfied)}")

# Check alternative solutions
if result.alternative_solutions:
    print("Alternative options:")
    for i, alt in enumerate(result.alternative_solutions[:3]):
        savings = result.optimal_solution.total_cost - alt.total_cost
        print(f"  Option {i+1}: ${alt.total_cost:.2f} ({savings:+.2f})")

# Review recommendations
for recommendation in result.recommendations:
    print(f"💡 {recommendation}")
```

## 🔍 Troubleshooting

### Common Issues

**Poor Optimization Results**
```python
# Check data quality
if len(request.products) == 0:
    print("Error: No products specified")

if len(request.available_stores) == 0:
    print("Error: No stores available")

# Verify constraints are reasonable
for constraint in request.constraints:
    if constraint.hard_constraint and not is_constraint_satisfiable(constraint):
        print(f"Hard constraint may be unsatisfiable: {constraint.constraint_type}")
```

**Slow Performance**
```python
# Adjust algorithm parameters
config.algorithm.max_computation_time_seconds = 15
config.algorithm.genetic_algorithm.generations = 50

# Use simpler algorithm
request.algorithm = OptimizationAlgorithm.GREEDY

# Enable caching
config.performance.enable_caching = True
```

**Constraint Violations**
```python
# Check constraint feasibility
for constraint in request.constraints:
    if constraint.hard_constraint:
        violation_check = check_constraint_feasibility(constraint, request)
        if not violation_check.feasible:
            print(f"Hard constraint violation: {constraint.constraint_type}")

# Relax constraints if needed
for constraint in request.constraints:
    if constraint.hard_constraint and is_too_restrictive(constraint):
        constraint.hard_constraint = False
        constraint.weight = 0.8
```

**Memory Issues**
```python
# Reduce algorithm complexity
config.algorithm.genetic_algorithm.population_size = 30
config.algorithm.genetic_algorithm.generations = 50

# Enable memory optimization
config.performance.enable_memory_optimization = True
config.performance.max_memory_usage_mb = 128
```

### Algorithm-Specific Issues

**Greedy Algorithm Problems**
```python
# Greedy may get stuck in local optima
if result.optimization_score < 0.7:
    print("Consider using genetic algorithm for better results")
    request.algorithm = OptimizationAlgorithm.GENETIC_ALGORITHM
```

**Genetic Algorithm Convergence**
```python
# Monitor convergence
config.algorithm.genetic_algorithm.generations = 150
config.algorithm.genetic_algorithm.population_size = 75

# Adjust mutation rate
config.algorithm.genetic_algorithm.mutation_rate = 0.2
```

### Debugging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
agent.logger.setLevel(logging.DEBUG)
config.performance.enable_memory_optimization = False  # For debugging

# Monitor algorithm performance
request.detailed_analysis = True
result = await agent.optimize_shopping(request)

print(f"Algorithm: {result.algorithm_used}")
print(f"Processing time: {result.processing_time:.3f}s")
print(f"Iterations: {result.metadata.get('iterations', 'N/A')}")

# Check intermediate results
if hasattr(result, 'intermediate_results'):
    for i, intermediate in enumerate(result.intermediate_results):
        print(f"Iteration {i}: score={intermediate.score:.3f}")
```

### Testing

```bash
# Run unit tests
python -m pytest agents/multi-store-optimization-agent/test_multi_store_optimization.py -v

# Run performance tests
python -m pytest agents/multi-store-optimization-agent/test_multi_store_optimization.py::TestPerformance -v

# Run integration tests
python -m pytest agents/multi-store-optimization-agent/test_multi_store_optimization.py::TestEndToEnd -v
```

## 📈 Metrics and Monitoring

### Performance Metrics

The agent automatically tracks:

- **Optimization Success Rate**: Percentage of successful optimizations
- **Algorithm Performance**: Execution time by algorithm type
- **Constraint Satisfaction**: Success rate for different constraint types
- **Solution Quality**: Distribution of optimization scores
- **Memory Usage**: Peak memory usage during optimization
- **Cache Effectiveness**: Hit rate and cache utilization

### CloudWatch Integration

```python
# Metrics are sent to CloudWatch automatically
aws cloudwatch get-metric-statistics \
  --namespace "GroceryOptima/MultiStoreOptimization" \
  --metric-name "OptimizationSuccessRate" \
  --start-time "2024-01-01T00:00:00Z" \
  --end-time "2024-01-02T00:00:00Z" \
  --period 3600 \
  --statistics Average
```

### Custom Dashboards

```python
# Create performance dashboard
dashboard = {
    "widgets": [
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/MultiStoreOptimization", "OptimizationTime"]],
                "view": "timeSeries",
                "title": "Optimization Performance"
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/MultiStoreOptimization", "SolutionQuality"]],
                "view": "singleValue",
                "title": "Average Solution Quality"
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/MultiStoreOptimization", "CacheHitRate"]],
                "view": "singleValue",
                "title": "Cache Effectiveness"
            }
        }
    ]
}
```

## 🔄 Integration Patterns

### With Other Agents

```python
# Coordinate with multiple agents for comprehensive optimization
async def comprehensive_optimization(user_request):
    # 1. Parse items with Item Parser Agent
    parsed_items = await item_parser_agent.parse_items(user_request["shopping_list"])

    # 2. Find products with Catalog Matching Agent
    matched_products = await catalog_matching_agent.match_products(parsed_items)

    # 3. Get pricing with Price & Availability Agent
    pricing_data = await price_availability_agent.get_prices(matched_products)

    # 4. Calculate routes with Routing & Cost Agent
    route_options = await routing_cost_agent.calculate_routes(pricing_data["stores"])

    # 5. Optimize with Multi-Store Optimization Agent
    optimization_request = create_optimization_request(
        products=matched_products,
        stores=pricing_data["stores"],
        routes=route_options,
        constraints=user_request["constraints"]
    )

    final_result = await multi_store_agent.optimize_shopping(optimization_request)

    return final_result
```

### Real-Time Optimization

```python
# Subscribe to real-time updates
subscription = await agent.send_request(
    target_agent="multi-store-optimization-agent",
    method="subscribe_optimization_updates",
    params={
        "user_id": user_id,
        "optimization_criteria": criteria,
        "update_frequency": 300,  # 5 minutes
        "callback_url": "https://your-app.com/optimization-update"
    }
)

# Receive optimization updates when conditions change
# Agent will continuously monitor and re-optimize as needed
```

### Batch Optimization for Multiple Users

```python
# Optimize shopping for multiple users simultaneously
user_requests = [
    create_optimization_request(user1_data),
    create_optimization_request(user2_data),
    create_optimization_request(user3_data)
]

batch_result = await agent.batch_optimize_handler({
    "method": "batch_optimize",
    "params": {
        "optimization_requests": user_requests,
        "parallel_processing": True
    }
})

# Process results for each user
for user_result in batch_result["batch_results"]:
    send_notification(user_result["user_id"], user_result)
```

## 🤝 Contributing

1. Follow the existing code style and patterns
2. Add comprehensive tests for new algorithms and features
3. Update documentation for API changes and new algorithms
4. Ensure backward compatibility with existing optimization requests
5. Test performance impact of algorithm changes

## 📄 License

This component is part of the GroceryOptima system and follows the same license terms.

## 📞 Support

For support and questions:
- Check the troubleshooting guide
- Review the test examples
- Create an issue with detailed reproduction steps
- Contact the GroceryOptima development team

---

*Multi-Store Optimization Agent v1.0.0 - Advanced combinatorial optimization for intelligent grocery shopping.*
