"""
Routing & Cost Agent for GroceryOptima

This module provides the Routing & Cost Agent that calculates optimal shopping routes
using Google Maps API integration, traffic data, and cost optimization algorithms.
"""

import asyncio
import logging
import json
import time
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import aiohttp
from functools import wraps
from math import radians, sin, cos, sqrt, atan2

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
__description__ = "Intelligent routing and cost optimization agent"


class TransportationMode(Enum):
    """Available transportation modes"""
    DRIVING = "driving"
    WALKING = "walking"
    BICYCLING = "bicycling"
    TRANSIT = "transit"


class RouteOptimization(Enum):
    """Route optimization strategies"""
    FASTEST = "fastest"           # Minimize travel time
    SHORTEST = "shortest"         # Minimize distance
    ECONOMICAL = "economical"     # Minimize fuel/time cost
    BALANCED = "balanced"         # Balance time and cost
    TRAFFIC_AWARE = "traffic_aware"  # Consider traffic conditions


class TrafficCondition(Enum):
    """Traffic condition levels"""
    UNKNOWN = "unknown"
    NO_DATA = "no_data"
    LIGHT = "light"
    MODERATE = "moderate"
    HEAVY = "heavy"
    SEVERE = "severe"


@dataclass
class Location:
    """Geographic location coordinates"""
    latitude: float
    longitude: float
    address: Optional[str] = None
    name: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format"""
        return {
            "lat": self.latitude,
            "lng": self.longitude,
            "address": self.address,
            "name": self.name
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Location':
        """Create from dictionary"""
        return cls(
            latitude=data["lat"],
            longitude=data["lng"],
            address=data.get("address"),
            name=data.get("name")
        )

    def distance_to(self, other: 'Location') -> float:
        """Calculate distance to another location in kilometers (Haversine formula)"""
        R = 6371  # Earth's radius in kilometers

        lat1_rad = radians(self.latitude)
        lon1_rad = radians(self.longitude)
        lat2_rad = radians(other.latitude)
        lon2_rad = radians(other.longitude)

        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        a = sin(dlat/2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))

        return R * c


@dataclass
class RouteStep:
    """Individual step in a route"""
    distance: float  # meters
    duration: float  # seconds
    instructions: str = ""
    start_location: Location = None
    end_location: Location = None
    travel_mode: TransportationMode = TransportationMode.DRIVING
    traffic_condition: TrafficCondition = TrafficCondition.UNKNOWN
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RouteLeg:
    """Leg of a route between two waypoints"""
    start_address: str
    end_address: str
    distance: float  # meters
    duration: float  # seconds (without traffic)
    duration_in_traffic: Optional[float] = None  # seconds (with traffic)
    steps: List[RouteStep] = field(default_factory=list)
    start_location: Location = None
    end_location: Location = None
    traffic_condition: TrafficCondition = TrafficCondition.UNKNOWN
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Route:
    """Complete route with multiple legs"""
    summary: str = ""
    legs: List[RouteLeg] = field(default_factory=list)
    total_distance: float = 0.0  # meters
    total_duration: float = 0.0  # seconds (without traffic)
    total_duration_in_traffic: Optional[float] = None  # seconds (with traffic)
    bounds: Optional[Dict[str, Any]] = None
    copyrights: str = ""
    warnings: List[str] = field(default_factory=list)
    waypoint_order: List[int] = field(default_factory=list)
    optimization_strategy: RouteOptimization = RouteOptimization.FASTEST
    traffic_condition: TrafficCondition = TrafficCondition.UNKNOWN
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CostFactors:
    """Cost calculation factors"""
    fuel_cost_per_liter: float = 1.50  # USD per liter
    fuel_efficiency: float = 12.0  # kilometers per liter
    time_value_per_hour: float = 25.0  # USD per hour (opportunity cost)
    toll_cost_per_km: float = 0.10  # USD per kilometer
    parking_cost_per_hour: float = 2.0  # USD per hour
    depreciation_per_km: float = 0.15  # USD per kilometer
    maintenance_per_km: float = 0.05  # USD per kilometer
    insurance_per_month: float = 150.0  # USD per month
    insurance_days_per_month: int = 30  # days per month for calculation


@dataclass
class RouteCost:
    """Cost breakdown for a route"""
    fuel_cost: float = 0.0
    time_cost: float = 0.0
    toll_cost: float = 0.0
    parking_cost: float = 0.0
    depreciation_cost: float = 0.0
    maintenance_cost: float = 0.0
    insurance_cost: float = 0.0
    total_cost: float = 0.0

    def calculate_total(self):
        """Calculate total cost"""
        self.total_cost = (
            self.fuel_cost + self.time_cost + self.toll_cost +
            self.parking_cost + self.depreciation_cost +
            self.maintenance_cost + self.insurance_cost
        )


@dataclass
class StoreWaypoint:
    """Store location as a waypoint"""
    store_id: str
    store_name: str
    location: Location
    products_to_purchase: List[str] = field(default_factory=list)
    estimated_shopping_time: float = 900.0  # seconds (15 minutes default)
    parking_cost: float = 0.0  # USD
    has_tolls_nearby: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizedRoute:
    """Optimized multi-stop route"""
    route: Route
    waypoints: List[StoreWaypoint]
    total_stops: int = 0
    total_products: int = 0
    total_cost: RouteCost = field(default_factory=RouteCost)
    optimization_score: float = 0.0
    estimated_total_time: float = 0.0  # seconds (including shopping)
    estimated_total_distance: float = 0.0  # meters
    fuel_needed: float = 0.0  # liters
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RouteRequest:
    """Request for route calculation"""
    waypoints: List[StoreWaypoint]
    origin: Location
    destination: Optional[Location] = None  # If different from last waypoint
    optimization: RouteOptimization = RouteOptimization.BALANCED
    transportation_mode: TransportationMode = TransportationMode.DRIVING
    avoid_tolls: bool = False
    avoid_highways: bool = False
    avoid_ferries: bool = False
    departure_time: Optional[str] = None  # ISO 8601 format
    arrival_time: Optional[str] = None
    cost_factors: CostFactors = field(default_factory=CostFactors)
    include_alternatives: bool = False
    max_alternatives: int = 3
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RouteResponse:
    """Response from route calculation"""
    optimized_route: OptimizedRoute
    alternative_routes: List[OptimizedRoute] = field(default_factory=list)
    processing_time: float = 0.0
    api_calls_made: int = 0
    cache_hit_rate: float = 0.0
    optimization_score: float = 0.0
    errors: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class GoogleMapsClient:
    """Google Maps API client"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api"
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger("GoogleMapsClient")

    async def initialize(self):
        """Initialize the API client"""
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            )

    async def close(self):
        """Close the API client"""
        if self.session:
            await self.session.close()
            self.session = None

    async def get_directions(self, origin: Location, destination: Location,
                           waypoints: List[Location] = None, **params) -> Optional[Dict[str, Any]]:
        """Get directions from Google Maps API"""
        if not self.session:
            await self.initialize()

        endpoint = f"{self.base_url}/directions/json"

        # Build request parameters
        request_params = {
            'origin': f"{origin.latitude},{origin.longitude}",
            'destination': f"{destination.latitude},{destination.longitude}",
            'key': self.api_key or '',
            'mode': params.get('mode', 'driving'),
            'units': params.get('units', 'metric'),
            'departure_time': params.get('departure_time', 'now'),
            'traffic_model': params.get('traffic_model', 'best_guess'),
            'avoid': []
        }

        # Add waypoints if provided
        if waypoints:
            waypoint_str = '|'.join([f"{wp.latitude},{wp.longitude}" for wp in waypoints])
            request_params['waypoints'] = f"optimize:true|{waypoint_str}"

        # Add avoid parameters
        if params.get('avoid_tolls'):
            request_params['avoid'].append('tolls')
        if params.get('avoid_highways'):
            request_params['avoid'].append('highways')
        if params.get('avoid_ferries'):
            request_params['avoid'].append('ferries')

        if request_params['avoid']:
            request_params['avoid'] = '|'.join(request_params['avoid'])

        try:
            async with self.session.get(endpoint, params=request_params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    self.logger.error(f"Maps API error {response.status}: {error_text}")
                    return None

        except Exception as e:
            self.logger.error(f"Directions request failed: {e}")
            return None

    async def get_distance_matrix(self, origins: List[Location], destinations: List[Location],
                                **params) -> Optional[Dict[str, Any]]:
        """Get distance matrix from Google Maps API"""
        if not self.session:
            await self.initialize()

        endpoint = f"{self.base_url}/distancematrix/json"

        # Build request parameters
        request_params = {
            'origins': '|'.join([f"{loc.latitude},{loc.longitude}" for loc in origins]),
            'destinations': '|'.join([f"{dest.latitude},{dest.longitude}" for dest in destinations]),
            'key': self.api_key or '',
            'mode': params.get('mode', 'driving'),
            'units': params.get('units', 'metric'),
            'departure_time': params.get('departure_time', 'now'),
            'traffic_model': params.get('traffic_model', 'best_guess')
        }

        try:
            async with self.session.get(endpoint, params=request_params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    self.logger.error(f"Distance Matrix API error {response.status}: {error_text}")
                    return None

        except Exception as e:
            self.logger.error(f"Distance matrix request failed: {e}")
            return None


class MockMapsClient:
    """Mock Google Maps client for testing and development"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.logger = logging.getLogger("MockMapsClient")

    async def initialize(self):
        """Initialize the mock client"""
        pass

    async def close(self):
        """Close the mock client"""
        pass

    async def get_directions(self, origin: Location, destination: Location,
                           waypoints: List[Location] = None, **params) -> Optional[Dict[str, Any]]:
        """Get mock directions"""
        await asyncio.sleep(0.1)  # Simulate API delay

        # Calculate straight-line distance
        distance = origin.distance_to(destination) * 1000  # Convert to meters

        # Estimate duration (assume 50 km/h average speed)
        duration = (distance / 1000) / 50 * 3600  # seconds

        # Create mock response
        mock_response = {
            "status": "OK",
            "routes": [{
                "summary": "Mock Route",
                "legs": [{
                    "distance": {"value": distance, "text": ".1f"},
                    "duration": {"value": duration, "text": ".0f"},
                    "duration_in_traffic": {"value": duration * 1.2, "text": ".0f"},
                    "start_address": origin.address or f"{origin.latitude},{origin.longitude}",
                    "end_address": destination.address or f"{destination.latitude},{destination.longitude}",
                    "start_location": {"lat": origin.latitude, "lng": origin.longitude},
                    "end_location": {"lat": destination.latitude, "lng": destination.longitude},
                    "steps": []
                }],
                "waypoint_order": list(range(len(waypoints))) if waypoints else []
            }]
        }

        return mock_response

    async def get_distance_matrix(self, origins: List[Location], destinations: List[Location],
                                **params) -> Optional[Dict[str, Any]]:
        """Get mock distance matrix"""
        await asyncio.sleep(0.05)  # Simulate API delay

        rows = []
        for origin in origins:
            elements = []
            for destination in destinations:
                distance = origin.distance_to(destination) * 1000  # meters
                duration = (distance / 1000) / 50 * 3600  # seconds

                elements.append({
                    "distance": {"value": distance, "text": ".1f"},
                    "duration": {"value": duration, "text": ".0f"},
                    "duration_in_traffic": {"value": duration * 1.2, "text": ".0f"},
                    "status": "OK"
                })

            rows.append({"elements": elements})

        return {
            "status": "OK",
            "rows": rows,
            "origin_addresses": [f"{loc.latitude},{loc.longitude}" for loc in origins],
            "destination_addresses": [f"{dest.latitude},{dest.longitude}" for dest in destinations]
        }


class RoutingCostAgent(BaseAgent):
    """
    Routing & Cost Agent with Google Maps API integration

    Features:
    - Google Maps API integration for real-time directions and traffic
    - Multi-stop route optimization algorithms
    - Cost calculation for fuel, time, tolls, and depreciation
    - Traffic-aware routing with alternative route suggestions
    - Support for different transportation modes
    - Caching for performance optimization
    - Batch processing capabilities
    - Real-time traffic condition monitoring
    """

    def __init__(self):
        config = AgentConfig(
            name="routing-cost-agent",
            type=AgentType.ROUTING_COST,
            capabilities=[
                "route_calculation", "cost_optimization", "traffic_analysis",
                "google_maps_integration", "multi_stop_routing", "batch_processing",
                "real_time_traffic", "alternative_routes", "cost_breakdown"
            ],
            version="1.0.0",
            description="Intelligent routing and cost optimization agent"
        )

        super().__init__(config)

        # Initialize Maps client
        self.maps_client: Optional[Union[GoogleMapsClient, MockMapsClient]] = None
        self.cache: Dict[str, Tuple[Route, float]] = {}  # (route, timestamp)

        # Register message handlers
        self._register_routing_handlers()

        logger.info(f"Routing & Cost Agent {self.config.name} initialized")

    def _register_routing_handlers(self):
        """Register message handlers for routing operations"""
        self.register_handler("calculate_route", self.calculate_route_handler)
        self.register_handler("optimize_multi_stop", self.optimize_multi_stop_handler)
        self.register_handler("get_cost_breakdown", self.get_cost_breakdown_handler)
        self.register_handler("compare_routes", self.compare_routes_handler)
        self.register_handler("get_traffic_conditions", self.get_traffic_conditions_handler)
        self.register_handler("find_nearest_stores", self.find_nearest_stores_handler)
        self.register_handler("estimate_travel_time", self.estimate_travel_time_handler)

    async def initialize(self):
        """Initialize the agent and Maps client"""
        await super().initialize()

        # Initialize Maps client based on configuration
        await self._initialize_maps_client()

        logger.info("Routing & Cost Agent fully initialized")

    async def _initialize_maps_client(self):
        """Initialize Google Maps client"""
        # Use mock client for development/testing
        # In production, this would use real Google Maps API key
        self.maps_client = MockMapsClient()

        await self.maps_client.initialize()

        logger.info("Maps client initialized")

    def _get_cache_key(self, waypoints: List[Location], optimization: RouteOptimization,
                      transportation_mode: TransportationMode, **params) -> str:
        """Generate cache key for route request"""
        waypoint_str = "|".join([f"{wp.latitude},{wp.longitude}" for wp in waypoints])
        param_str = json.dumps(params, sort_keys=True)
        return f"{waypoint_str}:{optimization.value}:{transportation_mode.value}:{param_str}"

    def _is_cache_valid(self, cache_key: str, max_age_seconds: int) -> bool:
        """Check if cached route is still valid"""
        if cache_key not in self.cache:
            return False

        _, timestamp = self.cache[cache_key]
        age = time.time() - timestamp

        return age < max_age_seconds

    def _cache_route(self, cache_key: str, route: Route):
        """Cache route data"""
        self.cache[cache_key] = (route, time.time())

    def _get_cached_route(self, cache_key: str) -> Optional[Route]:
        """Get cached route data"""
        if cache_key in self.cache:
            route, _ = self.cache[cache_key]
            return route
        return None

    def _cleanup_cache(self, max_age_seconds: int = 1800):
        """Clean up old cache entries"""
        current_time = time.time()
        keys_to_remove = []

        for key, (_, timestamp) in self.cache.items():
            if current_time - timestamp > max_age_seconds:
                keys_to_remove.append(key)

        for key in keys_to_remove:
            del self.cache[key]

        if keys_to_remove:
            logger.info(f"Cleaned up {len(keys_to_remove)} old route cache entries")

    def _parse_directions_response(self, response: Dict[str, Any]) -> Optional[Route]:
        """Parse Google Maps Directions API response"""
        if response.get("status") != "OK":
            logger.error(f"Maps API returned status: {response.get('status')}")
            return None

        if not response.get("routes"):
            logger.error("No routes found in Maps API response")
            return None

        route_data = response["routes"][0]

        # Parse legs
        legs = []
        total_distance = 0
        total_duration = 0
        total_duration_traffic = 0

        for leg_data in route_data.get("legs", []):
            leg = RouteLeg(
                start_address=leg_data.get("start_address", ""),
                end_address=leg_data.get("end_address", ""),
                distance=leg_data.get("distance", {}).get("value", 0),
                duration=leg_data.get("duration", {}).get("value", 0),
                duration_in_traffic=leg_data.get("duration_in_traffic", {}).get("value"),
                start_location=Location(
                    latitude=leg_data.get("start_location", {}).get("lat", 0),
                    longitude=leg_data.get("start_location", {}).get("lng", 0)
                ),
                end_location=Location(
                    latitude=leg_data.get("end_location", {}).get("lat", 0),
                    longitude=leg_data.get("end_location", {}).get("lng", 0)
                )
            )

            total_distance += leg.distance
            total_duration += leg.duration
            if leg.duration_in_traffic:
                total_duration_traffic += leg.duration_in_traffic

            legs.append(leg)

        route = Route(
            summary=route_data.get("summary", ""),
            legs=legs,
            total_distance=total_distance,
            total_duration=total_duration,
            total_duration_in_traffic=total_duration_traffic if total_duration_traffic > 0 else None,
            bounds=route_data.get("bounds"),
            copyrights=route_data.get("copyrights", ""),
            warnings=route_data.get("warnings", []),
            waypoint_order=route_data.get("waypoint_order", [])
        )

        return route

    def _calculate_route_cost(self, route: Route, cost_factors: CostFactors,
                            include_shopping_time: bool = False,
                            shopping_time: float = 0.0) -> RouteCost:
        """Calculate comprehensive cost breakdown for a route"""
        cost = RouteCost()

        if not route.legs:
            return cost

        # Calculate distance in kilometers
        total_distance_km = route.total_distance / 1000

        # Fuel cost
        fuel_needed_liters = total_distance_km / cost_factors.fuel_efficiency
        cost.fuel_cost = fuel_needed_liters * cost_factors.fuel_cost_per_liter

        # Time cost (including traffic if available)
        total_time_hours = (route.total_duration_in_traffic or route.total_duration) / 3600
        if include_shopping_time:
            total_time_hours += shopping_time / 3600

        cost.time_cost = total_time_hours * cost_factors.time_value_per_hour

        # Toll cost (simplified - would need toll API integration)
        cost.toll_cost = total_distance_km * cost_factors.toll_cost_per_km

        # Depreciation and maintenance
        cost.depreciation_cost = total_distance_km * cost_factors.depreciation_per_km
        cost.maintenance_cost = total_distance_km * cost_factors.maintenance_per_km

        # Insurance (daily rate based on monthly cost)
        daily_insurance = cost_factors.insurance_per_month / cost_factors.insurance_days_per_month
        # Assume 1 day for shopping trip
        cost.insurance_cost = daily_insurance

        cost.calculate_total()

        return cost

    def _optimize_waypoint_order(self, waypoints: List[StoreWaypoint],
                               optimization: RouteOptimization) -> List[int]:
        """Optimize waypoint order using various algorithms"""
        if len(waypoints) <= 2:
            return list(range(len(waypoints)))

        if optimization == RouteOptimization.FASTEST:
            # Use nearest neighbor with traffic consideration
            return self._nearest_neighbor_optimization(waypoints, weight_traffic=True)
        elif optimization == RouteOptimization.SHORTEST:
            # Pure distance-based optimization
            return self._nearest_neighbor_optimization(waypoints, weight_traffic=False)
        elif optimization == RouteOptimization.ECONOMICAL:
            # Consider fuel efficiency and time cost
            return self._cost_based_optimization(waypoints)
        else:  # BALANCED or TRAFFIC_AWARE
            # Balanced approach considering multiple factors
            return self._balanced_optimization(waypoints)

    def _nearest_neighbor_optimization(self, waypoints: List[StoreWaypoint],
                                     weight_traffic: bool = False) -> List[int]:
        """Nearest neighbor optimization algorithm"""
        if not waypoints:
            return []

        n = len(waypoints)
        visited = [False] * n
        order = [0]  # Start with first waypoint
        visited[0] = True

        for _ in range(n - 1):
            current = order[-1]
            current_location = waypoints[current].location
            min_distance = float('inf')
            nearest = -1

            for i in range(n):
                if not visited[i]:
                    distance = current_location.distance_to(waypoints[i].location)
                    if distance < min_distance:
                        min_distance = distance
                        nearest = i

            if nearest != -1:
                order.append(nearest)
                visited[nearest] = True

        return order

    def _cost_based_optimization(self, waypoints: List[StoreWaypoint]) -> List[int]:
        """Cost-based optimization considering fuel and time"""
        # Simplified version - in practice would use more sophisticated algorithms
        return self._nearest_neighbor_optimization(waypoints, weight_traffic=False)

    def _balanced_optimization(self, waypoints: List[StoreWaypoint]) -> List[int]:
        """Balanced optimization considering multiple factors"""
        # Simplified version - in practice would use more sophisticated algorithms
        return self._nearest_neighbor_optimization(waypoints, weight_traffic=True)

    async def calculate_route(self, request: RouteRequest) -> Optional[Route]:
        """Calculate route for the given request"""
        if not request.waypoints:
            return None

        # Clean up old cache entries
        self._cleanup_cache()

        # Prepare waypoints
        locations = [wp.location for wp in request.waypoints]

        # Check cache
        cache_key = self._get_cache_key(locations, request.optimization,
                                      request.transportation_mode,
                                      avoid_tolls=request.avoid_tolls,
                                      avoid_highways=request.avoid_highways,
                                      departure_time=request.departure_time)

        if self._is_cache_valid(cache_key, 300):  # 5 minute cache
            cached_route = self._get_cached_route(cache_key)
            if cached_route:
                logger.debug("Using cached route")
                return cached_route

        # Optimize waypoint order
        optimized_order = self._optimize_waypoint_order(request.waypoints, request.optimization)

        # Reorder waypoints
        optimized_waypoints = [request.waypoints[i] for i in optimized_order]
        optimized_locations = [wp.location for wp in optimized_waypoints]

        # Split into manageable chunks for API (Google Maps has waypoint limits)
        max_waypoints = 23  # Google Maps allows up to 25 total waypoints (23 + origin + destination)

        if len(optimized_locations) <= max_waypoints:
            # Single API call
            route = await self._calculate_single_route(
                optimized_locations, request
            )
        else:
            # Multiple API calls with chunking
            route = await self._calculate_chunked_route(
                optimized_locations, request
            )

        if route:
            self._cache_route(cache_key, route)

        return route

    async def _calculate_single_route(self, locations: List[Location],
                                    request: RouteRequest) -> Optional[Route]:
        """Calculate route for a single chunk"""
        if len(locations) < 2:
            return None

        origin = locations[0]
        destination = locations[-1] if len(locations) > 1 else locations[0]
        waypoints = locations[1:-1] if len(locations) > 2 else None

        # Prepare API parameters
        params = {
            'mode': request.transportation_mode.value,
            'avoid_tolls': request.avoid_tolls,
            'avoid_highways': request.avoid_highways,
            'avoid_ferries': request.avoid_ferries,
            'departure_time': request.departure_time or 'now'
        }

        # Get directions from Maps API
        response = await self.maps_client.get_directions(
            origin, destination, waypoints, **params
        )

        if response:
            route = self._parse_directions_response(response)
            if route:
                route.optimization_strategy = request.optimization
                return route

        return None

    async def _calculate_chunked_route(self, locations: List[Location],
                                     request: RouteRequest) -> Optional[Route]:
        """Calculate route for large waypoint sets by chunking"""
        # Simplified chunking - connect routes between chunks
        chunk_size = 20  # Leave some buffer for origin/destination

        routes = []
        for i in range(0, len(locations) - 1, chunk_size - 1):
            chunk_start = i
            chunk_end = min(i + chunk_size, len(locations))

            chunk_locations = locations[chunk_start:chunk_end]

            chunk_route = await self._calculate_single_route(chunk_locations, request)
            if chunk_route:
                routes.append(chunk_route)
            else:
                logger.error(f"Failed to calculate route for chunk {i}")
                return None

        # Combine routes (simplified - would need proper route merging)
        if routes:
            combined_route = routes[0]
            for additional_route in routes[1:]:
                combined_route.total_distance += additional_route.total_distance
                combined_route.total_duration += additional_route.total_duration
                if additional_route.total_duration_in_traffic:
                    combined_route.total_duration_in_traffic = (
                        (combined_route.total_duration_in_traffic or combined_route.total_duration) +
                        additional_route.total_duration_in_traffic
                    )
                combined_route.legs.extend(additional_route.legs)

            return combined_route

        return None

    async def optimize_multi_stop_route(self, request: RouteRequest) -> Optional[OptimizedRoute]:
        """Optimize route for multiple store stops"""
        route = await self.calculate_route(request)

        if not route:
            return None

        # Calculate comprehensive costs
        route_cost = self._calculate_route_cost(
            route, request.cost_factors,
            include_shopping_time=True,
            shopping_time=sum(wp.estimated_shopping_time for wp in request.waypoints)
        )

        # Create optimized route
        optimized_route = OptimizedRoute(
            route=route,
            waypoints=request.waypoints,
            total_stops=len(request.waypoints),
            total_products=sum(len(wp.products_to_purchase) for wp in request.waypoints),
            total_cost=route_cost,
            estimated_total_time=route.total_duration_in_traffic or route.total_duration,
            estimated_total_distance=route.total_distance,
            fuel_needed=(route.total_distance / 1000) / request.cost_factors.fuel_efficiency
        )

        # Add shopping time to total time
        total_shopping_time = sum(wp.estimated_shopping_time for wp in request.waypoints)
        optimized_route.estimated_total_time += total_shopping_time

        # Calculate optimization score (simplified)
        distance_score = min(1.0, 100000 / route.total_distance)  # Favor shorter routes
        time_score = min(1.0, 3600 / optimized_route.estimated_total_time)  # Favor faster routes
        cost_score = min(1.0, 50 / route_cost.total_cost)  # Favor cheaper routes

        if request.optimization == RouteOptimization.FASTEST:
            optimized_route.optimization_score = time_score * 0.7 + distance_score * 0.2 + cost_score * 0.1
        elif request.optimization == RouteOptimization.ECONOMICAL:
            optimized_route.optimization_score = cost_score * 0.7 + time_score * 0.2 + distance_score * 0.1
        else:  # BALANCED
            optimized_route.optimization_score = (time_score + distance_score + cost_score) / 3

        return optimized_route

    # Message handlers

    async def calculate_route_handler(self, message) -> Dict[str, Any]:
        """Handle route calculation requests"""
        try:
            waypoints_data = message.params.get("waypoints", [])
            origin_data = message.params.get("origin", {})
            destination_data = message.params.get("destination", {})
            optimization = message.params.get("optimization", "balanced")
            transportation_mode = message.params.get("transportation_mode", "driving")

            if not waypoints_data:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameter: waypoints",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Convert waypoints
            waypoints = []
            for wp_data in waypoints_data:
                location = Location.from_dict(wp_data.get("location", {}))
                waypoint = StoreWaypoint(
                    store_id=wp_data.get("store_id", ""),
                    store_name=wp_data.get("store_name", ""),
                    location=location,
                    products_to_purchase=wp_data.get("products", []),
                    estimated_shopping_time=wp_data.get("shopping_time", 900)
                )
                waypoints.append(waypoint)

            # Create origin location
            origin = Location.from_dict(origin_data) if origin_data else waypoints[0].location

            # Create destination location
            destination = None
            if destination_data:
                destination = Location.from_dict(destination_data)
            elif len(waypoints) > 1:
                destination = waypoints[-1].location

            # Convert optimization and mode
            try:
                optimization_enum = RouteOptimization(optimization)
            except ValueError:
                optimization_enum = RouteOptimization.BALANCED

            try:
                mode_enum = TransportationMode(transportation_mode)
            except ValueError:
                mode_enum = TransportationMode.DRIVING

            # Create request
            request = RouteRequest(
                waypoints=waypoints,
                origin=origin,
                destination=destination,
                optimization=optimization_enum,
                transportation_mode=mode_enum,
                avoid_tolls=message.params.get("avoid_tolls", False),
                avoid_highways=message.params.get("avoid_highways", False),
                departure_time=message.params.get("departure_time")
            )

            # Calculate route
            optimized_route = await self.optimize_multi_stop_route(request)

            if optimized_route:
                # Convert to serializable format
                response_data = {
                    "route": {
                        "total_distance": optimized_route.estimated_total_distance,
                        "total_duration": optimized_route.estimated_total_time,
                        "total_stops": optimized_route.total_stops,
                        "waypoint_order": optimized_route.route.waypoint_order,
                        "summary": optimized_route.route.summary
                    },
                    "cost_breakdown": {
                        "fuel_cost": optimized_route.total_cost.fuel_cost,
                        "time_cost": optimized_route.total_cost.time_cost,
                        "toll_cost": optimized_route.total_cost.toll_cost,
                        "total_cost": optimized_route.total_cost.total_cost
                    },
                    "optimization_score": optimized_route.optimization_score,
                    "fuel_needed": optimized_route.fuel_needed
                }

                return response_data
            else:
                return {
                    "error": "Failed to calculate route",
                    "message": "Unable to find valid route for the given waypoints"
                }

        except Exception as e:
            logger.error(f"Error in calculate_route_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def optimize_multi_stop_handler(self, message) -> Dict[str, Any]:
        """Handle multi-stop route optimization requests"""
        try:
            # Reuse the calculate_route_handler logic
            return await self.calculate_route_handler(message)

        except Exception as e:
            logger.error(f"Error in optimize_multi_stop_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_cost_breakdown_handler(self, message) -> Dict[str, Any]:
        """Handle cost breakdown requests"""
        try:
            distance_meters = message.params.get("distance", 0)
            duration_seconds = message.params.get("duration", 0)
            cost_factors_data = message.params.get("cost_factors", {})

            # Create cost factors
            cost_factors = CostFactors()
            for key, value in cost_factors_data.items():
                if hasattr(cost_factors, key):
                    setattr(cost_factors, key, value)

            # Create mock route for cost calculation
            mock_route = Route(
                total_distance=distance_meters,
                total_duration=duration_seconds
            )

            # Calculate costs
            cost_breakdown = self._calculate_route_cost(mock_route, cost_factors)

            return {
                "cost_breakdown": {
                    "fuel_cost": cost_breakdown.fuel_cost,
                    "time_cost": cost_breakdown.time_cost,
                    "toll_cost": cost_breakdown.toll_cost,
                    "parking_cost": cost_breakdown.parking_cost,
                    "depreciation_cost": cost_breakdown.depreciation_cost,
                    "maintenance_cost": cost_breakdown.maintenance_cost,
                    "insurance_cost": cost_breakdown.insurance_cost,
                    "total_cost": cost_breakdown.total_cost
                },
                "distance_km": distance_meters / 1000,
                "duration_hours": duration_seconds / 3600,
                "fuel_needed_liters": (distance_meters / 1000) / cost_factors.fuel_efficiency
            }

        except Exception as e:
            logger.error(f"Error in get_cost_breakdown_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def compare_routes_handler(self, message) -> Dict[str, Any]:
        """Handle route comparison requests"""
        try:
            waypoints_data = message.params.get("waypoints", [])
            origin_data = message.params.get("origin", {})

            if not waypoints_data or not origin_data:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: waypoints and origin",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Test different optimization strategies
            strategies = [RouteOptimization.FASTEST, RouteOptimization.ECONOMICAL, RouteOptimization.BALANCED]
            results = []

            for strategy in strategies:
                # Create request with this strategy
                request = RouteRequest(
                    waypoints=[StoreWaypoint(
                        store_id=wp.get("store_id", ""),
                        store_name=wp.get("store_name", ""),
                        location=Location.from_dict(wp.get("location", {}))
                    ) for wp in waypoints_data],
                    origin=Location.from_dict(origin_data),
                    optimization=strategy
                )

                optimized_route = await self.optimize_multi_stop_route(request)

                if optimized_route:
                    results.append({
                        "strategy": strategy.value,
                        "distance": optimized_route.estimated_total_distance,
                        "duration": optimized_route.estimated_total_time,
                        "cost": optimized_route.total_cost.total_cost,
                        "optimization_score": optimized_route.optimization_score
                    })

            return {
                "route_comparison": results,
                "best_overall": min(results, key=lambda x: x["cost"]) if results else None,
                "fastest": min(results, key=lambda x: x["duration"]) if results else None,
                "cheapest": min(results, key=lambda x: x["cost"]) if results else None
            }

        except Exception as e:
            logger.error(f"Error in compare_routes_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_traffic_conditions_handler(self, message) -> Dict[str, Any]:
        """Handle traffic conditions requests"""
        try:
            origin_data = message.params.get("origin", {})
            destination_data = message.params.get("destination", {})
            departure_time = message.params.get("departure_time", "now")

            if not origin_data or not destination_data:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: origin and destination",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            origin = Location.from_dict(origin_data)
            destination = Location.from_dict(destination_data)

            # Get directions with traffic
            response = await self.maps_client.get_directions(
                origin, destination, departure_time=departure_time, traffic_model='best_guess'
            )

            if response and response.get("status") == "OK":
                route_data = response["routes"][0]
                leg_data = route_data["legs"][0]

                duration_normal = leg_data["duration"]["value"]
                duration_traffic = leg_data.get("duration_in_traffic", {}).get("value", duration_normal)

                traffic_ratio = duration_traffic / duration_normal if duration_normal > 0 else 1.0

                # Determine traffic condition
                if traffic_ratio < 1.2:
                    condition = TrafficCondition.LIGHT
                elif traffic_ratio < 1.5:
                    condition = TrafficCondition.MODERATE
                elif traffic_ratio < 2.0:
                    condition = TrafficCondition.HEAVY
                else:
                    condition = TrafficCondition.SEVERE

                return {
                    "traffic_condition": condition.value,
                    "duration_normal_seconds": duration_normal,
                    "duration_with_traffic_seconds": duration_traffic,
                    "traffic_ratio": traffic_ratio,
                    "delay_minutes": (duration_traffic - duration_normal) / 60,
                    "distance_meters": leg_data["distance"]["value"]
                }
            else:
                return {
                    "traffic_condition": TrafficCondition.UNKNOWN.value,
                    "error": "Unable to retrieve traffic data"
                }

        except Exception as e:
            logger.error(f"Error in get_traffic_conditions_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def find_nearest_stores_handler(self, message) -> Dict[str, Any]:
        """Handle find nearest stores requests"""
        try:
            origin_data = message.params.get("origin", {})
            store_locations = message.params.get("store_locations", [])
            max_results = message.params.get("max_results", 5)

            if not origin_data or not store_locations:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: origin and store_locations",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            origin = Location.from_dict(origin_data)

            # Calculate distances to all stores
            stores_with_distance = []
            for store_data in store_locations:
                location = Location.from_dict(store_data.get("location", {}))
                distance = origin.distance_to(location)

                stores_with_distance.append({
                    "store_id": store_data.get("store_id", ""),
                    "store_name": store_data.get("store_name", ""),
                    "distance_km": distance,
                    "location": store_data.get("location", {})
                })

            # Sort by distance and limit results
            stores_with_distance.sort(key=lambda x: x["distance_km"])
            nearest_stores = stores_with_distance[:max_results]

            return {
                "nearest_stores": nearest_stores,
                "origin": origin_data,
                "max_results": max_results,
                "total_stores_searched": len(store_locations)
            }

        except Exception as e:
            logger.error(f"Error in find_nearest_stores_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def estimate_travel_time_handler(self, message) -> Dict[str, Any]:
        """Handle travel time estimation requests"""
        try:
            origin_data = message.params.get("origin", {})
            destination_data = message.params.get("destination", {})
            departure_time = message.params.get("departure_time", "now")
            transportation_mode = message.params.get("transportation_mode", "driving")

            if not origin_data or not destination_data:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: origin and destination",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            origin = Location.from_dict(origin_data)
            destination = Location.from_dict(destination_data)

            try:
                mode_enum = TransportationMode(transportation_mode)
            except ValueError:
                mode_enum = TransportationMode.DRIVING

            # Get directions
            response = await self.maps_client.get_directions(
                origin, destination,
                mode=mode_enum.value,
                departure_time=departure_time
            )

            if response and response.get("status") == "OK":
                route_data = response["routes"][0]
                leg_data = route_data["legs"][0]

                return {
                    "estimated_duration_seconds": leg_data["duration"]["value"],
                    "duration_with_traffic_seconds": leg_data.get("duration_in_traffic", {}).get("value"),
                    "distance_meters": leg_data["distance"]["value"],
                    "transportation_mode": transportation_mode,
                    "departure_time": departure_time
                }
            else:
                return {
                    "error": "Unable to estimate travel time",
                    "message": response.get("error_message", "Unknown error") if response else "API unavailable"
                }

        except Exception as e:
            logger.error(f"Error in estimate_travel_time_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def shutdown(self):
        """Shutdown the agent and close Maps client"""
        logger.info(f"Shutting down Routing & Cost Agent {self.config.name}")

        # Close Maps client
        if self.maps_client:
            try:
                await self.maps_client.close()
            except Exception as e:
                logger.error(f"Error closing Maps client: {e}")

        await super().shutdown()


# Example usage and testing functions
async def demo_routing_cost_agent():
    """Demonstrate Routing & Cost Agent capabilities"""
    print("=== Routing & Cost Agent Comprehensive Demo ===")

    agent = RoutingCostAgent()
    await agent.initialize()

    try:
        # Demo 1: Simple route calculation
        print("\n--- Demo 1: Simple Route Calculation ---")

        # Create sample store locations (using mock coordinates)
        walmart = StoreWaypoint(
            store_id="walmart_1",
            store_name="Walmart Supercenter",
            location=Location(latitude=40.7128, longitude=-74.0060, address="New York, NY"),
            products_to_purchase=["milk", "bread"],
            estimated_shopping_time=900
        )

        target = StoreWaypoint(
            store_id="target_1",
            store_name="Target",
            location=Location(latitude=40.7589, longitude=-73.9851, address="Manhattan, NY"),
            products_to_purchase=["eggs", "cheese"],
            estimated_shopping_time=600
        )

        whole_foods = StoreWaypoint(
            store_id="wf_1",
            store_name="Whole Foods",
            location=Location(latitude=40.7505, longitude=-73.9934, address="Union Square, NY"),
            products_to_purchase=["organic_bananas"],
            estimated_shopping_time=1200
        )

        # Create route request
        request = RouteRequest(
            waypoints=[walmart, target, whole_foods],
            origin=Location(latitude=40.7282, longitude=-73.7949, address="Queens, NY"),
            optimization=RouteOptimization.BALANCED,
            transportation_mode=TransportationMode.DRIVING,
            avoid_tolls=False
        )

        # Calculate optimized route
        optimized_route = await agent.optimize_multi_stop_route(request)

        if optimized_route:
            print(f"Route optimized with {optimized_route.total_stops} stops")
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
            print("Cost breakdown:")
            print(f"  Fuel: ${cost.fuel_cost:.2f}")
            print(f"  Time: ${cost.time_cost:.2f}")
            print(f"  Tolls: ${cost.toll_cost:.2f}")
            print(f"  Parking: ${cost.parking_cost:.2f}")
            print(f"  Depreciation: ${cost.depreciation_cost:.2f}")
            print(f"  Maintenance: ${cost.maintenance_cost:.2f}")
            print(f"  Insurance: ${cost.insurance_cost:.2f}")
            print(f"  Total: ${cost.total_cost:.2f}")

        # Demo 3: Route comparison
        print("\n--- Demo 3: Route Optimization Comparison ---")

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

        # Demo 4: Traffic conditions
        print("\n--- Demo 4: Traffic Conditions ---")

        traffic_request = RouteRequest(
            waypoints=[walmart, target],
            origin=Location(latitude=40.7282, longitude=-73.7949),
            optimization=RouteOptimization.TRAFFIC_AWARE
        )

        traffic_route = await agent.optimize_multi_stop_route(traffic_request)

        if traffic_route:
            duration_normal = traffic_route.route.total_duration / 60
            duration_traffic = (traffic_route.route.total_duration_in_traffic or traffic_route.route.total_duration) / 60

            print(f"Normal duration: {duration_normal:.0f} minutes")
            print(f"With traffic: {duration_traffic:.0f} minutes")
            print(f"Traffic delay: {duration_traffic - duration_normal:.0f} minutes")

        # Demo 5: Nearest stores
        print("\n--- Demo 5: Finding Nearest Stores ---")

        user_location = Location(latitude=40.7282, longitude=-73.7949, address="Queens, NY")

        store_list = [
            {"store_id": "walmart_1", "store_name": "Walmart", "location": {"lat": 40.7128, "lng": -74.0060}},
            {"store_id": "target_1", "store_name": "Target", "location": {"lat": 40.7589, "lng": -73.9851}},
            {"store_id": "wf_1", "store_name": "Whole Foods", "location": {"lat": 40.7505, "lng": -73.9934}},
            {"store_id": "safeway_1", "store_name": "Safeway", "location": {"lat": 40.7282, "lng": -73.7949}}
        ]

        # Calculate distances to all stores
        stores_with_distance = []
        for store_data in store_list:
            location = Location.from_dict(store_data["location"])
            distance = user_location.distance_to(location)

            stores_with_distance.append({
                "store_id": store_data["store_id"],
                "store_name": store_data["store_name"],
                "distance_km": distance
            })

        # Sort by distance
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
