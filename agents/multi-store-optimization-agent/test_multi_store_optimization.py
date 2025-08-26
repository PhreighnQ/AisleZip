"""
Comprehensive Test Suite for Multi-Store Optimization Agent

This module provides extensive tests for the Multi-Store Optimization Agent,
covering combinatorial algorithms, constraint satisfaction, multi-objective optimization,
and MCP framework integration.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Multi-Store Optimization Agent components
from . import (
    MultiStoreOptimizationAgent, ShoppingTrip, ProductRequirement, StoreInfo,
    StoreProductOption, Location, OptimizationRequest, OptimizationResult,
    OptimizationObjective, OptimizationAlgorithm, ConstraintType,
    OptimizationConstraint, GreedyOptimizer, GeneticOptimizer
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestDataStructures:
    """Test core data structures"""

    def test_product_requirement_creation(self):
        """Test creating ProductRequirement"""
        product = ProductRequirement(
            product_name="organic milk",
            quantity=1.0,
            unit="gallon",
            preferred_brands=["Organic Farms", "Whole Foods"],
            max_price_per_unit=5.00,
            must_have=True,
            category="dairy"
        )

        assert product.product_name == "organic milk"
        assert product.quantity == 1.0
        assert product.unit == "gallon"
        assert product.preferred_brands == ["Organic Farms", "Whole Foods"]
        assert product.max_price_per_unit == 5.00
        assert product.must_have is True
        assert product.category == "dairy"

    def test_store_info_creation(self):
        """Test creating StoreInfo"""
        store = StoreInfo(
            store_id="walmart_1",
            store_name="Walmart Supercenter",
            location={"lat": 40.7128, "lng": -74.0060},
            address="123 Main St, NYC",
            store_type="grocery",
            parking_cost=0.0
        )

        assert store.store_id == "walmart_1"
        assert store.store_name == "Walmart Supercenter"
        assert store.location == {"lat": 40.7128, "lng": -74.0060}
        assert store.address == "123 Main St, NYC"
        assert store.store_type == "grocery"
        assert store.parking_cost == 0.0

    def test_store_product_option_creation(self):
        """Test creating StoreProductOption"""
        option = StoreProductOption(
            product_id="milk_001",
            product_name="Whole Milk",
            store_id="walmart_1",
            store_name="Walmart",
            price=3.99,
            currency="USD",
            availability_status="in_stock",
            quantity_available=25,
            distance_from_user=5.2,
            estimated_pickup_time=10.0,
            brand="Great Value",
            quality_score=0.85
        )

        assert option.product_id == "milk_001"
        assert option.product_name == "Whole Milk"
        assert option.store_id == "walmart_1"
        assert option.price == 3.99
        assert option.availability_status == "in_stock"
        assert option.quantity_available == 25
        assert option.distance_from_user == 5.2
        assert option.estimated_pickup_time == 10.0
        assert option.brand == "Great Value"
        assert option.quality_score == 0.85

    def test_shopping_trip_creation(self):
        """Test creating ShoppingTrip"""
        trip = ShoppingTrip(
            trip_id="trip_001",
            stores=["walmart", "target"],
            products_by_store={
                "walmart": [StoreProductOption(product_id="milk", product_name="Milk", store_id="walmart", store_name="Walmart", price=3.99)],
                "target": [StoreProductOption(product_id="bread", product_name="Bread", store_id="target", store_name="Target", price=2.49)]
            },
            total_cost=6.48,
            total_time=45.0,
            total_distance=12.5
        )

        assert trip.trip_id == "trip_001"
        assert trip.stores == ["walmart", "target"]
        assert len(trip.products_by_store) == 2
        assert trip.total_cost == 6.48
        assert trip.total_time == 45.0
        assert trip.total_distance == 12.5

    def test_optimization_constraint_creation(self):
        """Test creating OptimizationConstraint"""
        constraint = OptimizationConstraint(
            constraint_type=ConstraintType.BUDGET,
            value=50.0,
            weight=1.0,
            hard_constraint=True
        )

        assert constraint.constraint_type == ConstraintType.BUDGET
        assert constraint.value == 50.0
        assert constraint.weight == 1.0
        assert constraint.hard_constraint is True

    def test_optimization_request_creation(self):
        """Test creating OptimizationRequest"""
        products = [ProductRequirement(product_name="milk", quantity=1, unit="gallon")]
        stores = [StoreInfo(store_id="walmart", store_name="Walmart", location={"lat": 0, "lng": 0})]

        request = OptimizationRequest(
            products=products,
            available_stores=stores,
            user_location={"lat": 0, "lng": 0},
            optimization_objective=OptimizationObjective.BEST_VALUE,
            algorithm=OptimizationAlgorithm.GREEDY,
            max_solutions=3,
            include_alternatives=True
        )

        assert len(request.products) == 1
        assert len(request.available_stores) == 1
        assert request.user_location == {"lat": 0, "lng": 0}
        assert request.optimization_objective == OptimizationObjective.BEST_VALUE
        assert request.algorithm == OptimizationAlgorithm.GREEDY
        assert request.max_solutions == 3
        assert request.include_alternatives is True


class TestOptimizationAlgorithms:
    """Test optimization algorithms"""

    def setup_method(self):
        """Set up test fixtures"""
        self.stores = [
            StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0}),
            StoreInfo("target", "Target", {"lat": 1, "lng": 1}),
            StoreInfo("whole_foods", "Whole Foods", {"lat": 2, "lng": 2})
        ]

        self.products = {
            "milk": [
                StoreProductOption("milk_w", "Milk", "walmart", "Walmart", 3.99, distance_from_user=5),
                StoreProductOption("milk_t", "Milk", "target", "Target", 4.49, distance_from_user=8),
                StoreProductOption("milk_wf", "Milk", "whole_foods", "Whole Foods", 5.99, distance_from_user=12)
            ],
            "bread": [
                StoreProductOption("bread_w", "Bread", "walmart", "Walmart", 2.99, distance_from_user=5),
                StoreProductOption("bread_t", "Bread", "target", "Target", 3.49, distance_from_user=8)
            ]
        }

        self.user_location = {"lat": 0, "lng": 0}

    def test_greedy_optimizer_creation(self):
        """Test creating GreedyOptimizer"""
        optimizer = GreedyOptimizer(self.stores, self.products, self.user_location)

        assert optimizer.stores == self.stores
        assert optimizer.products == self.products
        assert optimizer.user_location == self.user_location

    def test_greedy_optimizer_optimization(self):
        """Test GreedyOptimizer optimization"""
        optimizer = GreedyOptimizer(self.stores, self.products, self.user_location)

        products = [ProductRequirement(product_name="milk"), ProductRequirement(product_name="bread")]
        request = OptimizationRequest(products=products, available_stores=self.stores, user_location=self.user_location)

        trip = optimizer.optimize(request)

        assert isinstance(trip, ShoppingTrip)
        assert trip.trip_id.startswith("trip_")
        assert len(trip.stores) > 0
        assert len(trip.products_by_store) > 0
        assert trip.total_cost > 0

    def test_genetic_optimizer_creation(self):
        """Test creating GeneticOptimizer"""
        optimizer = GeneticOptimizer(self.stores, self.products, self.user_location)

        assert optimizer.stores == self.stores
        assert optimizer.products == self.products
        assert optimizer.user_location == self.user_location
        assert optimizer.population_size == 50
        assert optimizer.generations == 100
        assert optimizer.mutation_rate == 0.1

    def test_genetic_optimizer_optimization(self):
        """Test GeneticOptimizer optimization"""
        optimizer = GeneticOptimizer(self.stores, self.products, self.user_location)

        products = [ProductRequirement(product_name="milk")]
        request = OptimizationRequest(products=products, available_stores=self.stores, user_location=self.user_location)

        trip = optimizer.optimize(request)

        assert isinstance(trip, ShoppingTrip)
        assert trip.trip_id.startswith("genetic_trip_")
        assert len(trip.stores) > 0
        assert trip.total_cost > 0


@pytest.mark.asyncio
class TestMultiStoreOptimizationAgent:
    """Test Multi-Store Optimization Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = MultiStoreOptimizationAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "multi-store-optimization-agent"
        assert self.agent.config.type.name == "MULTI_STORE_OPTIMIZATION"
        assert "combinatorial_optimization" in self.agent.capabilities
        assert "multi_objective_optimization" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "optimize_shopping", "compare_optimization_strategies",
            "analyze_trade_offs", "generate_shopping_plan",
            "optimize_with_constraints", "find_best_stores",
            "batch_optimize", "get_optimization_recommendations",
            "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_optimizers_initialization(self):
        """Test optimizer initialization"""
        assert hasattr(self.agent, 'optimizers')
        assert isinstance(self.agent.optimizers, dict)
        assert OptimizationAlgorithm.GREEDY in self.agent.optimizers
        assert OptimizationAlgorithm.GENETIC_ALGORITHM in self.agent.optimizers

    @pytest.mark.asyncio
    async def test_agent_initialization_with_clients(self):
        """Test agent initialization with agent clients"""
        await self.agent.initialize()

        try:
            # Should have agent clients initialized
            assert hasattr(self.agent, 'agent_clients')
            assert isinstance(self.agent.agent_clients, dict)

            # Should have mock clients for testing
            assert "item_parser" in self.agent.agent_clients
            assert "catalog_matching" in self.agent.agent_clients
            assert "price_availability" in self.agent.agent_clients
            assert "routing_cost" in self.agent.agent_clients

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_optimize_shopping_basic(self):
        """Test basic shopping optimization"""
        await self.agent.initialize()

        try:
            # Create sample request
            products = [ProductRequirement(product_name="milk", quantity=1, unit="gallon")]
            stores = [StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0}, store_type="grocery")]

            request = OptimizationRequest(
                products=products,
                available_stores=stores,
                user_location={"lat": 0, "lng": 0},
                optimization_objective=OptimizationObjective.MINIMUM_COST,
                algorithm=OptimizationAlgorithm.GREEDY,
                max_solutions=1
            )

            # Perform optimization
            result = await self.agent.optimize_shopping(request)

            assert isinstance(result, OptimizationResult)
            assert isinstance(result.optimal_solution, ShoppingTrip)
            assert result.optimal_solution.total_cost > 0
            assert result.optimization_score >= 0
            assert result.processing_time >= 0

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_optimize_shopping_with_constraints(self):
        """Test shopping optimization with constraints"""
        await self.agent.initialize()

        try:
            # Create sample request with constraints
            products = [ProductRequirement(product_name="milk", quantity=1, unit="gallon")]
            stores = [StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0}, store_type="grocery")]

            budget_constraint = OptimizationConstraint(
                constraint_type=ConstraintType.BUDGET,
                value=10.0,
                hard_constraint=True
            )

            request = OptimizationRequest(
                products=products,
                available_stores=stores,
                user_location={"lat": 0, "lng": 0},
                constraints=[budget_constraint],
                optimization_objective=OptimizationObjective.BEST_VALUE
            )

            # Perform optimization
            result = await self.agent.optimize_shopping(request)

            assert isinstance(result, OptimizationResult)
            assert result.optimal_solution.total_cost <= 10.0
            assert "budget" in result.constraints_satisfied

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_optimization_with_alternatives(self):
        """Test optimization with alternative solutions"""
        await self.agent.initialize()

        try:
            # Create sample request
            products = [ProductRequirement(product_name="milk", quantity=1, unit="gallon")]
            stores = [
                StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0}, store_type="grocery"),
                StoreInfo("target", "Target", {"lat": 1, "lng": 1}, store_type="grocery")
            ]

            request = OptimizationRequest(
                products=products,
                available_stores=stores,
                user_location={"lat": 0, "lng": 0},
                include_alternatives=True,
                max_solutions=2
            )

            # Perform optimization
            result = await self.agent.optimize_shopping(request)

            assert isinstance(result, OptimizationResult)
            assert len(result.alternative_solutions) > 0
            assert len(result.trade_off_analysis) > 0

        finally:
            await self.agent.shutdown()

    def test_cost_calculation(self):
        """Test cost calculation methods"""
        # Test cost calculation for a trip
        trip = ShoppingTrip(
            trip_id="test_trip",
            stores=["walmart"],
            products_by_store={"walmart": [
                StoreProductOption("milk", "Milk", "walmart", "Walmart", 3.99)
            ]},
            total_cost=3.99
        )

        # Should have basic cost structure
        assert trip.total_cost == 3.99
        assert isinstance(trip.products_by_store, dict)

    def test_constraint_validation(self):
        """Test constraint validation"""
        # Test budget constraint
        budget_constraint = OptimizationConstraint(
            constraint_type=ConstraintType.BUDGET,
            value=10.0,
            hard_constraint=True
        )

        assert budget_constraint.constraint_type == ConstraintType.BUDGET
        assert budget_constraint.value == 10.0
        assert budget_constraint.hard_constraint is True

    def test_multi_objective_weights(self):
        """Test multi-objective weight calculations"""
        # Test that weights are properly normalized
        weights = {"cost": 0.4, "time": 0.3, "convenience": 0.2, "environmental": 0.1}

        total_weight = sum(weights.values())
        assert abs(total_weight - 1.0) < 0.001

        for objective, weight in weights.items():
            assert 0 <= weight <= 1


@pytest.mark.asyncio
class TestMCPIntegration:
    """Test MCP framework integration"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = MultiStoreOptimizationAgent()

    @pytest.mark.asyncio
    async def test_optimize_shopping_handler(self):
        """Test the optimize_shopping message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="optimize_shopping",
                params={
                    "products": [
                        {"name": "milk", "quantity": 1, "unit": "gallon", "must_have": True},
                        {"name": "bread", "quantity": 1, "unit": "loaf", "must_have": True}
                    ],
                    "available_stores": [
                        {"store_id": "walmart", "store_name": "Walmart", "location": {"lat": 0, "lng": 0}, "store_type": "grocery"},
                        {"store_id": "target", "store_name": "Target", "location": {"lat": 1, "lng": 1}, "store_type": "grocery"}
                    ],
                    "user_location": {"lat": 0, "lng": 0},
                    "optimization_objective": "best_value",
                    "algorithm": "greedy",
                    "max_solutions": 2,
                    "include_alternatives": True
                },
                source_agent="test-client",
                target_agent="multi-store-optimization-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "optimal_solution" in response.result
            assert "optimization_score" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_compare_optimization_strategies_handler(self):
        """Test the compare_optimization_strategies message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="compare_optimization_strategies",
                params={
                    "products": [
                        {"name": "milk", "quantity": 1, "unit": "gallon"}
                    ],
                    "available_stores": [
                        {"store_id": "walmart", "store_name": "Walmart", "location": {"lat": 0, "lng": 0}}
                    ],
                    "user_location": {"lat": 0, "lng": 0}
                },
                source_agent="test-client",
                target_agent="multi-store-optimization-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "strategy_comparison" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_analyze_trade_offs_handler(self):
        """Test the analyze_trade_offs message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="analyze_trade_offs",
                params={
                    "products": [{"name": "milk", "quantity": 1}],
                    "available_stores": [
                        {"store_id": "walmart", "store_name": "Walmart", "location": {"lat": 0, "lng": 0}},
                        {"store_id": "target", "store_name": "Target", "location": {"lat": 1, "lng": 1}}
                    ],
                    "user_location": {"lat": 0, "lng": 0}
                },
                source_agent="test-client",
                target_agent="multi-store-optimization-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "trade_off_analysis" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_optimize_with_constraints_handler(self):
        """Test the optimize_with_constraints message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="optimize_with_constraints",
                params={
                    "products": [{"name": "milk", "quantity": 1}],
                    "available_stores": [{"store_id": "walmart", "store_name": "Walmart", "location": {"lat": 0, "lng": 0}}],
                    "user_location": {"lat": 0, "lng": 0},
                    "constraints": [
                        {"type": "budget", "value": 10.0, "hard_constraint": True}
                    ]
                },
                source_agent="test-client",
                target_agent="multi-store-optimization-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_find_best_stores_handler(self):
        """Test the find_best_stores message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="find_best_stores",
                params={
                    "products": [{"name": "milk", "quantity": 1}],
                    "available_stores": [
                        {"store_id": "walmart", "store_name": "Walmart", "location": {"lat": 0, "lng": 0}},
                        {"store_id": "target", "store_name": "Target", "location": {"lat": 1, "lng": 1}}
                    ],
                    "user_location": {"lat": 0, "lng": 0},
                    "criteria": "price"
                },
                source_agent="test-client",
                target_agent="multi-store-optimization-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "best_stores" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_batch_optimize_handler(self):
        """Test the batch_optimize message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="batch_optimize",
                params={
                    "optimization_requests": [
                        {
                            "products": [{"name": "milk", "quantity": 1}],
                            "available_stores": [{"store_id": "walmart", "store_name": "Walmart", "location": {"lat": 0, "lng": 0}}],
                            "user_location": {"lat": 0, "lng": 0}
                        },
                        {
                            "products": [{"name": "bread", "quantity": 1}],
                            "available_stores": [{"store_id": "target", "store_name": "Target", "location": {"lat": 1, "lng": 1}}],
                            "user_location": {"lat": 0, "lng": 0}
                        }
                    ]
                },
                source_agent="test-client",
                target_agent="multi-store-optimization-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "batch_results" in response.result
            assert len(response.result["batch_results"]) == 2

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling in message processing"""
        message = MCPProtocol.create_request(
            method="optimize_shopping",
            params={},  # Missing required products
            source_agent="test-client",
            target_agent="multi-store-optimization-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS

    @pytest.mark.asyncio
    async def test_missing_parameters(self):
        """Test handling of missing required parameters"""
        message = MCPProtocol.create_request(
            method="optimize_shopping",
            params={
                "products": [{"name": "milk"}]
                # Missing available_stores and user_location
            },
            source_agent="test-client",
            target_agent="multi-store-optimization-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import MultiStoreOptimizationConfig

        config = MultiStoreOptimizationConfig()

        assert config.agent_name == "multi-store-optimization-agent"
        assert config.max_products_per_request == 50
        assert config.max_stores_per_request == 20
        assert config.performance.enable_caching is True
        assert config.learning.enable_learning is True

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, MultiStoreOptimizationConfig

        config = MultiStoreOptimizationConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = MultiStoreOptimizationConfig()
        invalid_config.max_products_per_request = -1  # Invalid value
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("max_products_per_request" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = MultiStoreOptimizationAgent()

    def test_algorithm_selection_performance(self):
        """Test algorithm selection performance"""
        import time

        algorithms = [OptimizationAlgorithm.GREEDY, OptimizationAlgorithm.GENETIC_ALGORITHM]
        iterations = 100

        start_time = time.time()

        for _ in range(iterations):
            algorithm = algorithms[_ % len(algorithms)]
            assert algorithm in self.agent.optimizers

        end_time = time.time()
        avg_time = (end_time - start_time) / iterations

        assert avg_time < 0.0001  # Should be very fast

    def test_constraint_validation_performance(self):
        """Test constraint validation performance"""
        import time

        constraints = [
            OptimizationConstraint(ConstraintType.BUDGET, 50.0, hard_constraint=True),
            OptimizationConstraint(ConstraintType.TIME_LIMIT, 60.0, hard_constraint=False),
            OptimizationConstraint(ConstraintType.STORE_DISTANCE, 25.0, hard_constraint=False)
        ]

        iterations = 1000
        start_time = time.time()

        for _ in range(iterations):
            for constraint in constraints:
                assert constraint.constraint_type in ConstraintType
                assert constraint.weight >= 0

        end_time = time.time()
        avg_time = (end_time - start_time) / (iterations * len(constraints))

        assert avg_time < 0.00001  # Should be very fast


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = MultiStoreOptimizationAgent()

    def test_empty_product_list(self):
        """Test handling empty product list"""
        request = OptimizationRequest(
            products=[],
            available_stores=[StoreInfo("test", "Test Store", {"lat": 0, "lng": 0})],
            user_location={"lat": 0, "lng": 0}
        )

        assert len(request.products) == 0

    def test_single_store_single_product(self):
        """Test handling single store and single product"""
        products = [ProductRequirement(product_name="milk")]
        stores = [StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0})]

        request = OptimizationRequest(products=products, available_stores=stores, user_location={"lat": 0, "lng": 0})

        assert len(request.products) == 1
        assert len(request.available_stores) == 1

    def test_extreme_constraint_values(self):
        """Test handling extreme constraint values"""
        # Very tight budget
        tight_budget = OptimizationConstraint(ConstraintType.BUDGET, 1.0, hard_constraint=True)
        assert tight_budget.value == 1.0

        # Very loose time limit
        loose_time = OptimizationConstraint(ConstraintType.TIME_LIMIT, 480.0, hard_constraint=False)  # 8 hours
        assert loose_time.value == 480.0

        # Zero weight constraint
        zero_weight = OptimizationConstraint(ConstraintType.STORE_DISTANCE, 50.0, weight=0.0)
        assert zero_weight.weight == 0.0

    def test_unicode_product_names(self):
        """Test handling unicode product names"""
        unicode_products = [
            ProductRequirement(product_name="Café au Lait"),
            ProductRequirement(product_name="México Lindo"),
            ProductRequirement(product_name="São Paulo Coffee")
        ]

        for product in unicode_products:
            assert len(product.product_name) > 0

    def test_extreme_coordinates(self):
        """Test handling extreme coordinate values"""
        # Various global locations
        locations = [
            {"lat": 90, "lng": 0},      # North Pole
            {"lat": -90, "lng": 0},     # South Pole
            {"lat": 0, "lng": 180},     # International Date Line
            {"lat": 0, "lng": -180},    # International Date Line (other side)
            {"lat": 51.5074, "lng": -0.1278},  # London
            {"lat": 35.6762, "lng": 139.6503}  # Tokyo
        ]

        for location in locations:
            store = StoreInfo("test", "Test Store", location)
            assert -90 <= store.location["lat"] <= 90
            assert -180 <= store.location["lng"] <= 180

    def test_large_numbers(self):
        """Test handling large numbers"""
        # Large quantities
        large_quantity = ProductRequirement(product_name="rice", quantity=100, unit="kg")
        assert large_quantity.quantity == 100

        # High prices
        high_price_option = StoreProductOption(
            "expensive_item", "Expensive Item", "luxury_store",
            "Luxury Store", 9999.99
        )
        assert high_price_option.price == 9999.99

        # Long distances
        long_distance_option = StoreProductOption(
            "distant_item", "Distant Item", "remote_store",
            "Remote Store", 10.0, distance_from_user=500.0
        )
        assert long_distance_option.distance_from_user == 500.0

    def test_constraint_combinations(self):
        """Test various constraint combinations"""
        constraints = [
            OptimizationConstraint(ConstraintType.BUDGET, 50.0, hard_constraint=True),
            OptimizationConstraint(ConstraintType.TIME_LIMIT, 60.0, hard_constraint=False),
            OptimizationConstraint(ConstraintType.STORE_DISTANCE, 25.0, weight=0.5),
            OptimizationConstraint(ConstraintType.PRODUCT_AVAILABILITY, 0.8, hard_constraint=True),
            OptimizationConstraint(ConstraintType.DIETARY_RESTRICTIONS, ["vegetarian"], hard_constraint=True)
        ]

        assert len(constraints) == 5

        # Check constraint properties
        hard_constraints = [c for c in constraints if c.hard_constraint]
        soft_constraints = [c for c in constraints if not c.hard_constraint]

        assert len(hard_constraints) == 3
        assert len(soft_constraints) == 2


class TestLearningAndAdaptation:
    """Test learning and adaptation capabilities"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = MultiStoreOptimizationAgent()

    def test_configuration_access(self):
        """Test configuration access"""
        assert hasattr(self.agent, 'config')
        assert self.agent.config.agent_name == "multi-store-optimization-agent"

    def test_handler_registration(self):
        """Test that all handlers are registered"""
        expected_handlers = [
            "optimize_shopping", "compare_optimization_strategies",
            "analyze_trade_offs", "generate_shopping_plan",
            "optimize_with_constraints", "find_best_stores",
            "batch_optimize", "get_optimization_recommendations"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_algorithm_access(self):
        """Test algorithm access"""
        assert hasattr(self.agent, 'optimizers')
        assert len(self.agent.optimizers) > 0

        # Check that we can access different algorithms
        for algorithm in OptimizationAlgorithm:
            if algorithm in self.agent.optimizers:
                optimizer_class = self.agent.optimizers[algorithm]
                assert optimizer_class is not None

    def test_objective_enum_values(self):
        """Test optimization objective enum values"""
        objectives = [
            OptimizationObjective.MINIMUM_COST,
            OptimizationObjective.MINIMUM_TIME,
            OptimizationObjective.BEST_VALUE,
            OptimizationObjective.ENVIRONMENTAL,
            OptimizationObjective.CONVENIENCE,
            OptimizationObjective.MULTI_OBJECTIVE
        ]

        assert len(objectives) == 6

        for objective in objectives:
            assert isinstance(objective, OptimizationObjective)


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = MultiStoreOptimizationAgent()

    @pytest.mark.asyncio
    async def test_complete_optimization_workflow(self):
        """Test complete optimization workflow"""
        await self.agent.initialize()

        try:
            # Create comprehensive shopping scenario
            products = [
                ProductRequirement("milk", 1, "gallon", must_have=True, category="dairy"),
                ProductRequirement("bread", 1, "loaf", must_have=True, category="bakery"),
                ProductRequirement("eggs", 1, "dozen", must_have=True, category="dairy"),
                ProductRequirement("cheese", 1, "block", must_have=False, category="dairy"),
                ProductRequirement("bananas", 6, "count", must_have=False, category="produce")
            ]

            stores = [
                StoreInfo("walmart", "Walmart Supercenter", {"lat": 40.7128, "lng": -74.0060},
                         "123 Main St, NYC", "grocery", parking_cost=0.0),
                StoreInfo("target", "Target", {"lat": 40.7589, "lng": -73.9851},
                         "456 Commerce St, Manhattan", "grocery", parking_cost=1.0),
                StoreInfo("whole_foods", "Whole Foods Market", {"lat": 40.7505, "lng": -73.9934},
                         "789 Organic Way, Union Square", "specialty", parking_cost=2.0),
                StoreInfo("safeway", "Safeway", {"lat": 40.7282, "lng": -73.7949},
                         "321 Fresh Ave, Queens", "grocery", parking_cost=0.0)
            ]

            user_location = {"lat": 40.7282, "lng": -73.7949}

            # Create constraints
            constraints = [
                OptimizationConstraint(ConstraintType.BUDGET, 50.0, weight=1.0, hard_constraint=True),
                OptimizationConstraint(ConstraintType.TIME_LIMIT, 90.0, weight=0.8, hard_constraint=False),
                OptimizationConstraint(ConstraintType.STORE_DISTANCE, 25.0, weight=0.6, hard_constraint=False)
            ]

            # Create optimization request
            request = OptimizationRequest(
                products=products,
                available_stores=stores,
                user_location=user_location,
                constraints=constraints,
                optimization_objective=OptimizationObjective.BEST_VALUE,
                algorithm=OptimizationAlgorithm.GREEDY,
                max_solutions=3,
                include_alternatives=True,
                detailed_analysis=True
            )

            # Perform optimization
            result = await self.agent.optimize_shopping(request)

            # Validate comprehensive results
            assert isinstance(result, OptimizationResult)
            assert isinstance(result.optimal_solution, ShoppingTrip)
            assert result.optimal_solution.trip_id is not None
            assert len(result.optimal_solution.stores) > 0
            assert result.optimal_solution.total_cost > 0
            assert result.optimal_solution.total_time > 0
            assert result.optimization_score >= 0
            assert result.processing_time >= 0

            # Validate constraints satisfaction
            assert isinstance(result.constraints_satisfied, dict)
            assert "budget" in result.constraints_satisfied

            # Validate trade-off analysis
            if result.alternative_solutions:
                assert len(result.trade_off_analysis) > 0

            # Validate recommendations
            assert isinstance(result.recommendations, list)

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_multi_algorithm_comparison(self):
        """Test comparing different optimization algorithms"""
        await self.agent.initialize()

        try:
            products = [ProductRequirement("milk", 1, "gallon")]
            stores = [StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0})]
            user_location = {"lat": 0, "lng": 0}

            algorithms = [OptimizationAlgorithm.GREEDY, OptimizationAlgorithm.GENETIC_ALGORITHM]
            results = {}

            for algorithm in algorithms:
                if algorithm in self.agent.optimizers:
                    request = OptimizationRequest(
                        products=products,
                        available_stores=stores,
                        user_location=user_location,
                        algorithm=algorithm
                    )

                    result = await self.agent.optimize_shopping(request)
                    results[algorithm.value] = {
                        "cost": result.optimal_solution.total_cost,
                        "time": result.optimal_solution.total_time,
                        "score": result.optimization_score
                    }

            # Should have results for available algorithms
            assert len(results) > 0

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_constraint_impact_analysis(self):
        """Test analyzing constraint impact on optimization"""
        await self.agent.initialize()

        try:
            products = [ProductRequirement("milk", 1, "gallon")]
            stores = [StoreInfo("walmart", "Walmart", {"lat": 0, "lng": 0})]
            user_location = {"lat": 0, "lng": 0}

            # Test with different budget constraints
            budgets = [5.0, 10.0, 20.0, 50.0]
            budget_results = {}

            for budget in budgets:
                constraint = OptimizationConstraint(ConstraintType.BUDGET, budget, hard_constraint=True)
                request = OptimizationRequest(
                    products=products,
                    available_stores=stores,
                    user_location=user_location,
                    constraints=[constraint]
                )

                result = await self.agent.optimize_shopping(request)
                budget_results[budget] = result.optimal_solution.total_cost

            # Results should be at or below budget constraints
            for budget, actual_cost in budget_results.items():
                assert actual_cost <= budget

        finally:
            await self.agent.shutdown()


# Demo and usage examples
async def demo_multi_store_optimization_agent():
    """Comprehensive demo of Multi-Store Optimization Agent capabilities"""
    print("=== Multi-Store Optimization Agent Comprehensive Demo ===")

    agent = MultiStoreOptimizationAgent()
    await agent.initialize()

    try:
        # Demo 1: Basic shopping optimization
        print("\n--- Demo 1: Basic Shopping Optimization ---")

        # Create sample shopping requirements
        products = [
            ProductRequirement("milk", 1, "gallon", must_have=True, category="dairy"),
            ProductRequirement("bread", 1, "loaf", must_have=True, category="bakery"),
            ProductRequirement("eggs", 1, "dozen", must_have=True, category="dairy"),
            ProductRequirement("cheese", 1, "block", must_have=False, category="dairy"),
            ProductRequirement("bananas", 6, "count", must_have=False, category="produce")
        ]

        # Create sample stores
        stores = [
            StoreInfo("walmart", "Walmart Supercenter", {"lat": 40.7128, "lng": -74.0060},
                     "123 Main St, NYC", "grocery", parking_cost=0.0),
            StoreInfo("target", "Target", {"lat": 40.7589, "lng": -73.9851},
                     "456 Commerce St, Manhattan", "grocery", parking_cost=1.0),
            StoreInfo("whole_foods", "Whole Foods Market", {"lat": 40.7505, "lng": -73.9934},
                     "789 Organic Way, Union Square", "specialty", parking_cost=2.0),
            StoreInfo("safeway", "Safeway", {"lat": 40.7282, "lng": -73.7949},
                     "321 Fresh Ave, Queens", "grocery", parking_cost=0.0)
        ]

        # Create optimization request
        request = OptimizationRequest(
            products=products,
            available_stores=stores,
            user_location={"lat": 40.7282, "lng": -73.7949},
            optimization_objective=OptimizationObjective.BEST_VALUE,
            algorithm=OptimizationAlgorithm.GREEDY,
            max_solutions=3,
            include_alternatives=True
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

        # Demo 2: Budget-constrained optimization
        print("\n--- Demo 2: Budget-Constrained Optimization ---")

        budget_constraint = OptimizationConstraint(
            constraint_type=ConstraintType.BUDGET,
            value=25.0,  # $25 budget
            hard_constraint=True
        )

        constrained_request = OptimizationRequest(
            products=products,
            available_stores=stores,
            user_location={"lat": 40.7282, "lng": -73.7949},
            constraints=[budget_constraint],
            optimization_objective=OptimizationObjective.MINIMUM_COST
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

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
