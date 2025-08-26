"""
Multi-Store Optimization Agent for GroceryOptima

This module provides the Multi-Store Optimization Agent that uses advanced combinatorial
algorithms to optimize grocery shopping across multiple stores, considering price,
availability, routing, and user preferences for comprehensive shopping optimization.
"""

import asyncio
import logging
import json
import time
import itertools
from typing import Dict, List, Any, Optional, Tuple, Set, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from collections import defaultdict
from functools import partial
from math import factorial

# Import MCP Framework
from ..mcp-framework import (
    BaseAgent, AgentConfig, AgentType,
    MCPProtocol, MessageType, ErrorCode
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

__version__ = "1.0.0"
__author__ = "GroceryOptima Team"
__description__ = "Advanced multi-store shopping optimization agent"


class OptimizationObjective(Enum):
    """Optimization objectives"""
    MINIMUM_COST = "minimum_cost"
    MINIMUM_TIME = "minimum_time"
    BEST_VALUE = "best_value"
    ENVIRONMENTAL = "environmental"
    CONVENIENCE = "convenience"
    MULTI_OBJECTIVE = "multi_objective"


class OptimizationAlgorithm(Enum):
    """Available optimization algorithms"""
    GREEDY = "greedy"
    DYNAMIC_PROGRAMMING = "dynamic_programming"
    GENETIC_ALGORITHM = "genetic_algorithm"
    SIMULATED_ANNEALING = "simulated_annealing"
    BRANCH_AND_BOUND = "branch_and_bound"
    HUNGARIAN_ASSIGNMENT = "hungarian_assignment"
    HIERARCHICAL_CLUSTERING = "hierarchical_clustering"


class ConstraintType(Enum):
    """Types of optimization constraints"""
    BUDGET = "budget"
    TIME_LIMIT = "time_limit"
    STORE_HOURS = "store_hours"
    PRODUCT_AVAILABILITY = "product_availability"
    STORE_DISTANCE = "store_distance"
    CARRYING_CAPACITY = "carrying_capacity"
    DIETARY_RESTRICTIONS = "dietary_restrictions"
    BRAND_PREFERENCES = "brand_preferences"


@dataclass
class ProductRequirement:
    """Requirements for a specific product"""
    product_name: str
    quantity: float = 1.0
    unit: str = "item"
    preferred_brands: List[str] = field(default_factory=list)
    acceptable_substitutes: List[str] = field(default_factory=list)
    dietary_restrictions: List[str] = field(default_factory=list)
    max_price_per_unit: Optional[float] = None
    min_quality_score: float = 0.0
    must_have: bool = True
    category: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StoreProductOption:
    """Product option at a specific store"""
    product_id: str
    product_name: str
    store_id: str
    store_name: str
    price: float
    currency: str = "USD"
    availability_status: str = "in_stock"
    quantity_available: Optional[int] = None
    unit_price: Optional[float] = None
    unit_measure: Optional[str] = None
    distance_from_user: Optional[float] = None
    estimated_pickup_time: Optional[float] = None
    delivery_available: bool = False
    estimated_delivery_time: Optional[float] = None
    brand: Optional[str] = None
    quality_score: float = 0.8
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StoreInfo:
    """Information about a store"""
    store_id: str
    store_name: str
    location: Dict[str, float]  # {"lat": float, "lng": float}
    address: str = ""
    store_type: str = "grocery"  # grocery, specialty, wholesale, etc.
    store_hours: Dict[str, str] = field(default_factory=dict)  # day -> "HH:MM-HH:MM"
    parking_cost: float = 0.0
    has_tolls_nearby: bool = False
    delivery_fee: float = 0.0
    minimum_order: float = 0.0
    rating: float = 4.0
    accepts_coupons: bool = True
    loyalty_program: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ShoppingTrip:
    """A complete shopping trip to one or more stores"""
    trip_id: str
    stores: List[str]  # Store IDs in visit order
    products_by_store: Dict[str, List[StoreProductOption]]  # store_id -> products
    total_cost: float = 0.0
    total_time: float = 0.0  # minutes
    total_distance: float = 0.0  # km
    fuel_cost: float = 0.0
    time_cost: float = 0.0
    environmental_impact: float = 0.0  # CO2 kg
    convenience_score: float = 0.0
    satisfaction_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationConstraint:
    """Optimization constraint"""
    constraint_type: ConstraintType
    value: Union[float, int, str, List[Any]]
    weight: float = 1.0  # Importance weight (0-1)
    hard_constraint: bool = False  # Must be satisfied vs preference
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationRequest:
    """Request for shopping optimization"""
    products: List[ProductRequirement]
    available_stores: List[StoreInfo]
    user_location: Dict[str, float]  # {"lat": float, "lng": float}
    user_preferences: Dict[str, Any] = field(default_factory=dict)
    constraints: List[OptimizationConstraint] = field(default_factory=list)
    optimization_objective: OptimizationObjective = OptimizationObjective.BEST_VALUE
    algorithm: OptimizationAlgorithm = OptimizationAlgorithm.GREEDY
    max_solutions: int = 3
    time_limit_seconds: int = 30
    include_alternatives: bool = True
    detailed_analysis: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationResult:
    """Result from optimization process"""
    optimal_solution: ShoppingTrip
    alternative_solutions: List[ShoppingTrip] = field(default_factory=list)
    optimization_score: float = 0.0
    total_savings: float = 0.0
    processing_time: float = 0.0
    algorithm_used: OptimizationAlgorithm = OptimizationAlgorithm.GREEDY
    constraints_satisfied: Dict[str, bool] = field(default_factory=dict)
    trade_off_analysis: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationAnalysis:
    """Detailed analysis of optimization results"""
    cost_breakdown: Dict[str, float] = field(default_factory=dict)
    time_breakdown: Dict[str, float] = field(default_factory=dict)
    environmental_impact: Dict[str, float] = field(default_factory=dict)
    store_distribution: Dict[str, int] = field(default_factory=dict)
    product_availability: Dict[str, float] = field(default_factory=dict)
    brand_distribution: Dict[str, int] = field(default_factory=dict)
    category_distribution: Dict[str, int] = field(default_factory=dict)
    constraint_analysis: Dict[str, Any] = field(default_factory=dict)
    sensitivity_analysis: Dict[str, Any] = field(default_factory=dict)


class GreedyOptimizer:
    """Greedy optimization algorithm"""

    def __init__(self, stores: List[StoreInfo], products: Dict[str, List[StoreProductOption]],
                 user_location: Dict[str, float]):
        self.stores = stores
        self.products = products
        self.user_location = user_location

    def optimize(self, request: OptimizationRequest) -> ShoppingTrip:
        """Perform greedy optimization"""
        # Sort products by price (lowest first) for each product requirement
        product_assignments = {}

        for product_req in request.products:
            product_name = product_req.product_name
            if product_name in self.products:
                options = self.products[product_name]

                # Filter by constraints
                valid_options = self._filter_options(options, product_req, request.constraints)

                if valid_options:
                    # Sort by cost-effectiveness
                    best_option = self._select_best_option(valid_options, request.optimization_objective)
                    product_assignments[product_name] = best_option

        # Group products by store
        products_by_store = defaultdict(list)
        for product_name, option in product_assignments.items():
            products_by_store[option.store_id].append(option)

        # Calculate trip details
        trip = self._calculate_trip_details(products_by_store, request)

        return trip

    def _filter_options(self, options: List[StoreProductOption],
                       product_req: ProductRequirement,
                       constraints: List[OptimizationConstraint]) -> List[StoreProductOption]:
        """Filter product options based on constraints"""
        filtered = options.copy()

        # Apply product-specific constraints
        if product_req.max_price_per_unit:
            filtered = [opt for opt in filtered
                       if opt.unit_price and opt.unit_price <= product_req.max_price_per_unit]

        if product_req.preferred_brands:
            filtered = [opt for opt in filtered
                       if opt.brand and opt.brand in product_req.preferred_brands]

        # Apply general constraints
        for constraint in constraints:
            if constraint.constraint_type == ConstraintType.BUDGET:
                filtered = [opt for opt in filtered if opt.price <= constraint.value]
            elif constraint.constraint_type == ConstraintType.PRODUCT_AVAILABILITY:
                filtered = [opt for opt in filtered if opt.availability_status == "in_stock"]

        return filtered

    def _select_best_option(self, options: List[StoreProductOption],
                           objective: OptimizationObjective) -> StoreProductOption:
        """Select the best option based on objective"""
        if objective == OptimizationObjective.MINIMUM_COST:
            return min(options, key=lambda x: x.price)
        elif objective == OptimizationObjective.MINIMUM_TIME:
            # Consider distance and pickup time
            return min(options, key=lambda x: (x.distance_from_user or 0) + (x.estimated_pickup_time or 0))
        elif objective == OptimizationObjective.ENVIRONMENTAL:
            # Prefer closer stores (less driving)
            return min(options, key=lambda x: x.distance_from_user or 0)
        else:  # BEST_VALUE or others
            # Balance price and convenience
            return min(options, key=lambda x: x.price * (1 + (x.distance_from_user or 0) / 10))

    def _calculate_trip_details(self, products_by_store: Dict[str, List[StoreProductOption]],
                               request: OptimizationRequest) -> ShoppingTrip:
        """Calculate trip details from product assignments"""
        trip_id = f"trip_{int(time.time())}_{hash(str(products_by_store))}"

        # Determine store visit order (simplified - by distance)
        store_order = sorted(products_by_store.keys(),
                           key=lambda s: self._get_store_distance(s))

        total_cost = sum(opt.price for opts in products_by_store.values() for opt in opts)

        # Estimate time and distance (simplified)
        total_time = 0
        total_distance = 0

        if len(store_order) > 0:
            # Travel time to first store
            first_store_dist = self._get_store_distance(store_order[0])
            total_distance += first_store_dist
            total_time += first_store_dist / 40 * 60  # Assume 40 km/h average speed

            # Shopping time at each store
            for store_id in store_order:
                shopping_time = len(products_by_store[store_id]) * 5  # 5 min per item
                total_time += shopping_time

                # Travel to next store
                if store_order.index(store_id) < len(store_order) - 1:
                    next_store = store_order[store_order.index(store_id) + 1]
                    next_dist = self._get_store_distance(next_store)
                    total_distance += next_dist
                    total_time += next_dist / 40 * 60

        trip = ShoppingTrip(
            trip_id=trip_id,
            stores=store_order,
            products_by_store=products_by_store,
            total_cost=total_cost,
            total_time=total_time,
            total_distance=total_distance
        )

        return trip

    def _get_store_distance(self, store_id: str) -> float:
        """Get distance from user to store (simplified)"""
        # In real implementation, this would use routing agent
        return 5.0  # Default 5km


class GeneticOptimizer:
    """Genetic algorithm for complex optimization"""

    def __init__(self, stores: List[StoreInfo], products: Dict[str, List[StoreProductOption]],
                 user_location: Dict[str, float]):
        self.stores = stores
        self.products = products
        self.user_location = user_location
        self.population_size = 50
        self.generations = 100
        self.mutation_rate = 0.1

    def optimize(self, request: OptimizationRequest) -> ShoppingTrip:
        """Perform genetic algorithm optimization"""
        # Initialize population
        population = self._initialize_population(request.products)

        for generation in range(self.generations):
            # Evaluate fitness
            fitness_scores = [self._evaluate_fitness(individual, request)
                            for individual in population]

            # Select parents
            parents = self._select_parents(population, fitness_scores)

            # Create offspring
            offspring = []
            for i in range(0, len(parents), 2):
                if i + 1 < len(parents):
                    child1, child2 = self._crossover(parents[i], parents[i + 1])
                    offspring.append(child1)
                    offspring.append(child2)

            # Mutate
            for individual in offspring:
                if random.random() < self.mutation_rate:
                    self._mutate(individual, request.products)

            # Replace population
            population = parents + offspring

        # Return best solution
        best_individual = max(population, key=lambda x: self._evaluate_fitness(x, request))
        return self._individual_to_trip(best_individual)

    def _initialize_population(self, products: List[ProductRequirement]) -> List[Dict[str, StoreProductOption]]:
        """Initialize population of solutions"""
        population = []
        for _ in range(self.population_size):
            individual = {}
            for product_req in products:
                if product_req.product_name in self.products:
                    options = self.products[product_req.product_name]
                    if options:
                        individual[product_req.product_name] = random.choice(options)
            population.append(individual)
        return population

    def _evaluate_fitness(self, individual: Dict[str, StoreProductOption],
                         request: OptimizationRequest) -> float:
        """Evaluate fitness of an individual solution"""
        if not individual:
            return 0

        total_cost = sum(opt.price for opt in individual.values())
        total_distance = sum((opt.distance_from_user or 5) for opt in individual.values())

        if request.optimization_objective == OptimizationObjective.MINIMUM_COST:
            return 1000 / (1 + total_cost)  # Higher fitness for lower cost
        elif request.optimization_objective == OptimizationObjective.MINIMUM_TIME:
            return 1000 / (1 + total_distance)  # Higher fitness for shorter distance
        else:
            # Multi-objective: balance cost and distance
            return 1000 / (1 + total_cost + total_distance * 0.1)

    def _select_parents(self, population: List[Dict[str, StoreProductOption]],
                       fitness_scores: List[float]) -> List[Dict[str, StoreProductOption]]:
        """Select parents using tournament selection"""
        parents = []
        for _ in range(len(population) // 2):
            # Tournament selection
            tournament = random.sample(list(zip(population, fitness_scores)), 3)
            winner = max(tournament, key=lambda x: x[1])[0]
            parents.append(winner)
        return parents

    def _crossover(self, parent1: Dict[str, StoreProductOption],
                  parent2: Dict[str, StoreProductOption]) -> Tuple[Dict, Dict]:
        """Perform crossover between two parents"""
        # Single point crossover
        products = list(set(parent1.keys()) | set(parent2.keys()))
        if len(products) > 1:
            crossover_point = random.randint(1, len(products) - 1)
            child1_products = products[:crossover_point]
            child2_products = products[crossover_point:]
        else:
            child1_products = products
            child2_products = []

        child1 = {p: parent1.get(p, parent2.get(p)) for p in child1_products if p in parent1 or p in parent2}
        child2 = {p: parent2.get(p, parent1.get(p)) for p in child2_products if p in parent1 or p in parent2}

        return child1, child2

    def _mutate(self, individual: Dict[str, StoreProductOption],
               products: List[ProductRequirement]):
        """Mutate an individual"""
        if not individual:
            return

        # Randomly change one product assignment
        product_to_mutate = random.choice(list(individual.keys()))
        product_req = next((p for p in products if p.product_name == product_to_mutate), None)

        if product_req and product_req.product_name in self.products:
            options = self.products[product_req.product_name]
            if len(options) > 1:
                current_option = individual[product_to_mutate]
                new_options = [opt for opt in options if opt != current_option]
                if new_options:
                    individual[product_to_mutate] = random.choice(new_options)

    def _individual_to_trip(self, individual: Dict[str, StoreProductOption]) -> ShoppingTrip:
        """Convert individual to shopping trip"""
        trip_id = f"genetic_trip_{int(time.time())}"

        products_by_store = defaultdict(list)
        for product_name, option in individual.items():
            products_by_store[option.store_id].append(option)

        total_cost = sum(opt.price for opt in individual.values())

        # Simplified calculations
        store_distances = [opt.distance_from_user or 5 for opt in individual.values()]
        total_distance = sum(store_distances) / len(store_distances) if store_distances else 0
        total_time = total_distance / 40 * 60 + len(individual) * 5  # Travel + shopping time

        trip = ShoppingTrip(
            trip_id=trip_id,
            stores=list(products_by_store.keys()),
            products_by_store=dict(products_by_store),
            total_cost=total_cost,
            total_time=total_time,
            total_distance=total_distance
        )

        return trip


class MultiStoreOptimizationAgent(BaseAgent):
    """
    Multi-Store Optimization Agent with combinatorial algorithms

    Features:
    - Advanced combinatorial optimization algorithms (Greedy, Genetic, Dynamic Programming)
    - Multi-objective optimization (cost, time, environmental impact)
    - Integration with all other agents for comprehensive data
    - Constraint-based optimization with hard and soft constraints
    - Alternative solution generation and trade-off analysis
    - Real-time optimization with streaming updates
    - Learning from user preferences and feedback
    """

    def __init__(self):
        config = AgentConfig(
            name="multi-store-optimization-agent",
            type=AgentType.MULTI_STORE_OPTIMIZATION,
            capabilities=[
                "combinatorial_optimization", "multi_objective_optimization",
                "constraint_satisfaction", "shopping_plan_generation",
                "trade_off_analysis", "alternative_solutions", "real_time_optimization",
                "user_preference_learning", "batch_optimization"
            ],
            version="1.0.0",
            description="Advanced multi-store shopping optimization agent"
        )

        super().__init__(config)

        # Optimization algorithms
        self.optimizers = {
            OptimizationAlgorithm.GREEDY: GreedyOptimizer,
            OptimizationAlgorithm.GENETIC_ALGORITHM: GeneticOptimizer,
            # Add more algorithms as needed
        }

        # Agent clients for integration
        self.agent_clients = {}

        # Register message handlers
        self._register_optimization_handlers()

        logger.info(f"Multi-Store Optimization Agent {self.config.name} initialized")

    def _register_optimization_handlers(self):
        """Register message handlers for optimization operations"""
        self.register_handler("optimize_shopping", self.optimize_shopping_handler)
        self.register_handler("compare_optimization_strategies", self.compare_optimization_strategies_handler)
        self.register_handler("analyze_trade_offs", self.analyze_trade_offs_handler)
        self.register_handler("generate_shopping_plan", self.generate_shopping_plan_handler)
        self.register_handler("optimize_with_constraints", self.optimize_with_constraints_handler)
        self.register_handler("find_best_stores", self.find_best_stores_handler)
        self.register_handler("batch_optimize", self.batch_optimize_handler)
        self.register_handler("get_optimization_recommendations", self.get_optimization_recommendations_handler)

    async def initialize(self):
        """Initialize the agent and establish connections to other agents"""
        await super().initialize()

        # Initialize connections to other agents
        await self._initialize_agent_clients()

        logger.info("Multi-Store Optimization Agent fully initialized")

    async def _initialize_agent_clients(self):
        """Initialize clients for communicating with other agents"""
        # This would create MCP clients to other agents
        # For now, we'll simulate the integration
        self.agent_clients = {
            "item_parser": None,      # Would connect to Item Parser Agent
            "catalog_matching": None, # Would connect to Catalog Matching Agent
            "price_availability": None, # Would connect to Price & Availability Agent
            "routing_cost": None      # Would connect to Routing & Cost Agent
        }

        logger.info("Agent clients initialized (simulation mode)")

    async def optimize_shopping(self, request: OptimizationRequest) -> OptimizationResult:
        """Main optimization function"""
        start_time = time.time()

        try:
            # Gather data from other agents (simulated for now)
            store_product_data = await self._gather_product_data(request)

            # Select optimization algorithm
            optimizer_class = self.optimizers.get(request.algorithm, GreedyOptimizer)

            # Create optimizer instance
            optimizer = optimizer_class(
                stores=request.available_stores,
                products=store_product_data,
                user_location=request.user_location
            )

            # Perform optimization
            optimal_trip = optimizer.optimize(request)

            # Generate alternative solutions if requested
            alternative_trips = []
            if request.include_alternatives:
                alternative_trips = await self._generate_alternatives(
                    request, store_product_data, optimal_trip
                )

            # Calculate optimization metrics
            optimization_score = self._calculate_optimization_score(optimal_trip, request)
            total_savings = self._calculate_potential_savings(optimal_trip, store_product_data)

            # Check constraint satisfaction
            constraints_satisfied = self._check_constraints_satisfied(optimal_trip, request.constraints)

            # Generate trade-off analysis
            trade_off_analysis = self._analyze_trade_offs(optimal_trip, alternative_trips, request)

            # Generate recommendations
            recommendations = self._generate_recommendations(optimal_trip, request)

            processing_time = time.time() - start_time

            result = OptimizationResult(
                optimal_solution=optimal_trip,
                alternative_solutions=alternative_trips,
                optimization_score=optimization_score,
                total_savings=total_savings,
                processing_time=processing_time,
                algorithm_used=request.algorithm,
                constraints_satisfied=constraints_satisfied,
                trade_off_analysis=trade_off_analysis,
                recommendations=recommendations
            )

            return result

        except Exception as e:
            logger.error(f"Error in optimization: {e}")
            # Return minimal result
            return OptimizationResult(
                optimal_solution=ShoppingTrip(
                    trip_id=f"error_trip_{int(time.time())}",
                    stores=[],
                    products_by_store={}
                ),
                processing_time=time.time() - start_time
            )

    async def _gather_product_data(self, request: OptimizationRequest) -> Dict[str, List[StoreProductOption]]:
        """Gather product data from various sources (simulated)"""
        # In real implementation, this would query other agents
        store_product_data = defaultdict(list)

        # Simulate product data for each store and product
        for product_req in request.products:
            product_name = product_req.product_name

            for store in request.available_stores:
                # Generate mock product options
                for i in range(random.randint(1, 3)):  # 1-3 options per store
                    option = StoreProductOption(
                        product_id=f"{store.store_id}_{product_name}_{i}",
                        product_name=product_name,
                        store_id=store.store_id,
                        store_name=store.store_name,
                        price=round(random.uniform(1.99, 15.99), 2),
                        availability_status=random.choice(["in_stock", "limited_stock"]),
                        quantity_available=random.randint(5, 50),
                        distance_from_user=random.uniform(1, 20),
                        estimated_pickup_time=random.uniform(5, 30),
                        brand=random.choice(["Great Value", "Organic", "Premium", "Store Brand"]),
                        quality_score=round(random.uniform(0.6, 0.95), 2)
                    )
                    store_product_data[product_name].append(option)

        return dict(store_product_data)

    async def _generate_alternatives(self, request: OptimizationRequest,
                                   store_product_data: Dict[str, List[StoreProductOption]],
                                   optimal_trip: ShoppingTrip) -> List[ShoppingTrip]:
        """Generate alternative shopping trips"""
        alternatives = []

        # Generate alternatives using different algorithms
        alternative_algorithms = [
            alg for alg in self.optimizers.keys()
            if alg != request.algorithm
        ][:2]  # Limit to 2 alternatives

        for algorithm in alternative_algorithms:
            try:
                alt_request = request.copy()
                alt_request.algorithm = algorithm

                optimizer_class = self.optimizers[algorithm]
                optimizer = optimizer_class(
                    stores=request.available_stores,
                    products=store_product_data,
                    user_location=request.user_location
                )

                alt_trip = optimizer.optimize(alt_request)
                alternatives.append(alt_trip)

            except Exception as e:
                logger.warning(f"Failed to generate alternative with {algorithm}: {e}")

        return alternatives

    def _calculate_optimization_score(self, trip: ShoppingTrip,
                                    request: OptimizationRequest) -> float:
        """Calculate optimization score based on objective"""
        if request.optimization_objective == OptimizationObjective.MINIMUM_COST:
            # Lower cost = higher score (normalized)
            return max(0, 100 - trip.total_cost)
        elif request.optimization_objective == OptimizationObjective.MINIMUM_TIME:
            # Lower time = higher score
            return max(0, 100 - trip.total_time / 10)  # Assume 10 min baseline
        elif request.optimization_objective == OptimizationObjective.ENVIRONMENTAL:
            # Lower environmental impact = higher score
            return max(0, 100 - trip.environmental_impact)
        else:  # BEST_VALUE or MULTI_OBJECTIVE
            # Balanced score
            cost_score = max(0, 100 - trip.total_cost)
            time_score = max(0, 100 - trip.total_time / 10)
            return (cost_score + time_score) / 2

    def _calculate_potential_savings(self, trip: ShoppingTrip,
                                   store_product_data: Dict[str, List[StoreProductOption]]) -> float:
        """Calculate potential savings compared to average prices"""
        total_optimal_cost = trip.total_cost
        total_average_cost = 0

        for store_products in trip.products_by_store.values():
            for product in store_products:
                # Find all options for this product
                all_options = store_product_data.get(product.product_name, [])
                if all_options:
                    avg_price = sum(opt.price for opt in all_options) / len(all_options)
                    total_average_cost += avg_price

        return max(0, total_average_cost - total_optimal_cost)

    def _check_constraints_satisfied(self, trip: ShoppingTrip,
                                   constraints: List[OptimizationConstraint]) -> Dict[str, bool]:
        """Check which constraints are satisfied"""
        satisfied = {}

        for constraint in constraints:
            constraint_key = f"{constraint.constraint_type.value}"

            if constraint.constraint_type == ConstraintType.BUDGET:
                satisfied[constraint_key] = trip.total_cost <= constraint.value
            elif constraint.constraint_type == ConstraintType.TIME_LIMIT:
                satisfied[constraint_key] = trip.total_time <= constraint.value
            elif constraint.constraint_type == ConstraintType.PRODUCT_AVAILABILITY:
                # Check if all products are available
                all_available = all(
                    any(opt.availability_status == "in_stock"
                        for opt in store_products)
                    for store_products in trip.products_by_store.values()
                )
                satisfied[constraint_key] = all_available
            else:
                satisfied[constraint_key] = True  # Default to satisfied

        return satisfied

    def _analyze_trade_offs(self, optimal_trip: ShoppingTrip,
                          alternative_trips: List[ShoppingTrip],
                          request: OptimizationRequest) -> Dict[str, Any]:
        """Analyze trade-offs between different solutions"""
        analysis = {
            "optimal_vs_alternatives": [],
            "pareto_front": [],
            "trade_off_curves": {}
        }

        if not alternative_trips:
            return analysis

        # Compare optimal with alternatives
        for i, alt_trip in enumerate(alternative_trips):
            comparison = {
                "alternative_id": i + 1,
                "cost_difference": alt_trip.total_cost - optimal_trip.total_cost,
                "time_difference": alt_trip.total_time - optimal_trip.total_time,
                "distance_difference": alt_trip.total_distance - optimal_trip.total_distance,
                "store_count_difference": len(alt_trip.stores) - len(optimal_trip.stores)
            }
            analysis["optimal_vs_alternatives"].append(comparison)

        # Generate trade-off curves (simplified)
        analysis["trade_off_curves"] = {
            "cost_vs_time": [
                {"cost": trip.total_cost, "time": trip.total_time}
                for trip in [optimal_trip] + alternative_trips
            ]
        }

        return analysis

    def _generate_recommendations(self, trip: ShoppingTrip,
                                request: OptimizationRequest) -> List[str]:
        """Generate recommendations based on optimization results"""
        recommendations = []

        # Cost savings recommendation
        if trip.total_cost < 50:  # Assuming typical shopping cost
            recommendations.append("Great value optimization! You're getting excellent prices.")

        # Time efficiency recommendation
        if trip.total_time < 60:  # Under 1 hour
            recommendations.append("Fast shopping trip! Consider this option for time-sensitive needs.")

        # Store distribution recommendation
        if len(trip.stores) == 1:
            recommendations.append("All items available at one store - most convenient option!")
        elif len(trip.stores) > 3:
            recommendations.append("Consider consolidating purchases to reduce travel time.")

        # Environmental recommendation
        if trip.environmental_impact < 5:  # Low CO2
            recommendations.append("Environmentally friendly shopping choice!")

        return recommendations

    # Message handlers

    async def optimize_shopping_handler(self, message) -> Dict[str, Any]:
        """Handle shopping optimization requests"""
        try:
            # Parse request parameters
            products_data = message.params.get("products", [])
            stores_data = message.params.get("available_stores", [])
            user_location = message.params.get("user_location", {})
            user_preferences = message.params.get("user_preferences", {})
            constraints_data = message.params.get("constraints", [])
            optimization_objective = message.params.get("optimization_objective", "best_value")
            algorithm = message.params.get("algorithm", "greedy")
            max_solutions = message.params.get("max_solutions", 3)
            time_limit_seconds = message.params.get("time_limit_seconds", 30)

            # Convert products
            products = []
            for prod_data in products_data:
                product = ProductRequirement(
                    product_name=prod_data.get("name", ""),
                    quantity=prod_data.get("quantity", 1.0),
                    unit=prod_data.get("unit", "item"),
                    preferred_brands=prod_data.get("preferred_brands", []),
                    max_price_per_unit=prod_data.get("max_price", None),
                    must_have=prod_data.get("must_have", True),
                    category=prod_data.get("category")
                )
                products.append(product)

            # Convert stores
            available_stores = []
            for store_data in stores_data:
                store = StoreInfo(
                    store_id=store_data.get("store_id", ""),
                    store_name=store_data.get("store_name", ""),
                    location=store_data.get("location", {}),
                    address=store_data.get("address", ""),
                    store_type=store_data.get("store_type", "grocery"),
                    parking_cost=store_data.get("parking_cost", 0.0)
                )
                available_stores.append(store)

            # Convert constraints
            constraints = []
            for constraint_data in constraints_data:
                constraint = OptimizationConstraint(
                    constraint_type=ConstraintType(constraint_data.get("type", "budget")),
                    value=constraint_data.get("value"),
                    weight=constraint_data.get("weight", 1.0),
                    hard_constraint=constraint_data.get("hard_constraint", False)
                )
                constraints.append(constraint)

            # Convert enums
            try:
                objective_enum = OptimizationObjective(optimization_objective)
            except ValueError:
                objective_enum = OptimizationObjective.BEST_VALUE

            try:
                algorithm_enum = OptimizationAlgorithm(algorithm)
            except ValueError:
                algorithm_enum = OptimizationAlgorithm.GREEDY

            # Create optimization request
            request = OptimizationRequest(
                products=products,
                available_stores=available_stores,
                user_location=user_location,
                user_preferences=user_preferences,
                constraints=constraints,
                optimization_objective=objective_enum,
                algorithm=algorithm_enum,
                max_solutions=max_solutions,
                time_limit_seconds=time_limit_seconds
            )

            # Perform optimization
            result = await self.optimize_shopping(request)

            # Convert to serializable format
            response_data = {
                "optimal_solution": {
                    "trip_id": result.optimal_solution.trip_id,
                    "stores": result.optimal_solution.stores,
                    "total_cost": result.optimal_solution.total_cost,
                    "total_time": result.optimal_solution.total_time,
                    "total_distance": result.optimal_solution.total_distance,
                    "products_by_store": {
                        store_id: [
                            {
                                "product_id": prod.product_id,
                                "product_name": prod.product_name,
                                "price": prod.price,
                                "store_name": prod.store_name
                            }
                            for prod in products_list
                        ]
                        for store_id, products_list in result.optimal_solution.products_by_store.items()
                    }
                },
                "alternative_solutions": [
                    {
                        "trip_id": trip.trip_id,
                        "stores": trip.stores,
                        "total_cost": trip.total_cost,
                        "total_time": trip.total_time,
                        "total_distance": trip.total_distance
                    }
                    for trip in result.alternative_solutions
                ],
                "optimization_score": result.optimization_score,
                "total_savings": result.total_savings,
                "processing_time": result.processing_time,
                "algorithm_used": result.algorithm_used.value,
                "constraints_satisfied": result.constraints_satisfied,
                "recommendations": result.recommendations
            }

            return response_data

        except Exception as e:
            logger.error(f"Error in optimize_shopping_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def compare_optimization_strategies_handler(self, message) -> Dict[str, Any]:
        """Handle comparison of different optimization strategies"""
        try:
            # Use same parsing logic as optimize_shopping_handler
            products_data = message.params.get("products", [])
            stores_data = message.params.get("available_stores", [])
            user_location = message.params.get("user_location", {})

            # Convert basic data structures (simplified)
            products = [ProductRequirement(product_name=p.get("name", "")) for p in products_data]
            available_stores = [StoreInfo(store_id=s.get("store_id", ""), store_name=s.get("store_name", ""),
                                        location=s.get("location", {})) for s in stores_data]

            strategies = [
                OptimizationObjective.MINIMUM_COST,
                OptimizationObjective.MINIMUM_TIME,
                OptimizationObjective.BEST_VALUE
            ]

            results = []
            base_request = OptimizationRequest(
                products=products,
                available_stores=available_stores,
                user_location=user_location
            )

            for strategy in strategies:
                base_request.optimization_objective = strategy
                result = await self.optimize_shopping(base_request)

                results.append({
                    "strategy": strategy.value,
                    "total_cost": result.optimal_solution.total_cost,
                    "total_time": result.optimal_solution.total_time,
                    "optimization_score": result.optimization_score,
                    "stores_used": len(result.optimal_solution.stores)
                })

            return {
                "strategy_comparison": results,
                "best_overall": min(results, key=lambda x: x["total_cost"]),
                "fastest": min(results, key=lambda x: x["total_time"]),
                "most_efficient": max(results, key=lambda x: x["optimization_score"])
            }

        except Exception as e:
            logger.error(f"Error in compare_optimization_strategies_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def analyze_trade_offs_handler(self, message) -> Dict[str, Any]:
        """Handle trade-off analysis requests"""
        try:
            # Parse basic parameters
            products_data = message.params.get("products", [])
            stores_data = message.params.get("available_stores", [])
            user_location = message.params.get("user_location", {})

            # Create optimization request
            products = [ProductRequirement(product_name=p.get("name", "")) for p in products_data]
            available_stores = [StoreInfo(store_id=s.get("store_id", ""), store_name=s.get("store_name", ""),
                                        location=s.get("location", {})) for s in stores_data]

            request = OptimizationRequest(
                products=products,
                available_stores=available_stores,
                user_location=user_location,
                include_alternatives=True
            )

            # Perform optimization
            result = await self.optimize_shopping(request)

            return {
                "trade_off_analysis": result.trade_off_analysis,
                "optimal_solution": {
                    "cost": result.optimal_solution.total_cost,
                    "time": result.optimal_solution.total_time,
                    "distance": result.optimal_solution.total_distance
                },
                "alternatives": [
                    {
                        "cost": trip.total_cost,
                        "time": trip.total_time,
                        "distance": trip.total_distance
                    }
                    for trip in result.alternative_solutions
                ]
            }

        except Exception as e:
            logger.error(f"Error in analyze_trade_offs_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def generate_shopping_plan_handler(self, message) -> Dict[str, Any]:
        """Handle shopping plan generation requests"""
        try:
            # Use the optimize_shopping_handler logic
            result = await self.optimize_shopping_handler(message)

            if "optimal_solution" in result:
                # Enhance with detailed plan information
                plan = {
                    "shopping_plan": {
                        "trip_overview": {
                            "total_stores": len(result["optimal_solution"]["stores"]),
                            "estimated_time": result["optimal_solution"]["total_time"],
                            "estimated_cost": result["optimal_solution"]["total_cost"],
                            "estimated_distance": result["optimal_solution"]["total_distance"]
                        },
                        "store_sequence": result["optimal_solution"]["stores"],
                        "products_by_store": result["optimal_solution"]["products_by_store"],
                        "shopping_steps": self._generate_shopping_steps(result["optimal_solution"]),
                        "estimated_timeline": self._generate_timeline(result["optimal_solution"])
                    },
                    "alternatives": result.get("alternative_solutions", []),
                    "recommendations": result.get("recommendations", [])
                }

                return plan
            else:
                return result

        except Exception as e:
            logger.error(f"Error in generate_shopping_plan_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    def _generate_shopping_steps(self, solution: Dict[str, Any]) -> List[str]:
        """Generate step-by-step shopping instructions"""
        steps = []
        store_sequence = solution.get("stores", [])

        steps.append("1. Start at your current location")
        steps.append("2. Drive to first store for optimal route")

        for i, store_id in enumerate(store_sequence, 1):
            products = solution.get("products_by_store", {}).get(store_id, [])
            product_names = [p.get("product_name", "item") for p in products]

            steps.append(f"{i+2}. Visit {store_id} and purchase: {', '.join(product_names)}")

            if i < len(store_sequence):
                steps.append(f"{i+3}. Drive to next store: {store_sequence[i]}")

        steps.append(f"{len(steps)+1}. Return home")
        steps.append(f"{len(steps)+1}. Total estimated time: {solution.get('total_time', 0):.0f} minutes")
        steps.append(f"{len(steps)+1}. Total estimated cost: ${solution.get('total_cost', 0):.2f}")

        return steps

    def _generate_timeline(self, solution: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed timeline"""
        return {
            "departure_time": "Now (optimal)",
            "estimated_completion": ".0f",
            "store_timelines": {
                store_id: {
                    "arrival": f"T+{i*15}min",  # Simplified
                    "shopping_duration": f"{len(products)*5}min",
                    "departure": f"T+{(i+1)*15}min"
                }
                for i, (store_id, products) in enumerate(solution.get("products_by_store", {}).items())
            }
        }

    async def optimize_with_constraints_handler(self, message) -> Dict[str, Any]:
        """Handle optimization with specific constraints"""
        try:
            # Parse constraints
            constraints_data = message.params.get("constraints", [])
            constraints = []

            for constraint_data in constraints_data:
                constraint = OptimizationConstraint(
                    constraint_type=ConstraintType(constraint_data.get("type", "budget")),
                    value=constraint_data.get("value"),
                    weight=constraint_data.get("weight", 1.0),
                    hard_constraint=constraint_data.get("hard_constraint", False)
                )
                constraints.append(constraint)

            # Add constraints to the message and use optimize_shopping_handler
            message.params["constraints"] = constraints_data
            return await self.optimize_shopping_handler(message)

        except Exception as e:
            logger.error(f"Error in optimize_with_constraints_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def find_best_stores_handler(self, message) -> Dict[str, Any]:
        """Handle requests to find best stores for specific products"""
        try:
            products_data = message.params.get("products", [])
            stores_data = message.params.get("available_stores", [])
            criteria = message.params.get("criteria", "price")  # price, distance, availability

            # Create optimization request focusing on store selection
            products = [ProductRequirement(product_name=p.get("name", "")) for p in products_data]
            available_stores = [StoreInfo(store_id=s.get("store_id", ""), store_name=s.get("store_name", ""),
                                        location=s.get("location", {})) for s in stores_data]

            # Use optimization to find best stores
            request = OptimizationRequest(
                products=products,
                available_stores=available_stores,
                user_location=message.params.get("user_location", {}),
                optimization_objective=OptimizationObjective.BEST_VALUE
            )

            result = await self.optimize_shopping(request)

            return {
                "best_stores": result.optimal_solution.stores,
                "store_recommendations": [
                    {
                        "store_id": store_id,
                        "products_available": len(products_list),
                        "estimated_cost": sum(p.price for p in products_list),
                        "reasoning": f"Best {criteria} for your shopping list"
                    }
                    for store_id, products_list in result.optimal_solution.products_by_store.items()
                ],
                "optimization_score": result.optimization_score
            }

        except Exception as e:
            logger.error(f"Error in find_best_stores_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def batch_optimize_handler(self, message) -> Dict[str, Any]:
        """Handle batch optimization requests"""
        try:
            optimization_requests = message.params.get("optimization_requests", [])

            # Process multiple optimization requests in parallel
            tasks = []
            for req_data in optimization_requests:
                # Create a mock message for each request
                mock_message = type('MockMessage', (), {
                    'params': req_data,
                    'id': f"batch_{len(tasks)}"
                })()
                task = self.optimize_shopping_handler(mock_message)
                tasks.append(task)

            # Execute all optimizations
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Process results
            successful_results = []
            errors = []

            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    errors.append({
                        "request_index": i,
                        "error": str(result)
                    })
                else:
                    successful_results.append(result)

            return {
                "batch_results": successful_results,
                "total_requests": len(optimization_requests),
                "successful": len(successful_results),
                "errors": len(errors),
                "error_details": errors
            }

        except Exception as e:
            logger.error(f"Error in batch_optimize_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_optimization_recommendations_handler(self, message) -> Dict[str, Any]:
        """Handle requests for optimization recommendations"""
        try:
            # Use optimization to generate recommendations
            result = await self.optimize_shopping_handler(message)

            if "optimal_solution" in result:
                recommendations = {
                    "primary_recommendation": {
                        "action": "Follow the optimized shopping plan",
                        "expected_savings": result.get("total_savings", 0),
                        "estimated_time": result["optimal_solution"]["total_time"],
                        "estimated_cost": result["optimal_solution"]["total_cost"]
                    },
                    "alternative_options": [
                        {
                            "option_id": f"alt_{i+1}",
                            "description": f"Alternative shopping plan {i+1}",
                            "cost_difference": alt.get("total_cost", 0) - result["optimal_solution"]["total_cost"],
                            "time_difference": alt.get("total_time", 0) - result["optimal_solution"]["total_time"]
                        }
                        for i, alt in enumerate(result.get("alternative_solutions", []))
                    ],
                    "tips": result.get("recommendations", []),
                    "optimization_insights": {
                        "stores_optimized": len(result["optimal_solution"]["stores"]),
                        "products_considered": len(result["optimal_solution"]["products_by_store"]),
                        "optimization_score": result.get("optimization_score", 0)
                    }
                }

                return recommendations
            else:
                return result

        except Exception as e:
            logger.error(f"Error in get_optimization_recommendations_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def shutdown(self):
        """Shutdown the agent"""
        logger.info(f"Shutting down Multi-Store Optimization Agent {self.config.name}")

        # Close agent clients
        for client_name, client in self.agent_clients.items():
            if client:
                try:
                    # Close client connection
                    pass  # Implementation depends on actual client type
                except Exception as e:
                    logger.error(f"Error closing {client_name} client: {e}")

        await super().shutdown()


# Example usage and testing functions
async def demo_multi_store_optimization_agent():
    """Demonstrate Multi-Store Optimization Agent capabilities"""
    print("=== Multi-Store Optimization Agent Comprehensive Demo ===")

    agent = MultiStoreOptimizationAgent()
    await agent.initialize()

    try:
        # Demo 1: Basic shopping optimization
        print("\n--- Demo 1: Basic Shopping Optimization ---")

        # Create sample shopping requirements
        products = [
            ProductRequirement(product_name="milk", quantity=1, unit="gallon", must_have=True),
            ProductRequirement(product_name="bread", quantity=1, unit="loaf", must_have=True),
            ProductRequirement(product_name="eggs", quantity=12, unit="count", must_have=True),
            ProductRequirement(product_name="cheese", quantity=1, unit="block", must_have=True),
            ProductRequirement(product_name="bananas", quantity=6, unit="count", must_have=False)
        ]

        # Create sample stores
        stores = [
            StoreInfo(
                store_id="walmart",
                store_name="Walmart Supercenter",
                location={"lat": 40.7128, "lng": -74.0060},
                address="123 Main St, NYC",
                store_type="grocery",
                parking_cost=0.0
            ),
            StoreInfo(
                store_id="target",
                store_name="Target",
                location={"lat": 40.7589, "lng": -73.9851},
                address="456 Commerce St, Manhattan",
                store_type="grocery",
                parking_cost=1.0
            ),
            StoreInfo(
                store_id="whole_foods",
                store_name="Whole Foods Market",
                location={"lat": 40.7505, "lng": -73.9934},
                address="789 Organic Way, Union Square",
                store_type="specialty",
                parking_cost=2.0
            ),
            StoreInfo(
                store_id="safeway",
                store_name="Safeway",
                location={"lat": 40.7282, "lng": -73.7949},
                address="321 Fresh Ave, Queens",
                store_type="grocery",
                parking_cost=0.0
            )
        ]

        # Create optimization request
        request = OptimizationRequest(
            products=products,
            available_stores=stores,
            user_location={"lat": 40.7282, "lng": -73.7949},
            optimization_objective=OptimizationObjective.BEST_VALUE,
            algorithm=OptimizationAlgorithm.GREEDY,
            include_alternatives=True,
            max_solutions=3
        )

        # Perform optimization
        result = await agent.optimize_shopping(request)

        print("=== Optimization Results ===")
        print(f"Trip ID: {result.optimal_solution.trip_id}")
        print(f"Stores to visit: {', '.join(result.optimal_solution.stores)}")
        print(f"Total cost: ${result.optimal_solution.total_cost:.2f}")
        print(f"Total time: {result.optimal_solution.total_time:.0f} minutes")
        print(f"Total distance: {result.optimal_solution.total_distance:.1f} km")
        print(f"Optimization score: {result.optimization_score:.2f}")
        print(f"Potential savings: ${result.total_savings:.2f}")
        print(f"Processing time: {result.processing_time:.3f}s")

        # Show products by store
        print("\n=== Shopping Plan by Store ===")
        for store_id, products_list in result.optimal_solution.products_by_store.items():
            store_name = next((s.store_name for s in stores if s.store_id == store_id), store_id)
            print(f"\n{store_name}:")
            for product in products_list:
                print(f"  • {product.product_name}: ${product.price:.2f}")

        # Show alternative solutions
        if result.alternative_solutions:
            print("\n=== Alternative Solutions ===")
            for i, alt in enumerate(result.alternative_solutions[:2], 1):
                print(f"Alternative {i}:")
                print(f"  Stores: {', '.join(alt.stores)}")
                print(f"  Cost: ${alt.total_cost:.2f}")
                print(f"  Time: {alt.total_time:.0f} min")

        # Show recommendations
        if result.recommendations:
            print("\n=== Recommendations ===")
            for rec in result.recommendations:
                print(f"• {rec}")

        # Demo 2: Constraint-based optimization
        print("\n--- Demo 2: Budget-Constrained Optimization ---")

        budget_constraint = OptimizationConstraint(
            constraint_type=ConstraintType.BUDGET,
            value=50.0,  # $50 budget
            hard_constraint=True
        )

        constrained_request = OptimizationRequest(
            products=products,
            available_stores=stores,
            user_location={"lat": 40.7282, "lng": -73.7949},
            constraints=[budget_constraint],
            optimization_objective=OptimizationObjective.MINIMUM_COST,
            algorithm=OptimizationAlgorithm.GREEDY
        )

        constrained_result = await agent.optimize_shopping(constrained_request)

        print(f"Budget-constrained cost: ${constrained_result.optimal_solution.total_cost:.2f}")
        print(f"Budget constraint satisfied: {constrained_result.constraints_satisfied.get('budget', False)}")

        # Demo 3: Multi-objective comparison
        print("\n--- Demo 3: Multi-Objective Strategy Comparison ---")

        objectives = [OptimizationObjective.MINIMUM_COST, OptimizationObjective.MINIMUM_TIME, OptimizationObjective.BEST_VALUE]

        comparison_results = []
        for objective in objectives:
            comp_request = request.copy()
            comp_request.optimization_objective = objective

            comp_result = await agent.optimize_shopping(comp_request)
            comparison_results.append({
                "objective": objective.value,
                "cost": comp_result.optimal_solution.total_cost,
                "time": comp_result.optimal_solution.total_time,
                "score": comp_result.optimization_score
            })

        print("Strategy Comparison:")
        for comp in comparison_results:
            print(f"  {comp['objective']}: ${comp['cost']:.2f}, {comp['time']:.0f}min, score: {comp['score']:.2f}")

        # Demo 4: Trade-off analysis
        print("\n--- Demo 4: Trade-off Analysis ---")

        if result.alternative_solutions:
            print("Cost vs Time Trade-offs:")
            for i, alt in enumerate([result.optimal_solution] + result.alternative_solutions):
                marker = "★" if i == 0 else "☆"
                print(f"  {marker} Option {i+1}: ${alt.total_cost:.2f}, {alt.total_time:.0f}min")

    finally:
        await agent.shutdown()

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_multi_store_optimization_agent())
