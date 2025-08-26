/**
 * Google Maps Integration Module
 * Handles Google Maps API integration, route calculations, and fallback functionality
 */
class MapsIntegration {
    constructor() {
        this.apiKey = null;
        this.mapsLoaded = false;
        this.directionsService = null;
        this.directionsRenderer = null;
        this.geocoder = null;
        this.trafficLayer = null;
        this.fallbackMode = false;
        this.routeCache = new Map();
        this.maxCacheAge = 30 * 60 * 1000; // 30 minutes
        
        // Fallback distance calculation using Haversine formula
        this.fallbackDistanceCalculator = {
            calculateDistance: (lat1, lon1, lat2, lon2) => {
                const R = 6371; // Earth's radius in kilometers
                const dLat = this.fallbackDistanceCalculator.deg2rad(lat2 - lat1);
                const dLon = this.fallbackDistanceCalculator.deg2rad(lon2 - lon1);
                const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                         Math.cos(this.fallbackDistanceCalculator.deg2rad(lat1)) * Math.cos(this.fallbackDistanceCalculator.deg2rad(lat2)) *
                         Math.sin(dLon/2) * Math.sin(dLon/2);
                const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
                return R * c;
            },
            
            deg2rad: (deg) => {
                return deg * (Math.PI/180);
            }
        };
    }

    /**
     * Initialize Google Maps integration
     * @param {string} apiKey - Google Maps API key
     * @param {boolean} useFallback - Whether to use fallback mode
     */
    async initialize(apiKey = null, useFallback = false) {
        try {
            if (useFallback) {
                this.fallbackMode = true;
                console.log('MapsIntegration: Using fallback mode');
                return true;
            }

            if (!apiKey) {
                console.warn('MapsIntegration: No API key provided, using fallback mode');
                this.fallbackMode = true;
                return true;
            }

            this.apiKey = apiKey;
            
            // Load Google Maps API
            await this.loadGoogleMapsAPI();
            
            // Initialize services
            this.directionsService = new google.maps.DirectionsService();
            this.directionsRenderer = new google.maps.DirectionsRenderer();
            this.geocoder = new google.maps.Geocoder();
            this.trafficLayer = new google.maps.TrafficLayer();
            
            this.mapsLoaded = true;
            console.log('MapsIntegration: Google Maps API loaded successfully');
            return true;
            
        } catch (error) {
            console.error('MapsIntegration: Failed to initialize Google Maps API:', error);
            this.fallbackMode = true;
            return false;
        }
    }

    /**
     * Load Google Maps API dynamically
     */
    loadGoogleMapsAPI() {
        return new Promise((resolve, reject) => {
            // Check if Google Maps is already loaded
            if (window.google && window.google.maps) {
                resolve();
                return;
            }

            // Create script element
            const script = document.createElement('script');
            script.src = `https://maps.googleapis.com/maps/api/js?key=${this.apiKey}&libraries=geometry,places&callback=initGoogleMaps`;
            script.async = true;
            script.defer = true;
            
            // Set up callback
            window.initGoogleMaps = () => {
                resolve();
            };
            
            script.onerror = () => {
                reject(new Error('Failed to load Google Maps API'));
            };
            
            // Add script to document
            document.head.appendChild(script);
        });
    }

    /**
     * Calculate route between multiple points
     * @param {Array} waypoints - Array of {lat, lng} coordinates
     * @param {Object} options - Route options
     * @returns {Promise<Object>} Route information
     */
    async calculateRoute(waypoints, options = {}) {
        if (this.fallbackMode || !this.mapsLoaded) {
            return this.calculateFallbackRoute(waypoints, options);
        }

        try {
            const request = {
                origin: waypoints[0],
                destination: waypoints[waypoints.length - 1],
                waypoints: waypoints.slice(1, -1).map(wp => ({ location: wp })),
                optimizeWaypoints: options.optimizeWaypoints !== false,
                travelMode: google.maps.TravelMode.DRIVING,
                unitSystem: google.maps.UnitSystem.IMPERIAL
            };

            // Check cache first
            const cacheKey = this.generateCacheKey(request);
            const cachedRoute = this.getCachedRoute(cacheKey);
            if (cachedRoute) {
                return cachedRoute;
            }

            const result = await this.directionsService.route(request);
            const routeInfo = this.parseRouteResult(result);
            
            // Cache the result
            this.cacheRoute(cacheKey, routeInfo);
            
            return routeInfo;
            
        } catch (error) {
            console.error('MapsIntegration: Route calculation failed:', error);
            return this.calculateFallbackRoute(waypoints, options);
        }
    }

    /**
     * Calculate fallback route using Haversine formula
     * @param {Array} waypoints - Array of {lat, lng} coordinates
     * @param {Object} options - Route options
     * @returns {Object} Route information
     */
    calculateFallbackRoute(waypoints, options = {}) {
        console.log('MapsIntegration: Using fallback route calculation');
        
        let totalDistance = 0;
        let totalDuration = 0;
        const route = [];
        
        // Calculate distances between consecutive waypoints
        for (let i = 0; i < waypoints.length - 1; i++) {
            const current = waypoints[i];
            const next = waypoints[i + 1];
            
            const distance = this.fallbackDistanceCalculator.calculateDistance(
                current.lat, current.lng, next.lat, next.lng
            );
            
            // Convert to miles
            const distanceMiles = distance * 0.621371;
            
            // Estimate travel time (assuming 30 mph average in city)
            const durationHours = distanceMiles / 30;
            const durationMinutes = Math.round(durationHours * 60);
            
            totalDistance += distanceMiles;
            totalDuration += durationMinutes;
            
            route.push({
                distance: distanceMiles,
                duration: durationMinutes,
                from: current,
                to: next
            });
        }
        
        return {
            totalDistance: Math.round(totalDistance * 100) / 100,
            totalDuration: totalDuration,
            route: route,
            fallback: true,
            trafficInfo: null,
            warnings: ['Using estimated route calculations - Google Maps API unavailable']
        };
    }

    /**
     * Validate store hours for route planning
     * @param {Object} store - Store information
     * @param {Date} plannedTime - Planned arrival time
     * @returns {Object} Validation result
     */
    validateStoreHours(store, plannedTime) {
        if (!store.hours || !plannedTime) {
            return { valid: false, reason: 'Missing store hours or planned time' };
        }

        const dayOfWeek = plannedTime.getDay();
        const timeString = plannedTime.toTimeString().slice(0, 5); // HH:MM format
        
        const dayHours = store.hours[dayOfWeek];
        if (!dayHours || !dayHours.open || !dayHours.close) {
            return { valid: false, reason: 'Store closed on this day' };
        }
        
        const isOpen = timeString >= dayHours.open && timeString <= dayHours.close;
        
        return {
            valid: isOpen,
            reason: isOpen ? 'Store will be open' : 'Store will be closed',
            openTime: dayHours.open,
            closeTime: dayHours.close,
            plannedTime: timeString
        };
    }

    /**
     * Get traffic information for route
     * @param {Array} waypoints - Route waypoints
     * @param {Date} departureTime - Departure time
     * @returns {Promise<Object>} Traffic information
     */
    async getTrafficInfo(waypoints, departureTime) {
        if (this.fallbackMode || !this.mapsLoaded) {
            return this.getFallbackTrafficInfo(waypoints, departureTime);
        }

        try {
            const request = {
                origin: waypoints[0],
                destination: waypoints[waypoints.length - 1],
                waypoints: waypoints.slice(1, -1).map(wp => ({ location: wp })),
                travelMode: google.maps.TravelMode.DRIVING,
                drivingOptions: {
                    departureTime: departureTime || new Date(),
                    trafficModel: google.maps.TrafficModel.BEST_GUESS
                }
            };

            const result = await this.directionsService.route(request);
            return this.parseTrafficInfo(result);
            
        } catch (error) {
            console.error('MapsIntegration: Traffic info failed:', error);
            return this.getFallbackTrafficInfo(waypoints, departureTime);
        }
    }

    /**
     * Get fallback traffic information
     * @param {Array} waypoints - Route waypoints
     * @param {Date} departureTime - Departure time
     * @returns {Object} Fallback traffic information
     */
    getFallbackTrafficInfo(waypoints, departureTime) {
        const hour = departureTime ? departureTime.getHours() : new Date().getHours();
        
        // Simple traffic estimation based on time of day
        let trafficMultiplier = 1.0;
        let trafficLevel = 'Normal';
        
        if (hour >= 7 && hour <= 9) {
            trafficMultiplier = 1.3;
            trafficLevel = 'Heavy (Morning Rush)';
        } else if (hour >= 16 && hour <= 18) {
            trafficMultiplier = 1.4;
            trafficLevel = 'Heavy (Evening Rush)';
        } else if (hour >= 11 && hour <= 13) {
            trafficMultiplier = 1.1;
            trafficLevel = 'Moderate (Lunch)';
        }
        
        return {
            trafficLevel: trafficLevel,
            trafficMultiplier: trafficMultiplier,
            estimatedDelay: Math.round((trafficMultiplier - 1) * 100),
            fallback: true,
            warnings: ['Using estimated traffic data - Google Maps API unavailable']
        };
    }

    /**
     * Parse route result from Google Maps API
     * @param {Object} result - Google Maps route result
     * @returns {Object} Parsed route information
     */
    parseRouteResult(result) {
        if (!result.routes || result.routes.length === 0) {
            throw new Error('No routes found');
        }

        const route = result.routes[0];
        const leg = route.legs[0];
        
        return {
            totalDistance: this.parseDistance(leg.distance),
            totalDuration: this.parseDuration(leg.duration),
            route: route.overview_path.map(point => ({
                lat: point.lat(),
                lng: point.lng()
            })),
            waypointOrder: route.waypoint_order || [],
            fallback: false,
            trafficInfo: null,
            warnings: []
        };
    }

    /**
     * Parse traffic information from Google Maps API
     * @param {Object} result - Google Maps route result
     * @returns {Object} Parsed traffic information
     */
    parseTrafficInfo(result) {
        if (!result.routes || result.routes.length === 0) {
            return null;
        }

        const route = result.routes[0];
        const leg = route.legs[0];
        
        // Check if duration_in_traffic is available
        if (leg.duration_in_traffic) {
            const normalDuration = this.parseDuration(leg.duration);
            const trafficDuration = this.parseDuration(leg.duration_in_traffic);
            const delay = trafficDuration - normalDuration;
            
            return {
                trafficLevel: delay > 0 ? 'Heavy' : 'Normal',
                trafficMultiplier: trafficDuration / normalDuration,
                estimatedDelay: delay,
                fallback: false,
                warnings: []
            };
        }
        
        return {
            trafficLevel: 'Unknown',
            trafficMultiplier: 1.0,
            estimatedDelay: 0,
            fallback: false,
            warnings: ['Traffic data not available for this route']
        };
    }

    /**
     * Parse distance from Google Maps API
     * @param {Object} distance - Google Maps distance object
     * @returns {number} Distance in miles
     */
    parseDistance(distance) {
        if (!distance) return 0;
        
        const text = distance.text;
        const value = distance.value;
        
        // Convert meters to miles
        return Math.round((value * 0.000621371) * 100) / 100;
    }

    /**
     * Parse duration from Google Maps API
     * @param {Object} duration - Google Maps duration object
     * @returns {number} Duration in minutes
     */
    parseDuration(duration) {
        if (!duration) return 0;
        
        const text = duration.text;
        const value = duration.value;
        
        // Convert seconds to minutes
        return Math.round(value / 60);
    }

    /**
     * Generate cache key for route request
     * @param {Object} request - Route request object
     * @returns {string} Cache key
     */
    generateCacheKey(request) {
        const key = JSON.stringify({
            origin: request.origin,
            destination: request.destination,
            waypoints: request.waypoints,
            optimizeWaypoints: request.optimizeWaypoints,
            travelMode: request.travelMode
        });
        return btoa(key).slice(0, 32);
    }

    /**
     * Get cached route
     * @param {string} key - Cache key
     * @returns {Object|null} Cached route or null
     */
    getCachedRoute(key) {
        const cached = this.routeCache.get(key);
        if (!cached) return null;
        
        const now = Date.now();
        if (now - cached.timestamp > this.maxCacheAge) {
            this.routeCache.delete(key);
            return null;
        }
        
        return cached.data;
    }

    /**
     * Cache route result
     * @param {string} key - Cache key
     * @param {Object} data - Route data
     */
    cacheRoute(key, data) {
        this.routeCache.set(key, {
            data: data,
            timestamp: Date.now()
        });
        
        // Limit cache size
        if (this.routeCache.size > 100) {
            const firstKey = this.routeCache.keys().next().value;
            this.routeCache.delete(firstKey);
        }
    }

    /**
     * Clear route cache
     */
    clearCache() {
        this.routeCache.clear();
    }

    /**
     * Get integration status
     * @returns {Object} Status information
     */
    getStatus() {
        return {
            mapsLoaded: this.mapsLoaded,
            fallbackMode: this.fallbackMode,
            apiKey: this.apiKey ? 'Configured' : 'Not configured',
            cacheSize: this.routeCache.size,
            services: {
                directionsService: !!this.directionsService,
                directionsRenderer: !!this.directionsRenderer,
                geocoder: !!this.geocoder,
                trafficLayer: !!this.trafficLayer
            }
        };
    }

    /**
     * Test the integration
     * @returns {Promise<Object>} Test results
     */
    async testIntegration() {
        const testWaypoints = [
            { lat: 42.2711, lng: -89.0940 }, // Rockford, IL
            { lat: 42.2711, lng: -89.0940 }  // Same point for testing
        ];
        
        try {
            const route = await this.calculateRoute(testWaypoints);
            const traffic = await this.getTrafficInfo(testWaypoints);
            
            return {
                success: true,
                route: route,
                traffic: traffic,
                status: this.getStatus()
            };
        } catch (error) {
            return {
                success: false,
                error: error.message,
                status: this.getStatus()
            };
        }
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { MapsIntegration };
}
