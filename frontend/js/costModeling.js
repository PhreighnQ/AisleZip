/**
 * Enhanced Cost Modeling Module
 * Provides advanced cost calculations including real-time fuel costs,
 * coupon integration, loyalty programs, and performance optimization
 */

class CostModeling {
    constructor() {
        this.fuelPriceCache = new Map();
        this.couponDatabase = new Map();
        this.loyaltyPrograms = new Map();
        this.performanceMetrics = {
            calculationTime: 0,
            cacheHits: 0,
            cacheMisses: 0
        };
        
        this.initializeDefaultData();
    }

    /**
     * Initialize default coupon and loyalty program data
     */
    initializeDefaultData() {
        // Sample coupon database
        this.couponDatabase.set('SAVE10', { code: 'SAVE10', discount: 0.10, type: 'percentage', minPurchase: 50 });
        this.couponDatabase.set('WELCOME20', { code: 'WELCOME20', discount: 20, type: 'fixed', minPurchase: 100 });
        this.couponDatabase.set('BULK15', { code: 'BULK15', discount: 0.15, type: 'percentage', minPurchase: 75 });
        
        // Sample loyalty programs
        this.loyaltyPrograms.set('Kroger', { 
            name: 'Kroger Plus', 
            baseDiscount: 0.05, 
            tierMultiplier: 1.2,
            pointsPerDollar: 1
        });
        this.loyaltyPrograms.set('Walmart', { 
            name: 'Walmart+', 
            baseDiscount: 0.03, 
            tierMultiplier: 1.1,
            pointsPerDollar: 0.5
        });
        this.loyaltyPrograms.set('Target', { 
            name: 'Target Circle', 
            baseDiscount: 0.04, 
            tierMultiplier: 1.15,
            pointsPerDollar: 0.8
        });
    }

    /**
     * Calculate enhanced fuel costs with real-time factors
     * @param {number} routeDistance - Route distance in miles
     * @param {Object} preferences - User preferences including fuel cost
     * @param {Object} realTimeData - Real-time data like traffic, weather
     * @returns {Object} Enhanced fuel cost breakdown
     */
    calculateEnhancedFuelCost(routeDistance, preferences, realTimeData = {}) {
        const startTime = performance.now();
        
        // Check cache first
        const cacheKey = this.generateFuelCostCacheKey(routeDistance, preferences, realTimeData);
        if (this.fuelPriceCache.has(cacheKey)) {
            this.performanceMetrics.cacheHits++;
            return this.fuelPriceCache.get(cacheKey);
        }
        
        this.performanceMetrics.cacheMisses++;
        
        // Base fuel cost calculation
        let baseFuelCost = routeDistance * preferences.fuelCost;
        
        // Real-time traffic factor (higher fuel consumption in traffic)
        const trafficFactor = realTimeData.trafficMultiplier || 1.0;
        const trafficFuelCost = baseFuelCost * (trafficFactor - 1) * 0.2; // 20% of traffic impact
        
        // Weather factor (if available)
        const weatherFactor = realTimeData.weatherMultiplier || 1.0;
        const weatherFuelCost = baseFuelCost * (weatherFactor - 1) * 0.1; // 10% of weather impact
        
        // Vehicle efficiency factor (user's MPG vs. standard)
        const standardMPG = 25; // Standard MPG assumption
        const userMPG = preferences.vehicleMPG || standardMPG;
        const efficiencyFactor = standardMPG / userMPG;
        const efficiencyFuelCost = baseFuelCost * (efficiencyFactor - 1);
        
        // Time of day factor (rush hour vs. off-peak)
        const timeOfDay = new Date().getHours();
        const isRushHour = (timeOfDay >= 7 && timeOfDay <= 9) || (timeOfDay >= 16 && timeOfDay <= 18);
        const timeFactor = isRushHour ? 1.25 : 1.0;
        const timeFuelCost = baseFuelCost * (timeFactor - 1) * 0.15;
        
        // Additional costs
        const parkingCost = this.calculateEnhancedParkingCost(preferences, realTimeData);
        const tollCost = this.calculateEnhancedTollCost(routeDistance, realTimeData);
        
        const totalFuelCost = baseFuelCost + trafficFuelCost + weatherFuelCost + 
                             efficiencyFuelCost + timeFuelCost + parkingCost + tollCost;
        
        const result = {
            baseFuelCost: Math.round(baseFuelCost * 100) / 100,
            trafficFuelCost: Math.round(trafficFuelCost * 100) / 100,
            weatherFuelCost: Math.round(weatherFuelCost * 100) / 100,
            efficiencyFuelCost: Math.round(efficiencyFuelCost * 100) / 100,
            timeFuelCost: Math.round(timeFuelCost * 100) / 100,
            parkingCost: Math.round(parkingCost * 100) / 100,
            tollCost: Math.round(tollCost * 100) / 100,
            totalFuelCost: Math.round(totalFuelCost * 100) / 100,
            factors: {
                traffic: trafficFactor,
                weather: weatherFactor,
                efficiency: efficiencyFactor,
                timeOfDay: timeFactor
            }
        };
        
        // Cache the result
        this.fuelPriceCache.set(cacheKey, result);
        
        // Performance tracking
        this.performanceMetrics.calculationTime = performance.now() - startTime;
        
        return result;
    }

    /**
     * Calculate enhanced parking costs with real-time availability
     * @param {Object} preferences - User preferences
     * @param {Object} realTimeData - Real-time parking data
     * @returns {number} Enhanced parking cost
     */
    calculateEnhancedParkingCost(preferences, realTimeData) {
        const baseParkingCost = this.calculateBaseParkingCost(preferences);
        
        // Real-time parking availability factor
        const parkingAvailability = realTimeData.parkingAvailability || 0.8; // 80% available by default
        const availabilityFactor = parkingAvailability < 0.5 ? 1.5 : 1.0; // 50% premium when scarce
        
        // Time-based parking rates
        const currentHour = new Date().getHours();
        const isPeakHour = (currentHour >= 10 && currentHour <= 16); // Peak shopping hours
        const peakHourFactor = isPeakHour ? 1.2 : 1.0;
        
        return baseParkingCost * availabilityFactor * peakHourFactor;
    }

    /**
     * Calculate base parking cost
     * @param {Object} preferences - User preferences
     * @returns {number} Base parking cost
     */
    calculateBaseParkingCost(preferences) {
        const storesWithParkingFees = Math.ceil(preferences.maxStores / 4);
        return storesWithParkingFees * 2; // $2 per store with parking fees
    }

    /**
     * Calculate enhanced toll costs with real-time data
     * @param {number} routeDistance - Route distance
     * @param {Object} realTimeData - Real-time toll data
     * @returns {number} Enhanced toll cost
     */
    calculateEnhancedTollCost(routeDistance, realTimeData) {
        // Base toll cost (simplified for MVP)
        const baseTollCost = routeDistance > 50 ? 5 : 0; // $5 for routes over 50 miles
        
        // Real-time toll pricing (if available)
        const tollMultiplier = realTimeData.tollMultiplier || 1.0;
        
        return baseTollCost * tollMultiplier;
    }

    /**
     * Apply coupon discounts to total cost
     * @param {number} totalCost - Total shopping cost
     * @param {string} couponCode - Coupon code to apply
     * @returns {Object} Cost with coupon applied
     */
    applyCouponDiscount(totalCost, couponCode) {
        const coupon = this.couponDatabase.get(couponCode.toUpperCase());
        
        if (!coupon) {
            return {
                originalCost: totalCost,
                discountAmount: 0,
                finalCost: totalCost,
                couponApplied: false,
                message: 'Invalid coupon code'
            };
        }
        
        if (totalCost < coupon.minPurchase) {
            return {
                originalCost: totalCost,
                discountAmount: 0,
                finalCost: totalCost,
                couponApplied: false,
                message: `Minimum purchase of $${coupon.minPurchase} required`
            };
        }
        
        let discountAmount = 0;
        if (coupon.type === 'percentage') {
            discountAmount = totalCost * coupon.discount;
        } else if (coupon.type === 'fixed') {
            discountAmount = Math.min(coupon.discount, totalCost);
        }
        
        const finalCost = Math.max(0, totalCost - discountAmount);
        
        return {
            originalCost: totalCost,
            discountAmount: Math.round(discountAmount * 100) / 100,
            finalCost: Math.round(finalCost * 100) / 100,
            couponApplied: true,
            coupon: coupon,
            message: `Coupon applied: ${coupon.code}`
        };
    }

    /**
     * Apply loyalty program discounts
     * @param {number} totalCost - Total shopping cost
     * @param {string} storeName - Store name for loyalty program
     * @param {Object} userProfile - User's loyalty profile
     * @returns {Object} Cost with loyalty discount applied
     */
    applyLoyaltyDiscount(totalCost, storeName, userProfile = {}) {
        const loyaltyProgram = this.loyaltyPrograms.get(storeName);
        
        if (!loyaltyProgram) {
            return {
                originalCost: totalCost,
                loyaltyDiscount: 0,
                finalCost: totalCost,
                loyaltyApplied: false,
                message: 'No loyalty program available for this store'
            };
        }
        
        // Calculate loyalty discount based on user tier
        const userTier = userProfile.tier || 'bronze';
        const tierMultipliers = { bronze: 1.0, silver: 1.1, gold: 1.2, platinum: 1.3 };
        const tierMultiplier = tierMultipliers[userTier] || 1.0;
        
        const baseDiscount = loyaltyProgram.baseDiscount * tierMultiplier;
        const loyaltyDiscount = totalCost * baseDiscount;
        const finalCost = totalCost - loyaltyDiscount;
        
        // Calculate loyalty points earned
        const pointsEarned = Math.floor(totalCost * loyaltyProgram.pointsPerDollar);
        
        return {
            originalCost: totalCost,
            loyaltyDiscount: Math.round(loyaltyDiscount * 100) / 100,
            finalCost: Math.round(finalCost * 100) / 100,
            loyaltyApplied: true,
            loyaltyProgram: loyaltyProgram.name,
            userTier: userTier,
            pointsEarned: pointsEarned,
            message: `${loyaltyProgram.name} discount applied (${userTier} tier)`
        };
    }

    /**
     * Calculate comprehensive cost analysis
     * @param {Object} itemAssignments - Item assignments to stores
     * @param {Object} preferences - User preferences
     * @param {Object} realTimeData - Real-time data
     * @param {string} couponCode - Optional coupon code
     * @param {Object} userProfile - User's loyalty profile
     * @returns {Object} Comprehensive cost analysis
     */
    calculateComprehensiveCosts(itemAssignments, preferences, realTimeData = {}, couponCode = null, userProfile = {}) {
        const startTime = performance.now();
        
        // Calculate grocery costs
        let groceryCost = 0;
        const storeBreakdown = new Map();
        
        for (let assignment of itemAssignments) {
            if (assignment.available && assignment.price > 0) {
                groceryCost += assignment.price;
                
                // Track costs by store
                if (!storeBreakdown.has(assignment.store)) {
                    storeBreakdown.set(assignment.store, { items: [], totalCost: 0 });
                }
                storeBreakdown.get(assignment.store).items.push(assignment);
                storeBreakdown.get(assignment.store).totalCost += assignment.price;
            }
        }
        
        // Calculate fuel costs
        const uniqueStores = this.getUniqueStores(itemAssignments);
        let fuelCost = 0;
        let fuelBreakdown = null;
        
        if (uniqueStores.length > 1) {
            const routeDistance = this.calculateTotalRouteDistance(uniqueStores);
            fuelBreakdown = this.calculateEnhancedFuelCost(routeDistance, preferences, realTimeData);
            fuelCost = fuelBreakdown.totalFuelCost;
        }
        
        // Calculate total cost before discounts
        const totalCostBeforeDiscounts = groceryCost + fuelCost;
        
        // Apply coupon discount
        let couponResult = { originalCost: totalCostBeforeDiscounts, discountAmount: 0, finalCost: totalCostBeforeDiscounts };
        if (couponCode) {
            couponResult = this.applyCouponDiscount(totalCostBeforeDiscounts, couponCode);
        }
        
        // Apply loyalty discounts (apply to largest store purchase)
        let loyaltyResult = { originalCost: couponResult.finalCost, loyaltyDiscount: 0, finalCost: couponResult.finalCost };
        if (storeBreakdown.size > 0) {
            const largestStore = Array.from(storeBreakdown.entries())
                .sort((a, b) => b[1].totalCost - a[1].totalCost)[0][0];
            loyaltyResult = this.applyLoyaltyDiscount(couponResult.finalCost, largestStore, userProfile);
        }
        
        // Calculate savings vs single store
        const singleStoreCost = this.calculateSingleStoreCost(itemAssignments, preferences);
        const totalSavings = Math.max(0, singleStoreCost - loyaltyResult.finalCost);
        
        const result = {
            groceryCost: Math.round(groceryCost * 100) / 100,
            fuelCost: Math.round(fuelCost * 100) / 100,
            totalCostBeforeDiscounts: Math.round(totalCostBeforeDiscounts * 100) / 100,
            couponDiscount: Math.round(couponResult.discountAmount * 100) / 100,
            loyaltyDiscount: Math.round(loyaltyResult.loyaltyDiscount * 100) / 100,
            finalCost: Math.round(loyaltyResult.finalCost * 100) / 100,
            totalSavings: Math.round(totalSavings * 100) / 100,
            storeBreakdown: Array.from(storeBreakdown.entries()).map(([store, data]) => ({
                store: store,
                itemCount: data.items.length,
                totalCost: Math.round(data.totalCost * 100) / 100
            })),
            fuelBreakdown: fuelBreakdown,
            couponApplied: couponResult.couponApplied,
            loyaltyApplied: loyaltyResult.loyaltyApplied,
            performanceMetrics: {
                calculationTime: performance.now() - startTime,
                cacheHits: this.performanceMetrics.cacheHits,
                cacheMisses: this.performanceMetrics.cacheMisses
            }
        };
        
        return result;
    }

    /**
     * Get unique stores from item assignments
     * @param {Array} itemAssignments - Item assignments
     * @returns {Array} Unique store names
     */
    getUniqueStores(itemAssignments) {
        const stores = new Set();
        for (let assignment of itemAssignments) {
            if (assignment.store) {
                stores.add(assignment.store);
            }
        }
        return Array.from(stores);
    }

    /**
     * Calculate total route distance (simplified for MVP)
     * @param {Array} stores - Array of store names
     * @returns {number} Total route distance in miles
     */
    calculateTotalRouteDistance(stores) {
        // Simplified distance calculation for MVP
        // In a real implementation, this would use actual coordinates and routing
        return stores.length * 5; // Assume 5 miles between stores
    }

    /**
     * Calculate single store cost for comparison
     * @param {Array} itemAssignments - Item assignments
     * @param {Object} preferences - User preferences
     * @returns {number} Single store cost
     */
    calculateSingleStoreCost(itemAssignments, preferences) {
        let groceryCost = 0;
        for (let assignment of itemAssignments) {
            if (assignment.available && assignment.price > 0) {
                groceryCost += assignment.price;
            }
        }
        
        // Single store has minimal fuel cost
        const singleStoreFuelCost = 2; // $2 for local driving
        
        return groceryCost + singleStoreFuelCost;
    }

    /**
     * Generate cache key for fuel cost calculations
     * @param {number} routeDistance - Route distance
     * @param {Object} preferences - User preferences
     * @param {Object} realTimeData - Real-time data
     * @returns {string} Cache key
     */
    generateFuelCostCacheKey(routeDistance, preferences, realTimeData) {
        const key = `${routeDistance}_${preferences.fuelCost}_${preferences.vehicleMPG || 'default'}_${JSON.stringify(realTimeData)}`;
        return btoa(key).substring(0, 20); // Base64 encode and truncate
    }

    /**
     * Get performance metrics
     * @returns {Object} Performance metrics
     */
    getPerformanceMetrics() {
        return { ...this.performanceMetrics };
    }

    /**
     * Clear cache to free memory
     */
    clearCache() {
        this.fuelPriceCache.clear();
        this.performanceMetrics.cacheHits = 0;
        this.performanceMetrics.cacheMisses = 0;
    }

    /**
     * Add new coupon to database
     * @param {Object} coupon - Coupon object
     */
    addCoupon(coupon) {
        this.couponDatabase.set(coupon.code.toUpperCase(), coupon);
    }

    /**
     * Add new loyalty program
     * @param {string} storeName - Store name
     * @param {Object} program - Loyalty program object
     */
    addLoyaltyProgram(storeName, program) {
        this.loyaltyPrograms.set(storeName, program);
    }

    /**
     * Test the cost modeling system
     * @returns {Object} Test results
     */
    test() {
        console.log('Testing CostModeling system...');
        
        const testPreferences = { fuelCost: 0.15, maxStores: 3, vehicleMPG: 28 };
        const testRealTimeData = { trafficMultiplier: 1.3, weatherMultiplier: 1.1 };
        
        // Test fuel cost calculation
        const fuelResult = this.calculateEnhancedFuelCost(25, testPreferences, testRealTimeData);
        console.log('Fuel cost test result:', fuelResult);
        
        // Test coupon application
        const couponResult = this.applyCouponDiscount(100, 'SAVE10');
        console.log('Coupon test result:', couponResult);
        
        // Test loyalty discount
        const loyaltyResult = this.applyLoyaltyDiscount(150, 'Kroger', { tier: 'gold' });
        console.log('Loyalty test result:', loyaltyResult);
        
        // Test comprehensive cost calculation
        const testAssignments = [
            { store: 'Kroger', price: 25, available: true },
            { store: 'Walmart', price: 30, available: true },
            { store: 'Target', price: 20, available: true }
        ];
        
        const comprehensiveResult = this.calculateComprehensiveCosts(
            testAssignments, 
            testPreferences, 
            testRealTimeData, 
            'SAVE10', 
            { tier: 'gold' }
        );
        console.log('Comprehensive cost test result:', comprehensiveResult);
        
        return {
            fuelResult,
            couponResult,
            loyaltyResult,
            comprehensiveResult,
            performanceMetrics: this.getPerformanceMetrics()
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { CostModeling };
}
