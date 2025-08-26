"""
Comprehensive Test Suite for Routing & Cost Agent

This module provides extensive tests for the Routing & Cost Agent,
covering route optimization, Google Maps integration, cost calculation,
and MCP framework integration.
"""

import asyncio
import pytest
import json
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from typing import Dict, List, Any
from datetime import datetime, timedelta

# Import the Routing & Cost Agent components
from . import (
    RoutingCostAgent, Route, RouteLeg, RouteStep, OptimizedRoute,
    StoreWaypoint, Location, TransportationMode, RouteOptimization,
    TrafficCondition, CostFactors, RouteCost, RouteRequest, RouteResponse,
    GoogleMapsClient, MockMapsClient
)
from ..mcp-framework import (
    MCPMessage, MCPProtocol, MessageType, ErrorCode
)


class TestLocation:
    """Test Location data structure"""

    def test_location_creation(self):
        """Test creating a Location"""
        location = Location(
            latitude=40.7128,
            longitude=-74.0060,
            address="New York, NY",
            name="Central Park"
        )

        assert location.latitude == 40.7128
        assert location.longitude == -74.0060
        assert location.address == "New York, NY"
        assert location.name == "Central Park"

    def test_location_to_dict(self):
        """Test converting Location to dictionary"""
        location = Location(latitude=40.7128, longitude=-74.0060, address="NYC")
        location_dict = location.to_dict()

        assert location_dict["lat"] == 40.7128
        assert location_dict["lng"] == -74.0060
        assert location_dict["address"] == "NYC"

    def test_location_from_dict(self):
        """Test creating Location from dictionary"""
        data = {"lat": 40.7128, "lng": -74.0060, "address": "NYC", "name": "Central Park"}
        location = Location.from_dict(data)

        assert location.latitude == 40.7128
        assert location.longitude == -74.0060
        assert location.address == "NYC"
        assert location.name == "Central Park"

    def test_distance_calculation(self):
        """Test distance calculation between locations"""
        loc1 = Location(latitude=40.7128, longitude=-74.0060)  # NYC
        loc2 = Location(latitude=34.0522, longitude=-118.2437)  # LA

        distance = loc1.distance_to(loc2)

        # Distance between NYC and LA should be around 3900-4000 km
        assert 3900 <= distance <= 4100


class TestRouteStructures:
    """Test Route data structures"""

    def test_route_creation(self):
        """Test creating a Route"""
        route = Route(
            summary="Test Route",
            total_distance=10000,
            total_duration=1800,
            total_duration_in_traffic=2100
        )

        assert route.summary == "Test Route"
        assert route.total_distance == 10000
        assert route.total_duration == 1800
        assert route.total_duration_in_traffic == 2100

    def test_route_leg_creation(self):
        """Test creating a RouteLeg"""
        start_location = Location(40.7128, -74.0060)
        end_location = Location(40.7589, -73.9851)

        leg = RouteLeg(
            start_address="NYC",
            end_address="Manhattan",
            distance=5000,
            duration=900,
            duration_in_traffic=1200,
            start_location=start_location,
            end_location=end_location
        )

        assert leg.start_address == "NYC"
        assert leg.end_address == "Manhattan"
        assert leg.distance == 5000
        assert leg.duration == 900
        assert leg.duration_in_traffic == 1200

    def test_store_waypoint_creation(self):
        """Test creating a StoreWaypoint"""
        location = Location(40.7128, -74.0060, address="Walmart")

        waypoint = StoreWaypoint(
            store_id="walmart_1",
            store_name="Walmart",
            location=location,
            products_to_purchase=["milk", "bread"],
            estimated_shopping_time=900,
            parking_cost=2.0
        )

        assert waypoint.store_id == "walmart_1"
        assert waypoint.store_name == "Walmart"
        assert waypoint.products_to_purchase == ["milk", "bread"]
        assert waypoint.estimated_shopping_time == 900
        assert waypoint.parking_cost == 2.0

    def test_cost_factors_creation(self):
        """Test creating CostFactors"""
        cost_factors = CostFactors(
            fuel_cost_per_liter=1.50,
            fuel_efficiency=12.0,
            time_value_per_hour=25.0,
            toll_cost_per_km=0.10
        )

        assert cost_factors.fuel_cost_per_liter == 1.50
        assert cost_factors.fuel_efficiency == 12.0
        assert cost_factors.time_value_per_hour == 25.0
        assert cost_factors.toll_cost_per_km == 0.10

    def test_route_cost_creation(self):
        """Test creating RouteCost"""
        cost = RouteCost(
            fuel_cost=10.0,
            time_cost=15.0,
            toll_cost=2.0,
            total_cost=27.0
        )

        assert cost.fuel_cost == 10.0
        assert cost.time_cost == 15.0
        assert cost.toll_cost == 2.0
        assert cost.total_cost == 27.0

    def test_optimized_route_creation(self):
        """Test creating an OptimizedRoute"""
        route = Route(total_distance=10000, total_duration=1800)
        waypoint = StoreWaypoint(
            store_id="test",
            store_name="Test Store",
            location=Location(40.7128, -74.0060)
        )
        cost = RouteCost(total_cost=25.0)

        optimized_route = OptimizedRoute(
            route=route,
            waypoints=[waypoint],
            total_stops=1,
            total_cost=cost,
            optimization_score=0.85
        )

        assert optimized_route.route == route
        assert optimized_route.waypoints == [waypoint]
        assert optimized_route.total_stops == 1
        assert optimized_route.total_cost.total_cost == 25.0
        assert optimized_route.optimization_score == 0.85


class TestMapsClients:
    """Test Maps API clients"""

    def test_google_maps_client_creation(self):
        """Test creating GoogleMapsClient"""
        client = GoogleMapsClient(api_key="test_key")
        assert client.api_key == "test_key"
        assert client.base_url == "https://maps.googleapis.com/maps/api"

    def test_mock_maps_client_creation(self):
        """Test creating MockMapsClient"""
        client = MockMapsClient()
        assert client.api_key is None

    @pytest.mark.asyncio
    async def test_mock_maps_client_get_directions(self):
        """Test MockMapsClient get_directions"""
        client = MockMapsClient()

        origin = Location(40.7128, -74.0060)
        destination = Location(40.7589, -73.9851)

        response = await client.get_directions(origin, destination)

        assert response is not None
        assert response["status"] == "OK"
        assert "routes" in response
        assert len(response["routes"]) > 0

        route = response["routes"][0]
        assert "legs" in route
        assert len(route["legs"]) > 0

        leg = route["legs"][0]
        assert "distance" in leg
        assert "duration" in leg
        assert "start_address" in leg
        assert "end_address" in leg

    @pytest.mark.asyncio
    async def test_mock_maps_client_get_distance_matrix(self):
        """Test MockMapsClient get_distance_matrix"""
        client = MockMapsClient()

        origins = [Location(40.7128, -74.0060), Location(40.7589, -73.9851)]
        destinations = [Location(40.7505, -73.9934)]

        response = await client.get_distance_matrix(origins, destinations)

        assert response is not None
        assert response["status"] == "OK"
        assert "rows" in response
        assert len(response["rows"]) == 2  # Two origins

        for row in response["rows"]:
            assert "elements" in row
            assert len(row["elements"]) == 1  # One destination


@pytest.mark.asyncio
class TestRoutingCostAgent:
    """Test Routing & Cost Agent functionality"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = RoutingCostAgent()

    def test_agent_initialization(self):
        """Test agent initialization"""
        assert self.agent.name == "routing-cost-agent"
        assert self.agent.config.type.name == "ROUTING_COST"
        assert "route_calculation" in self.agent.capabilities
        assert "cost_optimization" in self.agent.capabilities
        assert not self.agent.running

        # Check registered handlers
        expected_handlers = [
            "calculate_route", "optimize_multi_stop", "get_cost_breakdown",
            "compare_routes", "get_traffic_conditions", "find_nearest_stores",
            "estimate_travel_time", "metrics", "status"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_cache_key_generation(self):
        """Test cache key generation"""
        locations = [Location(40.7128, -74.0060), Location(40.7589, -73.9851)]
        key = self.agent._get_cache_key(locations, RouteOptimization.FASTEST,
                                      TransportationMode.DRIVING,
                                      departure_time="now")

        assert isinstance(key, str)
        assert "40.7128" in key
        assert "FASTEST" in key
        assert "DRIVING" in key

    def test_cache_validation(self):
        """Test cache validation"""
        # Empty cache should not be valid
        assert not self.agent._is_cache_valid("nonexistent_key", 300)

        # Add cache entry
        import time
        current_time = time.time()
        route = Route(total_distance=1000, total_duration=600)
        self.agent.cache["test_key"] = (route, current_time)

        # Should be valid
        assert self.agent._is_cache_valid("test_key", 300)

        # Should not be valid with old timestamp
        old_time = current_time - 400  # 400 seconds ago
        self.agent.cache["old_key"] = (route, old_time)
        assert not self.agent._is_cache_valid("old_key", 300)

    def test_cache_operations(self):
        """Test cache operations"""
        route = Route(total_distance=1000, total_duration=600)
        cache_key = "test_route"
        self.agent._cache_route(cache_key, route)

        # Retrieve from cache
        cached_route = self.agent._get_cached_route(cache_key)
        assert cached_route == route

        # Test non-existent key
        assert self.agent._get_cached_route("nonexistent") is None

    def test_cost_calculation(self):
        """Test cost calculation"""
        route = Route(
            total_distance=10000,  # 10 km
            total_duration=900     # 15 minutes
        )

        cost_factors = CostFactors(
            fuel_cost_per_liter=1.50,
            fuel_efficiency=10.0,  # 10 km per liter
            time_value_per_hour=25.0
        )

        cost = self.agent._calculate_route_cost(route, cost_factors)

        # Expected calculations:
        # Distance: 10 km
        # Fuel needed: 1 liter (10 km / 10 km/L)
        # Fuel cost: $1.50
        # Time: 0.25 hours (15 minutes)
        # Time cost: $6.25
        # Total: ~$7.75 (plus other costs)

        assert cost.fuel_cost == 1.50
        assert cost.time_cost == 6.25
        assert cost.total_cost > 7.0

    def test_waypoint_optimization(self):
        """Test waypoint optimization"""
        waypoints = [
            StoreWaypoint("1", "Store 1", Location(0, 0)),
            StoreWaypoint("2", "Store 2", Location(1, 1)),
            StoreWaypoint("3", "Store 3", Location(2, 2)),
            StoreWaypoint("4", "Store 4", Location(0.5, 0.5))
        ]

        order = self.agent._optimize_waypoint_order(waypoints, RouteOptimization.BALANCED)

        assert len(order) == 4
        assert set(order) == {0, 1, 2, 3}  # All waypoints included
        assert order[0] == 0  # Should start with first waypoint

    @pytest.mark.asyncio
    async def test_agent_initialization_with_maps(self):
        """Test agent initialization with Maps client"""
        await self.agent.initialize()

        try:
            # Should have Maps client initialized
            assert hasattr(self.agent, 'maps_client')
            assert self.agent.maps_client is not None

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_calculate_route(self):
        """Test route calculation"""
        await self.agent.initialize()

        try:
            waypoints = [
                StoreWaypoint(
                    store_id="walmart",
                    store_name="Walmart",
                    location=Location(40.7128, -74.0060, address="NYC")
                ),
                StoreWaypoint(
                    store_id="target",
                    store_name="Target",
                    location=Location(40.7589, -73.9851, address="Manhattan")
                )
            ]

            request = RouteRequest(
                waypoints=waypoints,
                origin=Location(40.7282, -73.7949, address="Queens"),
                optimization=RouteOptimization.BALANCED
            )

            route = await self.agent.calculate_route(request)

            assert route is not None
            assert isinstance(route, Route)
            assert route.total_distance > 0
            assert route.total_duration > 0

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_optimize_multi_stop_route(self):
        """Test multi-stop route optimization"""
        await self.agent.initialize()

        try:
            waypoints = [
                StoreWaypoint(
                    store_id="store1",
                    store_name="Store 1",
                    location=Location(40.7128, -74.0060),
                    products_to_purchase=["milk"],
                    estimated_shopping_time=600
                ),
                StoreWaypoint(
                    store_id="store2",
                    store_name="Store 2",
                    location=Location(40.7589, -73.9851),
                    products_to_purchase=["bread", "eggs"],
                    estimated_shopping_time=900
                )
            ]

            request = RouteRequest(
                waypoints=waypoints,
                origin=Location(40.7282, -73.7949),
                optimization=RouteOptimization.BALANCED
            )

            optimized_route = await self.agent.optimize_multi_stop_route(request)

            assert optimized_route is not None
            assert isinstance(optimized_route, OptimizedRoute)
            assert optimized_route.total_stops == 2
            assert optimized_route.total_products == 3  # milk + bread + eggs
            assert optimized_route.total_cost.total_cost > 0
            assert optimized_route.estimated_total_time > 0
            assert 0.0 <= optimized_route.optimization_score <= 1.0

        finally:
            await self.agent.shutdown()


@pytest.mark.asyncio
class TestMCPIntegration:
    """Test MCP framework integration"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = RoutingCostAgent()

    @pytest.mark.asyncio
    async def test_calculate_route_handler(self):
        """Test the calculate_route message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="calculate_route",
                params={
                    "waypoints": [
                        {
                            "store_id": "walmart",
                            "store_name": "Walmart",
                            "location": {"lat": 40.7128, "lng": -74.0060},
                            "products": ["milk"],
                            "shopping_time": 900
                        },
                        {
                            "store_id": "target",
                            "store_name": "Target",
                            "location": {"lat": 40.7589, "lng": -73.9851},
                            "products": ["bread"],
                            "shopping_time": 600
                        }
                    ],
                    "origin": {"lat": 40.7282, "lng": -73.7949}
                },
                source_agent="test-client",
                target_agent="routing-cost-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "route" in response.result
            assert "cost_breakdown" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_cost_breakdown_handler(self):
        """Test the get_cost_breakdown message handler"""
        message = MCPProtocol.create_request(
            method="get_cost_breakdown",
            params={
                "distance": 10000,
                "duration": 900,
                "cost_factors": {
                    "fuel_cost_per_liter": 1.50,
                    "time_value_per_hour": 25.0
                }
            },
            source_agent="test-client",
            target_agent="routing-cost-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "cost_breakdown" in response.result
        assert "total_cost" in response.result["cost_breakdown"]

    @pytest.mark.asyncio
    async def test_compare_routes_handler(self):
        """Test the compare_routes message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="compare_routes",
                params={
                    "waypoints": [
                        {
                            "store_id": "store1",
                            "store_name": "Store 1",
                            "location": {"lat": 40.7128, "lng": -74.0060}
                        },
                        {
                            "store_id": "store2",
                            "store_name": "Store 2",
                            "location": {"lat": 40.7589, "lng": -73.9851}
                        }
                    ],
                    "origin": {"lat": 40.7282, "lng": -73.7949}
                },
                source_agent="test-client",
                target_agent="routing-cost-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "route_comparison" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_get_traffic_conditions_handler(self):
        """Test the get_traffic_conditions message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="get_traffic_conditions",
                params={
                    "origin": {"lat": 40.7128, "lng": -74.0060},
                    "destination": {"lat": 40.7589, "lng": -73.9851},
                    "departure_time": "2024-01-01T08:00:00Z"
                },
                source_agent="test-client",
                target_agent="routing-cost-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "traffic_condition" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_find_nearest_stores_handler(self):
        """Test the find_nearest_stores message handler"""
        message = MCPProtocol.create_request(
            method="find_nearest_stores",
            params={
                "origin": {"lat": 40.7282, "lng": -73.7949},
                "store_locations": [
                    {"store_id": "store1", "store_name": "Store 1", "location": {"lat": 40.7128, "lng": -74.0060}},
                    {"store_id": "store2", "store_name": "Store 2", "location": {"lat": 40.7589, "lng": -73.9851}},
                    {"store_id": "store3", "store_name": "Store 3", "location": {"lat": 40.7505, "lng": -73.9934}}
                ],
                "max_results": 2
            },
            source_agent="test-client",
            target_agent="routing-cost-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.RESPONSE
        assert response.result is not None
        assert "nearest_stores" in response.result
        assert len(response.result["nearest_stores"]) <= 2

    @pytest.mark.asyncio
    async def test_estimate_travel_time_handler(self):
        """Test the estimate_travel_time message handler"""
        await self.agent.initialize()

        try:
            message = MCPProtocol.create_request(
                method="estimate_travel_time",
                params={
                    "origin": {"lat": 40.7128, "lng": -74.0060},
                    "destination": {"lat": 40.7589, "lng": -73.9851},
                    "transportation_mode": "driving",
                    "departure_time": "2024-01-01T12:00:00Z"
                },
                source_agent="test-client",
                target_agent="routing-cost-agent"
            )

            response = await self.agent.handle_message(message)

            assert response is not None
            assert response.type == MessageType.RESPONSE
            assert response.result is not None
            assert "estimated_duration_seconds" in response.result

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_error_handling(self):
        """Test error handling in message processing"""
        message = MCPProtocol.create_request(
            method="calculate_route",
            params={},  # Missing required waypoints
            source_agent="test-client",
            target_agent="routing-cost-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS

    @pytest.mark.asyncio
    async def test_missing_parameters(self):
        """Test handling of missing required parameters"""
        message = MCPProtocol.create_request(
            method="get_traffic_conditions",
            params={},  # Missing required origin and destination
            source_agent="test-client",
            target_agent="routing-cost-agent"
        )

        response = await self.agent.handle_message(message)

        assert response is not None
        assert response.type == MessageType.ERROR
        assert response.error["code"] == ErrorCode.INVALID_PARAMS


class TestAgentConfiguration:
    """Test agent configuration and setup"""

    def test_agent_config_creation(self):
        """Test creating agent configuration"""
        from .config import RoutingCostConfig, MapsProvider

        config = RoutingCostConfig()

        assert config.agent_name == "routing-cost-agent"
        assert config.maps_api.provider == MapsProvider.MOCK_PROVIDER
        assert config.caching.enabled is True
        assert config.performance.max_concurrent_requests == 10

    def test_agent_config_validation(self):
        """Test configuration validation"""
        from .config import validate_config, RoutingCostConfig

        config = RoutingCostConfig()
        issues = validate_config(config)

        # Default config should have no issues
        assert len(issues) == 0

        # Test invalid config
        invalid_config = RoutingCostConfig()
        invalid_config.performance.max_concurrent_requests = -1  # Invalid value
        issues = validate_config(invalid_config)

        assert len(issues) > 0
        assert any("max_concurrent_requests" in issue for issue in issues)


class TestPerformance:
    """Test performance and scalability"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = RoutingCostAgent()

    def test_distance_calculation_performance(self):
        """Test distance calculation performance"""
        import time

        locations = [
            Location(40.7128, -74.0060),  # NYC
            Location(34.0522, -118.2437), # LA
            Location(41.8781, -87.6298),  # Chicago
            Location(29.7604, -95.3698),  # Houston
            Location(33.4484, -112.0740)  # Phoenix
        ]

        iterations = 1000
        start_time = time.time()

        for _ in range(iterations):
            for i in range(len(locations)):
                for j in range(i + 1, len(locations)):
                    distance = locations[i].distance_to(locations[j])
                    assert distance > 0

        end_time = time.time()
        avg_time = (end_time - start_time) / (iterations * 10)  # 10 distance calculations per iteration

        assert avg_time < 0.0001  # Should be very fast

    def test_cost_calculation_performance(self):
        """Test cost calculation performance"""
        import time

        cost_factors = CostFactors()
        routes = []

        # Create test routes
        for i in range(100):
            route = Route(
                total_distance=i * 1000,  # 0 to 99 km
                total_duration=i * 60     # 0 to 99 minutes
            )
            routes.append(route)

        iterations = 100
        start_time = time.time()

        for _ in range(iterations):
            for route in routes:
                cost = self.agent._calculate_route_cost(route, cost_factors)
                assert cost.total_cost >= 0

        end_time = time.time()
        avg_time = (end_time - start_time) / (iterations * len(routes))

        assert avg_time < 0.001  # Should be fast


class TestEdgeCases:
    """Test edge cases and error conditions"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = RoutingCostAgent()

    def test_empty_waypoints(self):
        """Test handling empty waypoints"""
        request = RouteRequest(waypoints=[], origin=Location(0, 0))
        assert len(request.waypoints) == 0

    def test_single_waypoint(self):
        """Test handling single waypoint"""
        waypoints = [StoreWaypoint("test", "Test Store", Location(0, 0))]
        order = self.agent._optimize_waypoint_order(waypoints, RouteOptimization.BALANCED)

        assert order == [0]

    def test_identical_locations(self):
        """Test handling identical locations"""
        loc1 = Location(40.7128, -74.0060)
        loc2 = Location(40.7128, -74.0060)

        distance = loc1.distance_to(loc2)
        assert distance == 0

    def test_zero_distance_route(self):
        """Test handling zero distance routes"""
        route = Route(total_distance=0, total_duration=0)
        cost_factors = CostFactors()

        cost = self.agent._calculate_route_cost(route, cost_factors)

        assert cost.fuel_cost == 0
        assert cost.time_cost == 0
        assert cost.total_cost == 7.0  # Insurance cost

    def test_extreme_coordinates(self):
        """Test handling extreme coordinate values"""
        # North Pole
        north_pole = Location(90, 0)
        assert north_pole.latitude == 90

        # South Pole
        south_pole = Location(-90, 0)
        assert south_pole.latitude == -90

        # International Date Line
        date_line = Location(0, 180)
        assert date_line.longitude == 180

        # Prime Meridian
        prime_meridian = Location(0, 0)
        assert prime_meridian.longitude == 0

    def test_large_cost_values(self):
        """Test handling large cost values"""
        cost_factors = CostFactors(
            fuel_cost_per_liter=1000,  # Very expensive fuel
            time_value_per_hour=1000,  # Very expensive time
            toll_cost_per_km=100       # Very expensive tolls
        )

        route = Route(total_distance=1000, total_duration=3600)  # 1 km, 1 hour

        cost = self.agent._calculate_route_cost(route, cost_factors)

        assert cost.fuel_cost > 80  # Should be very expensive
        assert cost.time_cost == 1000  # 1 hour at $1000/hour
        assert cost.total_cost > 1000

    def test_unicode_store_names(self):
        """Test handling unicode store names"""
        waypoint = StoreWaypoint(
            store_id="test",
            store_name="Café & Bistro München",
            location=Location(48.1351, 11.5820)
        )

        assert "Café" in waypoint.store_name
        assert "München" in waypoint.store_name

    def test_special_characters_in_addresses(self):
        """Test handling special characters in addresses"""
        addresses = [
            "123 Main St., Apt. 4B",
            "456 Oak Ave. #200",
            "789 Pine Rd. (Near Mall)",
            "321 Elm St. - Back Entrance"
        ]

        for address in addresses:
            location = Location(40.7128, -74.0060, address=address)
            assert location.address == address


class TestLearningAndAdaptation:
    """Test learning and adaptation capabilities"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = RoutingCostAgent()

    def test_configuration_access(self):
        """Test configuration access"""
        assert hasattr(self.agent, 'config')
        assert self.agent.config.agent_name == "routing-cost-agent"

    def test_handler_registration(self):
        """Test that all handlers are registered"""
        expected_handlers = [
            "calculate_route", "optimize_multi_stop", "get_cost_breakdown",
            "compare_routes", "get_traffic_conditions", "find_nearest_stores",
            "estimate_travel_time"
        ]

        for handler in expected_handlers:
            assert handler in self.agent.message_handlers

    def test_cost_factors_serialization(self):
        """Test cost factors serialization"""
        cost_factors = CostFactors(fuel_cost_per_liter=1.50)

        # Should be serializable (for caching or storage)
        import json
        cost_dict = {
            "fuel_cost_per_liter": cost_factors.fuel_cost_per_liter,
            "fuel_efficiency": cost_factors.fuel_efficiency,
            "time_value_per_hour": cost_factors.time_value_per_hour
        }

        json_str = json.dumps(cost_dict)
        parsed_back = json.loads(json_str)

        assert parsed_back["fuel_cost_per_liter"] == 1.50


# Integration tests
@pytest.mark.asyncio
class TestEndToEnd:
    """End-to-end integration tests"""

    def setup_method(self):
        """Set up test fixtures"""
        self.agent = RoutingCostAgent()

    @pytest.mark.asyncio
    async def test_complete_routing_workflow(self):
        """Test complete routing workflow"""
        await self.agent.initialize()

        try:
            # Create sample shopping scenario
            waypoints = [
                StoreWaypoint(
                    store_id="walmart",
                    store_name="Walmart Supercenter",
                    location=Location(40.7128, -74.0060, address="NYC"),
                    products_to_purchase=["milk", "bread", "eggs"],
                    estimated_shopping_time=900,
                    parking_cost=2.0
                ),
                StoreWaypoint(
                    store_id="target",
                    store_name="Target",
                    location=Location(40.7589, -73.9851, address="Manhattan"),
                    products_to_purchase=["cheese", "bananas"],
                    estimated_shopping_time=600,
                    parking_cost=1.5
                ),
                StoreWaypoint(
                    store_id="whole_foods",
                    store_name="Whole Foods",
                    location=Location(40.7505, -73.9934, address="Union Square"),
                    products_to_purchase=["organic_broccoli", "grass_fed_beef"],
                    estimated_shopping_time=1200,
                    parking_cost=0.0  # No parking cost for Whole Foods
                )
            ]

            # Create route request
            request = RouteRequest(
                waypoints=waypoints,
                origin=Location(40.7282, -73.7949, address="Queens, NY"),
                optimization=RouteOptimization.BALANCED,
                transportation_mode=TransportationMode.DRIVING,
                avoid_tolls=False,
                departure_time="2024-01-01T14:00:00Z",  # 2 PM
                cost_factors=CostFactors(
                    fuel_cost_per_liter=1.60,  # Slightly higher fuel cost
                    time_value_per_hour=30.0,  # Higher time value
                    parking_cost_per_hour=3.0  # Higher parking cost
                )
            )

            # Calculate optimized route
            optimized_route = await self.agent.optimize_multi_stop_route(request)

            # Validate results
            assert optimized_route is not None
            assert isinstance(optimized_route, OptimizedRoute)
            assert optimized_route.total_stops == 3
            assert optimized_route.total_products == 7  # milk + bread + eggs + cheese + bananas + broccoli + beef

            # Validate route
            route = optimized_route.route
            assert route.total_distance > 0
            assert route.total_duration > 0
            assert len(route.legs) > 0

            # Validate cost breakdown
            cost = optimized_route.total_cost
            assert cost.total_cost > 0
            assert cost.fuel_cost > 0
            assert cost.time_cost > 0

            # Validate optimization
            assert 0.0 <= optimized_route.optimization_score <= 1.0
            assert optimized_route.estimated_total_time > optimized_route.route.total_duration  # Includes shopping time

            # Check fuel calculation
            expected_fuel = (route.total_distance / 1000) / request.cost_factors.fuel_efficiency
            assert abs(optimized_route.fuel_needed - expected_fuel) < 0.1

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_multi_optimization_strategy_comparison(self):
        """Test comparing different optimization strategies"""
        await self.agent.initialize()

        try:
            waypoints = [
                StoreWaypoint("s1", "Store 1", Location(0, 0), products_to_purchase=["item1"]),
                StoreWaypoint("s2", "Store 2", Location(1, 1), products_to_purchase=["item2"]),
                StoreWaypoint("s3", "Store 3", Location(2, 2), products_to_purchase=["item3"])
            ]

            strategies = [
                RouteOptimization.FASTEST,
                RouteOptimization.ECONOMICAL,
                RouteOptimization.BALANCED
            ]

            results = {}
            for strategy in strategies:
                request = RouteRequest(
                    waypoints=waypoints,
                    origin=Location(-1, -1),
                    optimization=strategy
                )

                optimized_route = await self.agent.optimize_multi_stop_route(request)

                if optimized_route:
                    results[strategy.value] = {
                        "distance": optimized_route.estimated_total_distance,
                        "duration": optimized_route.estimated_total_time,
                        "cost": optimized_route.total_cost.total_cost,
                        "score": optimized_route.optimization_score
                    }

            # Should have results for all strategies
            assert len(results) == len(strategies)

            # Different strategies should produce different results
            if len(results) > 1:
                strategies_list = list(results.keys())
                first_strategy = results[strategies_list[0]]
                second_strategy = results[strategies_list[1]]

                # At least one metric should be different
                assert (
                    first_strategy["distance"] != second_strategy["distance"] or
                    first_strategy["duration"] != second_strategy["duration"] or
                    first_strategy["cost"] != second_strategy["cost"]
                )

        finally:
            await self.agent.shutdown()

    @pytest.mark.asyncio
    async def test_cache_effectiveness(self):
        """Test cache effectiveness in repeated requests"""
        await self.agent.initialize()

        try:
            waypoints = [
                StoreWaypoint("test", "Test Store", Location(40.7128, -74.0060))
            ]

            request = RouteRequest(
                waypoints=waypoints,
                origin=Location(40.7282, -73.7949),
                optimization=RouteOptimization.BALANCED
            )

            # First request (should cache)
            start_time = asyncio.get_event_loop().time()
            route1 = await self.agent.calculate_route(request)
            first_time = asyncio.get_event_loop().time() - start_time

            # Second request (should use cache)
            start_time = asyncio.get_event_loop().time()
            route2 = await self.agent.calculate_route(request)
            second_time = asyncio.get_event_loop().time() - start_time

            # Results should be identical
            assert route1.total_distance == route2.total_distance
            assert route1.total_duration == route2.total_duration

            # Second request should be faster (though with mock API, difference may be minimal)
            assert second_time <= first_time * 1.5

        finally:
            await self.agent.shutdown()


# Demo and usage examples
async def demo_routing_cost_agent():
    """Comprehensive demo of Routing & Cost Agent capabilities"""
    print("=== Routing & Cost Agent Comprehensive Demo ===")

    agent = RoutingCostAgent()
    await agent.initialize()

    try:
        # Demo 1: Simple route calculation
        print("\n--- Demo 1: Simple Route Calculation ---")

        waypoints = [
            StoreWaypoint(
                store_id="walmart",
                store_name="Walmart",
                location=Location(40.7128, -74.0060, address="NYC"),
                products_to_purchase=["milk", "bread"],
                estimated_shopping_time=900
            ),
            StoreWaypoint(
                store_id="target",
                store_name="Target",
                location=Location(40.7589, -73.9851, address="Manhattan"),
                products_to_purchase=["eggs", "cheese"],
                estimated_shopping_time=600
            )
        ]

        request = RouteRequest(
            waypoints=waypoints,
            origin=Location(40.7282, -73.7949, address="Queens"),
            optimization=RouteOptimization.BALANCED
        )

        optimized_route = await agent.optimize_multi_stop_route(request)

        if optimized_route:
            print(f"Route optimized for {optimized_route.total_stops} stops")
            print(f"Total distance: {optimized_route.estimated_total_distance / 1000:.1f} km")
            print(f"Total time: {optimized_route.estimated_total_time / 60:.0f} minutes")
            print(f"Fuel needed: {optimized_route.fuel_needed:.1f} liters")
            print(f"Total cost: ${optimized_route.total_cost.total_cost:.2f}")
            print(f"Optimization score: {optimized_route.optimization_score:.2f}")
        else:
            print("Failed to calculate route")

        # Demo 2: Cost breakdown analysis
        print("\n--- Demo 2: Cost Breakdown Analysis ---")

        if optimized_route:
            cost = optimized_route.total_cost
            print("Detailed cost breakdown:")
            print(f"  Fuel: ${cost.fuel_cost:.2f}")
            print(f"  Time: ${cost.time_cost:.2f}")
            print(f"  Tolls: ${cost.toll_cost:.2f}")
            print(f"  Parking: ${cost.parking_cost:.2f}")
            print(f"  Depreciation: ${cost.depreciation_cost:.2f}")
            print(f"  Maintenance: ${cost.maintenance_cost:.2f}")
            print(f"  Insurance: ${cost.insurance_cost:.2f}")
            print(f"  Total: ${cost.total_cost:.2f}")

        # Demo 3: Optimization strategy comparison
        print("\n--- Demo 3: Optimization Strategy Comparison ---")

        strategies = [RouteOptimization.FASTEST, RouteOptimization.ECONOMICAL, RouteOptimization.BALANCED]

        for strategy in strategies:
            request.optimization = strategy
            route = await agent.optimize_multi_stop_route(request)

            if route:
                print(f"{strategy.value.upper()}:")
                print(f"  Distance: {route.estimated_total_distance / 1000:.1f} km")
                print(f"  Time: {route.estimated_total_time / 60:.0f} min")
                print(f"  Cost: ${route.total_cost.total_cost:.2f}")
                print(f"  Score: {route.optimization_score:.2f}")
            else:
                print(f"{strategy.value.upper()}: Failed to calculate")

        # Demo 4: Traffic-aware routing
        print("\n--- Demo 4: Traffic-Aware Routing ---")

        traffic_request = RouteRequest(
            waypoints=waypoints[:2],  # Just first two stores
            origin=Location(40.7282, -73.7949),
            optimization=RouteOptimization.TRAFFIC_AWARE,
            departure_time="2024-01-01T08:30:00Z"  # Morning rush hour
        )

        traffic_route = await agent.optimize_multi_stop_route(traffic_request)

        if traffic_route:
            duration_normal = traffic_route.route.total_duration / 60
            duration_traffic = (traffic_route.route.total_duration_in_traffic or traffic_route.route.total_duration) / 60

            print(f"Normal duration: {duration_normal:.0f} minutes")
            print(f"With traffic: {duration_traffic:.0f} minutes")
            print(f"Traffic delay: {duration_traffic - duration_normal:.0f} minutes")
            print(f"Additional cost: ${(duration_traffic - duration_normal) / 60 * 25:.2f}")  # $25/hour time value

        # Demo 5: Nearest store finder
        print("\n--- Demo 5: Finding Nearest Stores ---")

        user_location = Location(40.7282, -73.7949, address="Queens, NY")

        store_list = [
            {"store_id": "walmart_1", "store_name": "Walmart", "location": {"lat": 40.7128, "lng": -74.0060}},
            {"store_id": "target_1", "store_name": "Target", "location": {"lat": 40.7589, "lng": -73.9851}},
            {"store_id": "wf_1", "store_name": "Whole Foods", "location": {"lat": 40.7505, "lng": -73.9934}},
            {"store_id": "safeway_1", "store_name": "Safeway", "location": {"lat": 40.7282, "lng": -73.7949}}
        ]

        # Calculate distances
        stores_with_distance = []
        for store_data in store_list:
            location = Location.from_dict(store_data["location"])
            distance = user_location.distance_to(location)

            stores_with_distance.append({
                "store_id": store_data["store_id"],
                "store_name": store_data["store_name"],
                "distance_km": distance
            })

        # Sort and display
        stores_with_distance.sort(key=lambda x: x["distance_km"])

        print("Nearest stores:")
        for i, store in enumerate(stores_with_distance[:3], 1):
            print(f"{i}. {store['store_name']}: {store['distance_km']:.1f} km away")

    finally:
        await agent.shutdown()

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_routing_cost_agent())

    # Run tests if pytest is available
    try:
        import pytest
        print("\nRunning test suite...")
        pytest.main([__file__, "-v", "--tb=short"])
    except ImportError:
        print("\nSkipping automated tests (pytest not available)")
        print("Install with: pip install pytest pytest-asyncio")
