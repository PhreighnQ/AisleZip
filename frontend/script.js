// GroceryOptima MVP - Core Optimization Logic
// This file contains the main optimization algorithm and UI interactions

// Global state
let stores = [];
let products = [];
let currentOptimization = null;

// DOM elements
const groceryListInput = document.getElementById('groceryList');
const maxStoresSlider = document.getElementById('maxStores');
const maxStoresValue = document.getElementById('maxStoresValue');
const maxDistanceSlider = document.getElementById('maxDistance');
const maxDistanceValue = document.getElementById('maxDistanceValue');
const optimizationTypeSelect = document.getElementById('optimizationType');
const fuelCostInput = document.getElementById('fuelCost');
const optimizeBtn = document.getElementById('optimizeBtn');
const clearBtn = document.getElementById('clearBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingIndicator = document.getElementById('loadingIndicator');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
});

// Initialize the application
async function initializeApp() {
    try {
        // Load store and product data
        await loadData();
        console.log('GroceryOptima MVP initialized successfully');
    } catch (error) {
        console.error('Failed to initialize app:', error);
        showError('Failed to load application data. Please refresh the page.');
    }
}

// Load store and product data from JSON files
async function loadData() {
    try {
        const [storesResponse, productsResponse] = await Promise.all([
            fetch('../data/stores.json'),
            fetch('../data/products.json')
        ]);
        
        if (!storesResponse.ok || !productsResponse.ok) {
            throw new Error('Failed to fetch data files');
        }
        
        stores = (await storesResponse.json()).stores;
        products = (await productsResponse.json()).products;
        
        console.log(`Loaded ${stores.length} stores and ${products.length} products`);
    } catch (error) {
        console.error('Error loading data:', error);
        throw error;
    }
}

// Set up event listeners
function setupEventListeners() {
    // Slider value updates
    maxStoresSlider.addEventListener('input', function() {
        maxStoresValue.textContent = this.value;
        updateFuelCostPreview();
    });
    
    maxDistanceSlider.addEventListener('input', function() {
        maxDistanceValue.textContent = this.value;
        updateFuelCostPreview();
    });
    
    // Fuel cost input updates
    fuelCostInput.addEventListener('input', function() {
        updateFuelCostPreview();
    });
    
    // Main optimization button
    optimizeBtn.addEventListener('click', function() {
        runOptimization();
    });
    
    // Clear button
    clearBtn.addEventListener('click', function() {
        clearAll();
    });
    
    // Initialize fuel cost preview
    updateFuelCostPreview();
}

// Update fuel cost preview based on current settings
function updateFuelCostPreview() {
    const maxStores = parseInt(maxStoresSlider.value);
    const maxDistance = parseFloat(maxDistanceSlider.value);
    const fuelCostPerMile = parseFloat(fuelCostInput.value);
    
    // Estimate route distance based on settings
    const estimatedDistance = estimateRouteDistance(maxStores, maxDistance);
    const estimatedFuelCost = calculateFuelCost(estimatedDistance, {
        fuelCost: fuelCostPerMile,
        maxStores: maxStores
    });
    
    // Update fuel cost preview in UI (if element exists)
    const fuelPreviewElement = document.getElementById('fuelCostPreview');
    if (fuelPreviewElement) {
        fuelPreviewElement.textContent = `~$${Math.round(estimatedFuelCost * 100) / 100}`;
    }
}

// Estimate route distance based on user preferences
function estimateRouteDistance(maxStores, maxDistance) {
    // Simple estimation: assume stores are spread across the max distance
    if (maxStores <= 1) return 15; // Single store trip
    
    // Multiple stores: estimate based on store count and max distance
    const avgStoreSpacing = maxDistance / maxStores;
    const totalDistance = (maxStores - 1) * avgStoreSpacing + maxDistance; // Round trip
    
    return Math.min(totalDistance, maxDistance * 2); // Cap at double max distance
}

// Parse grocery list input into structured items
function parseGroceryList(input) {
    if (!input || input.trim() === '') {
        return [];
    }
    
    // Split by newlines and commas, then clean up
    const lines = input.split(/[\n,]+/);
    const items = [];
    
    for (let line of lines) {
        const cleaned = line.trim().toLowerCase();
        if (cleaned === '') continue;
        
        // Try to extract quantity and item name
        const item = parseGroceryItem(cleaned);
        if (item) {
            items.push(item);
        }
    }
    
    console.log('Parsed grocery items:', items);
    return items;
}

// Parse individual grocery item (e.g., "2 lbs apples" -> {name: "apples", quantity: 2, unit: "lbs"})
function parseGroceryItem(text) {
    // Common quantity patterns
    const quantityPatterns = [
        /^(\d+(?:\.\d+)?)\s*(lb|pound|pounds|oz|ounce|ounces|g|gram|grams|kg|kilogram|kilograms|dozen|dozens|pack|packs|bottle|bottles|can|cans|jar|jars|bag|bags|box|boxes|count|ct|piece|pieces|pc|pcs)$/i,
        /^(\d+(?:\.\d+)?)\s*(lb|pound|pounds|oz|ounce|ounces|g|gram|grams|kg|kilogram|kilograms|dozen|dozens|pack|packs|bottle|bottles|can|cans|jar|jars|bag|bags|box|boxes|count|ct|piece|pieces|pc|pcs)\s+(.+)$/i,
        /^(\d+)\s+(.+)$/i,
        /^(.+)$/i
    ];
    
    for (let pattern of quantityPatterns) {
        const match = text.match(pattern);
        if (match) {
            if (match.length === 2) {
                // Just item name
                return {
                    name: match[1].trim(),
                    quantity: 1,
                    unit: 'unit',
                    originalText: text
                };
            } else if (match.length === 3) {
                // Quantity + unit or Quantity + item
                const first = match[1];
                const second = match[2];
                
                // Check if second part is a unit
                const units = ['lb', 'pound', 'pounds', 'oz', 'ounce', 'ounces', 'g', 'gram', 'grams', 'kg', 'kilogram', 'kilograms', 'dozen', 'dozens', 'pack', 'packs', 'bottle', 'bottles', 'can', 'cans', 'jar', 'jars', 'bag', 'bags', 'box', 'boxes', 'count', 'ct', 'piece', 'pieces', 'pc', 'pcs'];
                
                if (units.includes(second.toLowerCase())) {
                    // Quantity + unit + item (need to extract item name)
                    const itemMatch = text.match(new RegExp(`^${first}\\s*${second}\\s+(.+)$`, 'i'));
                    if (itemMatch) {
                        return {
                            name: itemMatch[1].trim(),
                            quantity: parseFloat(first),
                            unit: second.toLowerCase(),
                            originalText: text
                        };
                    }
                } else {
                    // Quantity + item
                    return {
                        name: second.trim(),
                        quantity: parseFloat(first),
                        unit: 'unit',
                        originalText: text
                    };
                }
            } else if (match.length === 4) {
                // Quantity + unit + item
                return {
                    name: match[3].trim(),
                    quantity: parseFloat(match[1]),
                    unit: match[2].toLowerCase(),
                    originalText: text
                };
            }
        }
    }
    
    // Fallback: just the text as item name
    return {
        name: text.trim(),
        quantity: 1,
        unit: 'unit',
        originalText: text
    };
}

// Match grocery items to product catalog
function matchItemsToProducts(groceryItems) {
    const matchedItems = [];
    
    for (let groceryItem of groceryItems) {
        const matchedProduct = findBestProductMatch(groceryItem);
        if (matchedProduct) {
            matchedItems.push({
                ...groceryItem,
                product: matchedProduct,
                matched: true
            });
        } else {
            // Item not found in catalog
            matchedItems.push({
                ...groceryItem,
                product: null,
                matched: false,
                note: 'Product not found in catalog'
            });
        }
    }
    
    return matchedItems;
}

// Find the best product match for a grocery item
function findBestProductMatch(groceryItem) {
    const itemName = groceryItem.name.toLowerCase();
    let bestMatch = null;
    let bestScore = 0;
    
    for (let product of products) {
        const productName = product.name.toLowerCase();
        const score = calculateMatchScore(itemName, productName);
        
        if (score > bestScore && score > 0.6) { // Minimum threshold for matching
            bestScore = score;
            bestMatch = product;
        }
    }
    
    return bestMatch;
}

// Calculate similarity score between item name and product name
function calculateMatchScore(itemName, productName) {
    // Simple string similarity - can be improved with more sophisticated algorithms
    
    // Exact match
    if (itemName === productName) return 1.0;
    
    // Contains match
    if (productName.includes(itemName) || itemName.includes(productName)) return 0.9;
    
    // Word-by-word matching
    const itemWords = itemName.split(/\s+/);
    const productWords = productName.split(/\s+/);
    
    let wordMatches = 0;
    for (let itemWord of itemWords) {
        if (itemWord.length < 3) continue; // Skip very short words
        
        for (let productWord of productWords) {
            if (productWord.includes(itemWord) || itemWord.includes(productWord)) {
                wordMatches++;
                break;
            }
        }
    }
    
    if (wordMatches > 0) {
        return Math.min(0.8, 0.3 + (wordMatches / Math.max(itemWords.length, productWords.length)) * 0.5);
    }
    
    // No match
    return 0;
}

// Show error message to user
function showError(message) {
    // For MVP, just log to console and show alert
    console.error(message);
    alert('Error: ' + message);
}

// Show success message to user
function showSuccess(message) {
    console.log(message);
    // Could be enhanced with toast notifications in future
}

// Clear all inputs and results
function clearAll() {
    groceryListInput.value = '';
    maxStoresSlider.value = 3;
    maxStoresValue.textContent = '3';
    maxDistanceSlider.value = 25;
    maxDistanceValue.textContent = '25';
    optimizationTypeSelect.value = 'cost';
    fuelCostInput.value = '0.15';
    resultsSection.style.display = 'none';
    
    // Also hide the map visualization
    const mapVisualization = document.getElementById('mapVisualization');
    if (mapVisualization) {
        mapVisualization.style.display = 'none';
    }
    
    currentOptimization = null;
    
    showSuccess('All inputs cleared');
}

// Main optimization function
function runOptimization() {
    const groceryInput = groceryListInput.value.trim();
    
    if (!groceryInput) {
        showError('Please enter a grocery list');
        return;
    }
    
    // Show loading
    loadingIndicator.style.display = 'block';
    resultsSection.style.display = 'none';
    
    try {
        // Parse grocery list
        const groceryItems = parseGroceryList(groceryInput);
        const matchedItems = matchItemsToProducts(groceryItems);
        
        console.log('Matched items:', matchedItems);
        
        if (matchedItems.length === 0) {
            showError('No valid grocery items found');
            loadingIndicator.style.display = 'none';
            return;
        }
        
        // Check if we have any matched products
        const availableItems = matchedItems.filter(item => item.matched);
        if (availableItems.length === 0) {
            showError('None of the items in your list match our product catalog. Please try different item names.');
            loadingIndicator.style.display = 'none';
            return;
        }
        
        // Get user preferences
        const preferences = getUserPreferences();
        
        // Validate preferences
        if (preferences.maxStores < 1 || preferences.maxStores > 5) {
            showError('Maximum stores must be between 1 and 5');
            loadingIndicator.style.display = 'none';
            return;
        }
        
        if (preferences.maxDistance < 5 || preferences.maxDistance > 50) {
            showError('Maximum distance must be between 5 and 50 miles');
            loadingIndicator.style.display = 'none';
            return;
        }
        
        // Run optimization algorithm
        const optimizationResult = optimizeShoppingTrip(matchedItems, preferences);
        
        // Validate optimization result
        if (!optimizationResult || !optimizationResult.storesUsed || optimizationResult.storesUsed.length === 0) {
            showError('Optimization failed to find a valid solution. Please try adjusting your preferences.');
            loadingIndicator.style.display = 'none';
            return;
        }
        
        // Display results
        displayOptimizationResults(optimizationResult);
        
        // Hide loading
        loadingIndicator.style.display = 'none';
        
        showSuccess(`Optimization complete! Found solution with ${optimizationResult.storesUsed.length} stores`);
        
    } catch (error) {
        console.error('Optimization failed:', error);
        showError('Optimization failed: ' + error.message);
        loadingIndicator.style.display = 'none';
    }
}

// Get user preferences from form inputs
function getUserPreferences() {
    return {
        maxStores: parseInt(maxStoresSlider.value),
        maxDistance: parseFloat(maxDistanceSlider.value),
        optimizationType: optimizationTypeSelect.value,
        fuelCost: parseFloat(fuelCostInput.value)
    };
}

// Main optimization algorithm - Enhanced approach with cost vs time optimization
function optimizeShoppingTrip(matchedItems, preferences) {
    console.log('Starting optimization with preferences:', preferences);
    
    // Filter stores by distance (simplified for MVP)
    const availableStores = filterStoresByDistance(preferences.maxDistance);
    
    // Generate multiple optimization scenarios based on preferences
    const optimizationScenarios = generateOptimizationScenarios(matchedItems, availableStores, preferences);
    
    // Select the best scenario based on user preferences
    const bestScenario = selectBestScenario(optimizationScenarios, preferences);
    
    // Calculate costs and times for the selected scenario
    const costAnalysis = calculateCosts(bestScenario.itemAssignments, preferences);
    const timeAnalysis = calculateTimes(bestScenario.itemAssignments, preferences);
    
    // Create optimization result with scenario information
    const result = {
        itemAssignments: bestScenario.itemAssignments,
        storesUsed: getUniqueStores(bestScenario.itemAssignments),
        totalCost: costAnalysis.totalCost,
        totalTime: timeAnalysis.totalTime,
        fuelCost: costAnalysis.fuelCost,
        groceryCost: costAnalysis.groceryCost,
        savings: costAnalysis.savings,
        preferences,
        timestamp: new Date().toISOString(),
        optimizationScenarios: optimizationScenarios,
        selectedScenario: bestScenario.scenarioType,
        scenarioComparison: generateScenarioComparison(optimizationScenarios)
    };
    
    console.log('Optimization result:', result);
    return result;
}

// Generate multiple optimization scenarios for comparison
function generateOptimizationScenarios(matchedItems, availableStores, preferences) {
    const scenarios = [];
    
    // Scenario 1: Pure cost optimization
    const costOptimizedAssignments = assignItemsToStores(matchedItems, availableStores, {
        ...preferences,
        optimizationType: 'cost'
    });
    scenarios.push({
        scenarioType: 'cost-optimized',
        itemAssignments: costOptimizedAssignments,
        storesUsed: getUniqueStores(costOptimizedAssignments),
        description: 'Optimized for lowest total cost'
    });
    
    // Scenario 2: Pure time optimization
    const timeOptimizedAssignments = assignItemsToStores(matchedItems, availableStores, {
        ...preferences,
        optimizationType: 'time'
    });
    scenarios.push({
        scenarioType: 'time-optimized',
        itemAssignments: timeOptimizedAssignments,
        storesUsed: getUniqueStores(timeOptimizedAssignments),
        description: 'Optimized for fastest trip time'
    });
    
    // Scenario 3: Balanced optimization
    const balancedAssignments = assignItemsToStores(matchedItems, availableStores, {
        ...preferences,
        optimizationType: 'balanced'
    });
    scenarios.push({
        scenarioType: 'balanced',
        itemAssignments: balancedAssignments,
        storesUsed: getUniqueStores(balancedAssignments),
        description: 'Balanced cost vs time optimization'
    });
    
    // Scenario 4: Store count optimization (minimize number of stores)
    const storeCountOptimizedAssignments = assignItemsToStores(matchedItems, availableStores, {
        ...preferences,
        optimizationType: 'store-count'
    });
    scenarios.push({
        scenarioType: 'store-count-optimized',
        itemAssignments: storeCountOptimizedAssignments,
        storesUsed: getUniqueStores(storeCountOptimizedAssignments),
        description: 'Optimized to minimize number of stores visited'
    });
    
    return scenarios;
}

// Select the best scenario based on user preferences
function selectBestScenario(scenarios, preferences) {
    let bestScenario = scenarios[0];
    let bestScore = -1;
    
    for (let scenario of scenarios) {
        const score = calculateScenarioScore(scenario, preferences);
        if (score > bestScore) {
            bestScore = score;
            bestScenario = scenario;
        }
    }
    
    return bestScenario;
}

// Calculate a score for a scenario based on user preferences
function calculateScenarioScore(scenario, preferences) {
    // Calculate costs and times for this scenario
    const costAnalysis = calculateCosts(scenario.itemAssignments, preferences);
    const timeAnalysis = calculateTimes(scenario.itemAssignments, preferences);
    
    // Normalize costs and times to 0-1 scale for comparison
    const normalizedCost = 1 / (1 + costAnalysis.totalCost / 100); // Lower cost = higher score
    const normalizedTime = 1 / (1 + timeAnalysis.totalTime / 120); // Lower time = higher score (2 hours max)
    const normalizedStoreCount = 1 / (1 + scenario.storesUsed.length / 5); // Fewer stores = higher score
    
    // Weighted scoring based on optimization type
    let finalScore;
    switch (preferences.optimizationType) {
        case 'cost':
            finalScore = 0.6 * normalizedCost + 0.2 * normalizedTime + 0.2 * normalizedStoreCount;
            break;
        case 'time':
            finalScore = 0.2 * normalizedCost + 0.6 * normalizedTime + 0.2 * normalizedStoreCount;
            break;
        case 'balanced':
            finalScore = 0.4 * normalizedCost + 0.4 * normalizedTime + 0.2 * normalizedStoreCount;
            break;
        default:
            finalScore = 0.4 * normalizedCost + 0.4 * normalizedTime + 0.2 * normalizedStoreCount;
    }
    
    return finalScore;
}

// Generate comparison data for all scenarios
function generateScenarioComparison(scenarios) {
    const comparison = [];
    
    for (let scenario of scenarios) {
        const costAnalysis = calculateCosts(scenario.itemAssignments, {
            fuelCost: 0.15,
            maxStores: 5,
            maxDistance: 25,
            optimizationType: 'balanced'
        });
        const timeAnalysis = calculateTimes(scenario.itemAssignments, {
            fuelCost: 0.15,
            maxStores: 5,
            maxDistance: 25,
            optimizationType: 'balanced'
        });
        
        comparison.push({
            scenarioType: scenario.scenarioType,
            description: scenario.description,
            totalCost: costAnalysis.totalCost,
            totalTime: timeAnalysis.totalTime,
            storeCount: scenario.storesUsed.length,
            groceryCost: costAnalysis.groceryCost,
            fuelCost: costAnalysis.fuelCost,
            savings: costAnalysis.savings
        });
    }
    
    return comparison;
}

// Filter stores by maximum distance (simplified straight-line calculation)
function filterStoresByDistance(maxDistance) {
    // For MVP, use center of Rockford as reference point
    const centerLat = 42.2833;
    const centerLng = -89.0000;
    
    return stores.filter(store => {
        const distance = calculateDistance(centerLat, centerLng, store.coordinates.lat, store.coordinates.lng);
        return distance <= maxDistance;
    });
}

// Calculate distance between two points (Haversine formula)
function calculateDistance(lat1, lng1, lat2, lng2) {
    const R = 3959; // Earth's radius in miles
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLng = (lng2 - lng1) * Math.PI / 180;
    const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
              Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
              Math.sin(dLng/2) * Math.sin(dLng/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
}

// Assign items to stores using greedy algorithm
function assignItemsToStores(matchedItems, availableStores, preferences) {
    const assignments = [];
    
    for (let item of matchedItems) {
        if (!item.matched) {
            // Item not found in catalog - assign to first available store
            assignments.push({
                item,
                store: availableStores[0],
                price: 0,
                available: false,
                note: 'Product not in catalog'
            });
            continue;
        }
        
        // Find best store for this item
        const bestStore = findBestStoreForItem(item, availableStores, preferences);
        
        if (bestStore) {
            const price = calculateItemPrice(item, bestStore);
            assignments.push({
                item,
                store: bestStore,
                price,
                available: true,
                note: 'Available'
            });
        } else {
            // No suitable store found
            assignments.push({
                item,
                store: null,
                price: 0,
                available: false,
                note: 'No suitable store found'
            });
        }
    }
    
    return assignments;
}

// Find the best store for a specific item
function findBestStoreForItem(item, availableStores, preferences) {
    let bestStore = null;
    let bestScore = -1;
    
    for (let store of availableStores) {
        const score = calculateStoreScore(item, store, preferences);
        if (score > bestScore) {
            bestScore = score;
            bestStore = store;
        }
    }
    
    return bestStore;
}

// Calculate store score for an item (higher is better)
function calculateStoreScore(item, store, preferences) {
    const product = item.product;
    if (!product) return -1;
    
    // Check availability
    const availability = product.availability[store.id] || 0;
    if (availability < 0.5) return -1; // Skip stores with low availability
    
    // Calculate price score (lower price = higher score)
    const basePrice = product.basePrice;
    const storePriceIndex = store.avgPriceIndex;
    const estimatedPrice = basePrice * storePriceIndex;
    const priceScore = 1 / (1 + estimatedPrice); // Higher score for lower prices
    
    // Calculate distance score (closer = higher score)
    const centerLat = 42.2833;
    const centerLng = -89.0000;
    const distance = calculateDistance(centerLat, centerLng, store.coordinates.lat, store.coordinates.lng);
    const distanceScore = 1 / (1 + distance);
    
    // Calculate store efficiency score (faster shopping = higher score)
    const shoppingTimeScore = 1 / (1 + store.avgShoppingTime / 60); // Normalize to hours
    
    // Weighted combination based on optimization type
    let finalScore;
    switch (preferences.optimizationType) {
        case 'cost':
            finalScore = 0.6 * priceScore + 0.2 * distanceScore + 0.2 * shoppingTimeScore;
            break;
        case 'time':
            finalScore = 0.2 * priceScore + 0.5 * distanceScore + 0.3 * shoppingTimeScore;
            break;
        case 'balanced':
            finalScore = 0.4 * priceScore + 0.3 * distanceScore + 0.3 * shoppingTimeScore;
            break;
        case 'store-count':
            // For store count optimization, prioritize stores that can handle more items
            // and have good availability across multiple product categories
            const storeCapacityScore = 1 / (1 + (1 - store.avgPriceIndex)); // Lower price index = higher capacity
            finalScore = 0.4 * storeCapacityScore + 0.3 * availability + 0.2 * distanceScore + 0.1 * priceScore;
            break;
        default:
            finalScore = 0.4 * priceScore + 0.3 * distanceScore + 0.3 * shoppingTimeScore;
    }
    
    // Apply availability multiplier
    return finalScore * availability;
}

// Calculate price for an item at a specific store
function calculateItemPrice(item, store) {
    const product = item.product;
    if (!product) return 0;
    
    const basePrice = product.basePrice;
    const storePriceIndex = store.avgPriceIndex;
    const priceVariation = product.priceVariation;
    
    // Add some randomness to simulate real-world price variation
    const variation = (Math.random() - 0.5) * priceVariation;
    const finalPrice = basePrice * storePriceIndex * (1 + variation);
    
    return Math.max(0.01, finalPrice * item.quantity); // Ensure positive price
}

// Calculate total costs for the shopping trip
function calculateCosts(itemAssignments, preferences) {
    let groceryCost = 0;
    let fuelCost = 0;
    
    // Calculate grocery costs
    for (let assignment of itemAssignments) {
        if (assignment.available && assignment.price > 0) {
            groceryCost += assignment.price;
        }
    }
    
    // Calculate fuel costs using enhanced fuel cost model
    const uniqueStores = getUniqueStores(itemAssignments);
    if (uniqueStores.length > 1) {
        const optimizedRoute = calculateOptimizedRoute(uniqueStores);
        const routeDistance = calculateTotalRouteDistance(optimizedRoute);
        fuelCost = calculateFuelCost(routeDistance, preferences);
    }
    
    const totalCost = groceryCost + fuelCost;
    
    // Calculate savings vs single store with fuel costs
    const singleStoreCost = calculateSingleStoreCost(itemAssignments, preferences);
    const savings = Math.max(0, singleStoreCost - totalCost);
    
    return {
        groceryCost: Math.round(groceryCost * 100) / 100,
        fuelCost: Math.round(fuelCost * 100) / 100,
        totalCost: Math.round(totalCost * 100) / 100,
        savings: Math.round(savings * 100) / 100,
        fuelBreakdown: getFuelCostBreakdown(uniqueStores, preferences)
    };
}

// Enhanced fuel cost calculation with multiple factors
function calculateFuelCost(routeDistance, preferences) {
    const baseFuelCost = routeDistance * preferences.fuelCost;
    
    // Additional factors for more realistic fuel costs
    let totalFuelCost = baseFuelCost;
    
    // Add traffic factor (higher fuel consumption in city driving)
    const trafficFactor = 1.15; // 15% increase for city driving
    totalFuelCost *= trafficFactor;
    
    // Add weather factor (if we had weather data, this would be dynamic)
    const weatherFactor = 1.05; // 5% increase for typical conditions
    totalFuelCost *= weatherFactor;
    
    // Add vehicle efficiency factor (user could input their MPG in future)
    const vehicleEfficiency = 1.0; // Default to 1.0 for MVP
    
    // Add parking and toll costs (simplified for MVP)
    const parkingCost = calculateParkingCost(preferences);
    const tollCost = calculateTollCost(routeDistance);
    
    return totalFuelCost + parkingCost + tollCost;
}

// Calculate parking costs based on number of stores
function calculateParkingCost(preferences) {
    // Most grocery stores have free parking, but some may have fees
    // For MVP, assume 1 in 4 stores has $2 parking fee
    const storesWithParkingFees = Math.ceil(preferences.maxStores / 4);
    return storesWithParkingFees * 2.0;
}

// Calculate toll costs based on route distance
function calculateTollCost(routeDistance) {
    // For MVP, assume toll roads on longer routes
    // Rockford area has some toll roads for longer distances
    if (routeDistance > 30) {
        return 3.50; // Typical toll for longer routes
    } else if (routeDistance > 15) {
        return 1.75; // Smaller toll for medium routes
    }
    return 0; // No tolls for short routes
}

// Calculate single store cost including fuel
function calculateSingleStoreCost(itemAssignments, preferences) {
    let groceryCost = 0;
    
    // Calculate grocery costs assuming single store (average pricing)
    for (let assignment of itemAssignments) {
        if (assignment.available && assignment.item.product) {
            const basePrice = assignment.item.product.basePrice;
            const quantity = assignment.item.quantity;
            // Assume single store has 1.0 price index (average pricing)
            groceryCost += basePrice * quantity;
        }
    }
    
    // Add fuel cost for single store trip (typically shorter)
    const singleStoreDistance = 15; // Assume 15 miles round trip for single store
    const singleStoreFuelCost = calculateFuelCost(singleStoreDistance, preferences);
    
    return groceryCost + singleStoreFuelCost;
}

// Get detailed fuel cost breakdown for display
function getFuelCostBreakdown(uniqueStores, preferences) {
    if (uniqueStores.length <= 1) {
        return {
            baseFuelCost: 0,
            trafficFactor: 0,
            weatherFactor: 0,
            parkingCost: 0,
            tollCost: 0,
            totalFuelCost: 0
        };
    }
    
    const optimizedRoute = calculateOptimizedRoute(uniqueStores);
    const routeDistance = calculateTotalRouteDistance(optimizedRoute);
    
    const baseFuelCost = routeDistance * preferences.fuelCost;
    const trafficFactor = baseFuelCost * 0.15;
    const weatherFactor = (baseFuelCost + trafficFactor) * 0.05;
    const parkingCost = calculateParkingCost(preferences);
    const tollCost = calculateTollCost(routeDistance);
    const totalFuelCost = baseFuelCost + trafficFactor + weatherFactor + parkingCost + tollCost;
    
    return {
        baseFuelCost: Math.round(baseFuelCost * 100) / 100,
        trafficFactor: Math.round(trafficFactor * 100) / 100,
        weatherFactor: Math.round(weatherFactor * 100) / 100,
        parkingCost: Math.round(parkingCost * 100) / 100,
        tollCost: Math.round(tollCost * 100) / 100,
        totalFuelCost: Math.round(totalFuelCost * 100) / 100
    };
}

// Calculate total time for the shopping trip
function calculateTimes(itemAssignments, preferences) {
    const uniqueStores = getUniqueStores(itemAssignments);
    
    if (uniqueStores.length === 0) {
        return {
            totalTime: 0,
            storesCount: 0
        };
    }
    
    // Calculate shopping time
    let totalTime = 0;
    for (let store of uniqueStores) {
        totalTime += store.avgShoppingTime;
    }
    
    // Add travel time based on optimized route
    if (uniqueStores.length > 1) {
        const optimizedRoute = calculateOptimizedRoute(uniqueStores);
        const routeDistance = calculateTotalRouteDistance(optimizedRoute);
        
        // Estimate travel time: 30 mph average speed
        const travelTimeMinutes = (routeDistance / 30) * 60;
        totalTime += travelTimeMinutes;
    }
    
    return {
        totalTime: Math.round(totalTime),
        storesCount: uniqueStores.length
    };
}

// Get unique stores from assignments
function getUniqueStores(itemAssignments) {
    const storeIds = new Set();
    const uniqueStores = [];
    
    for (let assignment of itemAssignments) {
        if (assignment.store && !storeIds.has(assignment.store.id)) {
            storeIds.add(assignment.store.id);
            uniqueStores.push(assignment.store);
        }
    }
    
    return uniqueStores;
}

// Display optimization results in the UI
function displayOptimizationResults(result) {
    // Update summary cards
    document.getElementById('totalCost').textContent = `$${result.totalCost}`;
    document.getElementById('totalTime').textContent = `${result.totalTime} min`;
    document.getElementById('fuelCostTotal').textContent = `$${result.fuelCost}`;
    document.getElementById('savings').textContent = `$${result.savings}`;
    
    // Create store breakdown
    const storeBreakdown = createStoreBreakdown(result);
    document.getElementById('storeBreakdown').innerHTML = storeBreakdown;
    
    // Create route information
    const routeInfo = createRouteInfo(result);
    document.getElementById('routeInfo').innerHTML = routeInfo;
    
    // Create map visualization
    createMapVisualization(result);
    
    // Show results section
    resultsSection.style.display = 'block';
    
    // Store current optimization for reference
    currentOptimization = result;
}

// Create store-by-store breakdown
function createStoreBreakdown(result) {
    if (!result.storesUsed || result.storesUsed.length === 0) {
        return '<p class="text-center">No stores assigned</p>';
    }
    
    let html = '';
    
    for (let store of result.storesUsed) {
        const storeItems = result.itemAssignments.filter(assignment => 
            assignment.store && assignment.store.id === store.id
        );
        
        const storeTotal = storeItems.reduce((sum, assignment) => 
            sum + (assignment.price || 0), 0
        );
        
        html += `
            <div class="store-card" style="border: 1px solid #e2e8f0; border-radius: 8px; padding: 20px; margin-bottom: 20px; background: #f8fafc;">
                <h4 style="margin: 0 0 15px 0; color: #2d3748; font-size: 1.2rem;">${store.name}</h4>
                <p style="margin: 0 0 10px 0; color: #4a5568; font-size: 0.9rem;">
                    <strong>Address:</strong> ${store.address}<br>
                    <strong>Total Cost:</strong> $${Math.round(storeTotal * 100) / 100}<br>
                    <strong>Shopping Time:</strong> ${store.avgShoppingTime} min
                </p>
                <div class="store-items">
                    <h5 style="margin: 15px 0 10px 0; color: #4a5568;">Items to buy:</h5>
                    <ul style="margin: 0; padding-left: 20px; color: #4a5568;">
        `;
        
        for (let assignment of storeItems) {
            if (assignment.available) {
                html += `<li>${assignment.item.quantity} ${assignment.item.unit} ${assignment.item.name} - $${Math.round(assignment.price * 100) / 100}</li>`;
            } else {
                html += `<li style="color: #e53e3e;">${assignment.item.originalText} - ${assignment.note}</li>`;
            }
        }
        
        html += `
                    </ul>
                </div>
            </div>
        `;
    }
    
    return html;
}

// Create route information
function createRouteInfo(result) {
    if (!result.storesUsed || result.storesUsed.length === 0) {
        return '<p class="text-center">No route information available</p>';
    }
    
    // Calculate optimized route
    const optimizedRoute = calculateOptimizedRoute(result.storesUsed);
    const totalDistance = calculateTotalRouteDistance(optimizedRoute);
    const totalTravelTime = calculateTotalTravelTime(optimizedRoute);
    
    let html = '<div class="route-summary" style="margin-bottom: 20px;">';
    html += `<p><strong>Total Stores:</strong> ${result.storesUsed.length}</p>`;
    html += `<p><strong>Total Distance:</strong> ${Math.round(totalDistance * 10) / 10} miles</p>`;
    html += `<p><strong>Total Travel Time:</strong> ${Math.round(totalTravelTime)} min</p>`;
    html += '</div>';
    
    // Add scenario comparison if available
    if (result.scenarioComparison && result.scenarioComparison.length > 0) {
        html += createScenarioComparison(result.scenarioComparison, result.selectedScenario);
    }
    
    // Add fuel cost breakdown if available
    if (result.fuelBreakdown && result.fuelBreakdown.totalFuelCost > 0) {
        html += '<div class="fuel-breakdown" style="margin-bottom: 20px; padding: 15px; background: #f0f9ff; border-radius: 8px; border: 1px solid #bae6fd;">';
        html += '<h4 style="margin: 0 0 15px 0; color: #0369a1;">Fuel Cost Breakdown</h4>';
        html += `<p style="margin: 5px 0; color: #0c4a6e;"><strong>Base Fuel Cost:</strong> $${result.fuelBreakdown.baseFuelCost}</p>`;
        html += `<p style="margin: 5px 0; color: #0c4a6e;"><strong>Traffic Factor (+15%):</strong> $${result.fuelBreakdown.trafficFactor}</p>`;
        html += `<p style="margin: 5px 0; color: #0c4a6e;"><strong>Weather Factor (+5%):</strong> $${result.fuelBreakdown.weatherFactor}</p>`;
        html += `<p style="margin: 5px 0; color: #0c4a6e;"><strong>Parking Costs:</strong> $${result.fuelBreakdown.parkingCost}</p>`;
        html += `<p style="margin: 5px 0; color: #0c4a6e;"><strong>Toll Costs:</strong> $${result.fuelBreakdown.tollCost}</p>`;
        html += `<p style="margin: 10px 0 0 0; color: #0369a1; font-weight: 600;"><strong>Total Fuel Cost:</strong> $${result.fuelBreakdown.totalFuelCost}</p>`;
        html += '</div>';
    }
    
    if (result.storesUsed.length > 1) {
        html += '<div class="route-suggestions">';
        html += '<h4 style="margin: 15px 0 10px 0; color: #2d3748;">Optimized Route:</h4>';
        html += '<ol style="margin: 0; padding-left: 20px; color: #4a5568;">';
        
        for (let i = 0; i < optimizedRoute.length; i++) {
            const store = optimizedRoute[i];
            const distanceFromPrevious = i === 0 ? 0 : calculateDistance(
                optimizedRoute[i-1].coordinates.lat, 
                optimizedRoute[i-1].coordinates.lng,
                store.coordinates.lat, 
                store.coordinates.lng
            );
            
            html += `<li><strong>${store.name}</strong> - ${store.address}`;
            if (i > 0) {
                html += ` <span style="color: #718096; font-size: 0.9rem;">(${Math.round(distanceFromPrevious * 10) / 10} miles from previous)</span>`;
            }
            html += '</li>';
        }
        
        html += '</ol>';
        html += '<p style="margin-top: 15px; color: #718096; font-size: 0.9rem;">Note: This is an optimized route using straight-line distances. Use your preferred navigation app for actual driving directions.</p>';
        html += '</div>';
    }
    
    return html;
}

// Create scenario comparison display
function createScenarioComparison(scenarioComparison, selectedScenario) {
    if (!scenarioComparison || scenarioComparison.length === 0) {
        return '';
    }
    
    let html = '<div class="scenario-comparison" style="margin-bottom: 30px; padding: 20px; background: #f7fafc; border-radius: 8px; border: 1px solid #e2e8f0;">';
    html += '<h4 style="margin: 0 0 20px 0; color: #2d3748; text-align: center;">Optimization Scenario Comparison</h4>';
    html += '<p style="margin: 0 0 20px 0; color: #4a5568; text-align: center; font-size: 0.9rem;">Compare different optimization approaches for your shopping trip</p>';
    
    // Create comparison table
    html += '<div class="comparison-table" style="overflow-x: auto;">';
    html += '<table style="width: 100%; border-collapse: collapse; font-size: 0.9rem;">';
    
    // Table header
    html += '<thead>';
    html += '<tr style="background: #edf2f7;">';
    html += '<th style="padding: 12px; text-align: left; border-bottom: 2px solid #cbd5e0; color: #2d3748;">Scenario</th>';
    html += '<th style="padding: 12px; text-align: center; border-bottom: 2px solid #cbd5e0; color: #2d3748;">Total Cost</th>';
    html += '<th style="padding: 12px; text-align: center; border-bottom: 2px solid #cbd5e0; color: #2d3748;">Total Time</th>';
    html += '<th style="padding: 12px; text-align: center; border-bottom: 2px solid #cbd5e0; color: #2d3748;">Stores</th>';
    html += '<th style="padding: 12px; text-align: center; border-bottom: 2px solid #cbd5e0; color: #2d3748;">Savings</th>';
    html += '</tr>';
    html += '</thead>';
    
    // Table body
    html += '<tbody>';
    for (let scenario of scenarioComparison) {
        const isSelected = scenario.scenarioType === selectedScenario;
        const rowStyle = isSelected ? 'background: #e6fffa; border-left: 4px solid #38b2ac;' : '';
        
        html += `<tr style="${rowStyle}">`;
        html += `<td style="padding: 12px; border-bottom: 1px solid #e2e8f0; color: #2d3748;">`;
        html += `<strong>${scenario.description}</strong>`;
        if (isSelected) {
            html += ' <span style="color: #38b2ac; font-size: 0.8rem;">(SELECTED)</span>';
        }
        html += '</td>';
        html += `<td style="padding: 12px; text-align: center; border-bottom: 1px solid #e2e8f0; color: #2d3748; font-weight: 600;">$${scenario.totalCost}</td>`;
        html += `<td style="padding: 12px; text-align: center; border-bottom: 1px solid #e2e8f0; color: #2d3748;">${scenario.totalTime} min</td>`;
        html += `<td style="padding: 12px; text-align: center; border-bottom: 1px solid #e2e8f0; color: #2d3748;">${scenario.storeCount}</td>`;
        html += `<td style="padding: 12px; text-align: center; border-bottom: 1px solid #e2e8f0; color: #2d3748; font-weight: 600;">$${scenario.savings}</td>`;
        html += '</tr>';
    }
    html += '</tbody>';
    html += '</table>';
    html += '</div>';
    
    // Add insights
    html += '<div class="scenario-insights" style="margin-top: 20px; padding: 15px; background: #fff; border-radius: 6px; border: 1px solid #e2e8f0;">';
    html += '<h5 style="margin: 0 0 10px 0; color: #2d3748;">Key Insights:</h5>';
    
    // Find best cost scenario
    const bestCost = scenarioComparison.reduce((min, s) => s.totalCost < min.totalCost ? s : min);
    const bestTime = scenarioComparison.reduce((min, s) => s.totalTime < min.totalTime ? s : min);
    const bestSavings = scenarioComparison.reduce((max, s) => s.savings > max.savings ? s : max);
    
    html += '<ul style="margin: 0; padding-left: 20px; color: #4a5568; font-size: 0.9rem;">';
    html += `<li><strong>Best Cost:</strong> ${bestCost.description} ($${bestCost.totalCost})</li>`;
    html += `<li><strong>Fastest Trip:</strong> ${bestTime.description} (${bestTime.totalTime} min)</li>`;
    html += `<li><strong>Most Savings:</strong> ${bestSavings.description} ($${bestSavings.savings})</li>`;
    html += '</ul>';
    html += '</div>';
    
    html += '</div>';
    
    return html;
}

// Calculate optimized route using nearest neighbor algorithm
function calculateOptimizedRoute(stores) {
    if (stores.length <= 1) return stores;
    
    // Start from center of Rockford
    const centerLat = 42.2833;
    const centerLng = -89.0000;
    
    // Find closest store to start
    let currentStore = null;
    let minDistance = Infinity;
    
    for (let store of stores) {
        const distance = calculateDistance(centerLat, centerLng, store.coordinates.lat, store.coordinates.lng);
        if (distance < minDistance) {
            minDistance = distance;
            currentStore = store;
        }
    }
    
    // Build route using nearest neighbor
    const route = [currentStore];
    const unvisited = stores.filter(store => store.id !== currentStore.id);
    
    while (unvisited.length > 0) {
        let nearestStore = null;
        let nearestDistance = Infinity;
        
        for (let store of unvisited) {
            const distance = calculateDistance(
                currentStore.coordinates.lat, 
                currentStore.coordinates.lng,
                store.coordinates.lat, 
                store.coordinates.lng
            );
            
            if (distance < nearestDistance) {
                nearestDistance = distance;
                nearestStore = store;
            }
        }
        
        if (nearestStore) {
            route.push(nearestStore);
            currentStore = nearestStore;
            unvisited.splice(unvisited.indexOf(nearestStore), 1);
        }
    }
    
    return route;
}

// Calculate total distance of the route
function calculateTotalRouteDistance(route) {
    if (route.length <= 1) return 0;
    
    let totalDistance = 0;
    
    // Add distance from center to first store
    const centerLat = 42.2833;
    const centerLng = -89.0000;
    totalDistance += calculateDistance(
        centerLat, 
        centerLng, 
        route[0].coordinates.lat, 
        route[0].coordinates.lng
    );
    
    // Add distances between stores
    for (let i = 0; i < route.length - 1; i++) {
        totalDistance += calculateDistance(
            route[i].coordinates.lat, 
            route[i].coordinates.lng,
            route[i + 1].coordinates.lat, 
            route[i + 1].coordinates.lng
        );
    }
    
    // Add distance from last store back to center
    totalDistance += calculateDistance(
        route[route.length - 1].coordinates.lat, 
        route[route.length - 1].coordinates.lng,
        centerLat, 
        centerLng
    );
    
    return totalDistance;
}

// Calculate total travel time for the route
function calculateTotalTravelTime(route) {
    if (route.length <= 1) return 0;
    
    // Base travel time: 15 minutes per store transition
    const travelTime = (route.length - 1) * 15;
    
    // Add shopping time for each store
    const shoppingTime = route.reduce((total, store) => total + store.avgShoppingTime, 0);
    
    return travelTime + shoppingTime;
}

// Export functions for testing (if needed)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        parseGroceryList,
        parseGroceryItem,
        matchItemsToProducts,
        findBestProductMatch,
        calculateMatchScore
    };
}

// Create simple map visualization
function createMapVisualization(result) {
    if (!result.storesUsed || result.storesUsed.length === 0) {
        document.getElementById('mapVisualization').style.display = 'none';
        return;
    }
    
    const mapGrid = document.querySelector('.map-grid');
    if (!mapGrid) {
        console.error('Map grid element not found');
        return;
    }
    
    mapGrid.innerHTML = ''; // Clear existing map
    
    // Show map section
    document.getElementById('mapVisualization').style.display = 'block';
    
    // Wait a moment for the DOM to update, then create the map
    setTimeout(() => {
        createMapContent(result, mapGrid);
    }, 100);
}

// Separate function to create the actual map content
function createMapContent(result, mapGrid) {
    // Define map boundaries (Rockford area)
    const mapBounds = {
        minLat: 42.1,
        maxLat: 42.5,
        minLng: -89.2,
        maxLng: -88.8
    };
    
    // Map dimensions
    const mapWidth = mapGrid.offsetWidth;
    const mapHeight = mapGrid.offsetHeight;
    
    if (mapWidth === 0 || mapHeight === 0) {
        console.error('Map dimensions are zero, retrying...');
        setTimeout(() => createMapContent(result, mapGrid), 200);
        return;
    }
    
    // Convert coordinates to map pixels
    function coordToPixel(lat, lng) {
        const x = ((lng - mapBounds.minLng) / (mapBounds.maxLng - mapBounds.minLng)) * mapWidth;
        const y = ((mapBounds.maxLat - lat) / (mapBounds.maxLat - mapBounds.minLat)) * mapHeight;
        return { x, y };
    }
    
    // Add start point (Rockford center)
    const centerLat = 42.2833;
    const centerLng = -89.0000;
    const centerPixel = coordToPixel(centerLat, centerLng);
    
    const startMarker = document.createElement('div');
    startMarker.className = 'store-marker start-point';
    startMarker.style.left = centerPixel.x + 'px';
    startMarker.style.top = centerPixel.y + 'px';
    startMarker.title = 'Start/End Point (Rockford Center)';
    mapGrid.appendChild(startMarker);
    
    // Add store markers
    const optimizedRoute = calculateOptimizedRoute(result.storesUsed);
    
    for (let i = 0; i < optimizedRoute.length; i++) {
        const store = optimizedRoute[i];
        const pixel = coordToPixel(store.coordinates.lat, store.coordinates.lng);
        
        // Create store marker
        const marker = document.createElement('div');
        marker.className = 'store-marker';
        marker.style.left = pixel.x + 'px';
        marker.style.top = pixel.y + 'px';
        marker.title = `${store.name} - ${store.address}`;
        mapGrid.appendChild(marker);
        
        // Create store label
        const label = document.createElement('div');
        label.className = 'store-label';
        label.textContent = store.name;
        label.style.left = pixel.x + 'px';
        label.style.top = pixel.y + 'px';
        mapGrid.appendChild(label);
        
        // Add route lines between stores
        if (i > 0) {
            const prevStore = optimizedRoute[i - 1];
            const prevPixel = coordToPixel(prevStore.coordinates.lat, prevStore.coordinates.lng);
            
            const line = document.createElement('div');
            line.className = 'route-line';
            
            // Calculate line properties
            const dx = pixel.x - prevPixel.x;
            const dy = pixel.y - prevPixel.y;
            const distance = Math.sqrt(dx * dx + dy * dy);
            const angle = Math.atan2(dy, dx) * 180 / Math.PI;
            
            line.style.width = distance + 'px';
            line.style.left = prevPixel.x + 'px';
            line.style.top = prevPixel.y + 'px';
            line.style.transform = `rotate(${angle}deg)`;
            
            mapGrid.appendChild(line);
        }
    }
    
    // Add route from center to first store
    if (optimizedRoute.length > 0) {
        const firstStore = optimizedRoute[0];
        const firstPixel = coordToPixel(firstStore.coordinates.lat, firstStore.coordinates.lng);
        
        const line = document.createElement('div');
        line.className = 'route-line';
        
        const dx = firstPixel.x - centerPixel.x;
        const dy = firstPixel.y - centerPixel.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        const angle = Math.atan2(dy, dx) * 180 / Math.PI;
        
        line.style.width = distance + 'px';
        line.style.left = centerPixel.x + 'px';
        line.style.top = centerPixel.y + 'px';
        line.style.transform = `rotate(${angle}deg)`;
        
        mapGrid.appendChild(line);
    }
    
    // Add route from last store back to center
    if (optimizedRoute.length > 1) {
        const lastStore = optimizedRoute[optimizedRoute.length - 1];
        const lastPixel = coordToPixel(lastStore.coordinates.lat, lastStore.coordinates.lng);
        
        const line = document.createElement('div');
        line.className = 'route-line';
        
        const dx = centerPixel.x - lastPixel.x;
        const dy = centerPixel.y - lastPixel.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        const angle = Math.atan2(dy, dx) * 180 / Math.PI;
        
        line.style.width = distance + 'px';
        line.style.left = lastPixel.x + 'px';
        line.style.top = lastPixel.y + 'px';
        line.style.transform = `rotate(${angle}deg)`;
        
        mapGrid.appendChild(line);
    }
}
