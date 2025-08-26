/**
 * Product Substitution Engine
 * Handles finding alternative products when requested items are unavailable
 */

class SubstitutionEngine {
    constructor() {
        this.products = [];
        this.substitutionCache = new Map();
    }

    /**
     * Initialize the substitution engine with product data
     * @param {Array} products - Array of product objects
     */
    initialize(products) {
        this.products = products;
        this.buildSubstitutionIndex();
        console.log('SubstitutionEngine initialized with', products.length, 'products');
    }

    /**
     * Build an index of products by their substitution IDs for faster lookups
     */
    buildSubstitutionIndex() {
        this.substitutionIndex = new Map();
        
        for (const product of this.products) {
            if (product.substitutions && Array.isArray(product.substitutions)) {
                for (const subId of product.substitutions) {
                    if (!this.substitutionIndex.has(subId)) {
                        this.substitutionIndex.set(subId, []);
                    }
                    this.substitutionIndex.get(subId).push(product);
                }
            }
        }
        
        console.log('Built substitution index with', this.substitutionIndex.size, 'substitution groups');
    }

    /**
     * Find substitution products for a given product
     * @param {Object} originalProduct - The original product object
     * @param {Object} options - Substitution options
     * @returns {Array} Array of substitution products with scores
     */
    findSubstitutions(originalProduct, options = {}) {
        if (!originalProduct || !originalProduct.substitutions) {
            return [];
        }

        const {
            maxPrice = originalProduct.basePrice * 1.5, // Allow up to 50% price increase
            maxDistance = 50,
            dietaryRestrictions = {},
            brandPreference = null,
            categoryPreference = null
        } = options;

        const substitutions = [];
        const seenIds = new Set();

        // Find direct substitutions
        for (const subId of originalProduct.substitutions) {
            const subProducts = this.substitutionIndex.get(subId) || [];
            
            for (const subProduct of subProducts) {
                if (subProduct.id === originalProduct.id) continue; // Skip self
                if (seenIds.has(subProduct.id)) continue; // Skip duplicates
                
                const score = this.calculateSubstitutionScore(
                    originalProduct, 
                    subProduct, 
                    options
                );
                
                if (score > 0.3) { // Minimum substitution score
                    substitutions.push({
                        product: subProduct,
                        score: score,
                        reason: this.getSubstitutionReason(originalProduct, subProduct),
                        priceDifference: subProduct.basePrice - originalProduct.basePrice,
                        priceRatio: subProduct.basePrice / originalProduct.basePrice
                    });
                    seenIds.add(subProduct.id);
                }
            }
        }

        // Find similar products by category and characteristics
        const similarProducts = this.findSimilarProducts(originalProduct, options);
        for (const similar of similarProducts) {
            if (seenIds.has(similar.product.id)) continue;
            
            substitutions.push({
                product: similar.product,
                score: similar.score * 0.8, // Slightly lower score for similar vs direct substitutions
                reason: `Similar ${similar.product.category} product`,
                priceDifference: similar.product.basePrice - originalProduct.basePrice,
                priceRatio: similar.product.basePrice / originalProduct.basePrice
            });
            seenIds.add(similar.product.id);
        }

        // Sort by score (highest first) and filter by price constraints
        return substitutions
            .filter(sub => sub.product.basePrice <= maxPrice)
            .sort((a, b) => b.score - a.score)
            .slice(0, 5); // Return top 5 substitutions
    }

    /**
     * Find similar products based on category and characteristics
     * @param {Object} originalProduct - The original product
     * @param {Object} options - Search options
     * @returns {Array} Array of similar products with scores
     */
    findSimilarProducts(originalProduct, options = {}) {
        const {
            dietaryRestrictions = {},
            brandPreference = null
        } = options;

        const similar = [];
        const category = originalProduct.category;
        const basePrice = originalProduct.basePrice;

        for (const product of this.products) {
            if (product.id === originalProduct.id) continue;
            if (product.category !== category) continue;

            let score = 0.5; // Base similarity score for same category

            // Price similarity (closer price = higher score)
            const priceDiff = Math.abs(product.basePrice - basePrice);
            const priceScore = Math.max(0, 1 - (priceDiff / basePrice));
            score += priceScore * 0.3;

            // Brand preference
            if (brandPreference && product.brand === brandPreference) {
                score += 0.2;
            }

            // Dietary compatibility
            if (product.dietary && Object.keys(dietaryRestrictions).length > 0) {
                const dietaryScore = this.calculateDietaryCompatibility(
                    product.dietary, 
                    dietaryRestrictions
                );
                score += dietaryScore * 0.2;
            }

            // Size similarity
            if (product.size === originalProduct.size) {
                score += 0.1;
            }

            if (score > 0.4) {
                similar.push({ product, score });
            }
        }

        return similar.sort((a, b) => b.score - a.score).slice(0, 3);
    }

    /**
     * Calculate how well a substitution product matches the original
     * @param {Object} original - Original product
     * @param {Object} substitution - Substitution product
     * @param {Object} options - Substitution options
     * @returns {number} Score between 0 and 1
     */
    calculateSubstitutionScore(original, substitution, options = {}) {
        let score = 0.5; // Base score

        // Category match
        if (substitution.category === original.category) {
            score += 0.2;
        }

        // Price compatibility
        const priceRatio = substitution.basePrice / original.basePrice;
        if (priceRatio <= 1.2) { // Within 20% of original price
            score += 0.2;
        } else if (priceRatio <= 1.5) { // Within 50% of original price
            score += 0.1;
        }

        // Size compatibility
        if (substitution.size === original.size) {
            score += 0.1;
        }

        // Brand preference
        if (options.brandPreference && substitution.brand === options.brandPreference) {
            score += 0.1;
        }

        // Dietary compatibility
        if (substitution.dietary && options.dietaryRestrictions) {
            const dietaryScore = this.calculateDietaryCompatibility(
                substitution.dietary, 
                options.dietaryRestrictions
            );
            score += dietaryScore * 0.1;
        }

        return Math.min(1.0, score);
    }

    /**
     * Calculate dietary compatibility score
     * @param {Object} productDietary - Product's dietary properties
     * @param {Object} userDietary - User's dietary restrictions
     * @returns {number} Score between 0 and 1
     */
    calculateDietaryCompatibility(productDietary, userDietary) {
        let score = 0;
        let totalChecks = 0;

        for (const [restriction, required] of Object.entries(userDietary)) {
            if (required && productDietary[restriction]) {
                score += 1;
            }
            totalChecks++;
        }

        return totalChecks > 0 ? score / totalChecks : 0;
    }

    /**
     * Get a human-readable reason for the substitution
     * @param {Object} original - Original product
     * @param {Object} substitution - Substitution product
     * @returns {string} Reason text
     */
    getSubstitutionReason(original, substitution) {
        if (substitution.category !== original.category) {
            return `Alternative ${substitution.category} product`;
        }
        
        if (substitution.brand !== original.brand) {
            return `Alternative ${substitution.brand} brand`;
        }
        
        if (substitution.size !== original.size) {
            return `Alternative size: ${substitution.size}`;
        }
        
        return 'Similar product';
    }

    /**
     * Check if a product is available at a specific store
     * @param {Object} product - Product to check
     * @param {string} storeId - Store ID to check
     * @param {number} threshold - Availability threshold (0-1)
     * @returns {boolean} Whether product is available
     */
    isProductAvailable(product, storeId, threshold = 0.3) {
        if (!product.availability || !product.availability[storeId]) {
            return false;
        }
        return product.availability[storeId] >= threshold;
    }

    /**
     * Find substitutions for unavailable products at specific stores
     * @param {Array} unavailableItems - Array of items that are unavailable
     * @param {Array} availableStores - Array of store IDs to consider
     * @param {Object} options - Substitution options
     * @returns {Object} Map of item ID to substitution suggestions
     */
    findStoreSubstitutions(unavailableItems, availableStores, options = {}) {
        const substitutions = {};

        for (const item of unavailableItems) {
            if (!item.product) continue;

            const itemSubstitutions = this.findSubstitutions(item.product, options);
            
            // Filter substitutions to only include products available at the stores
            const availableSubstitutions = itemSubstitutions.filter(sub => {
                return availableStores.some(storeId => 
                    this.isProductAvailable(sub.product, storeId, 0.3)
                );
            });

            if (availableSubstitutions.length > 0) {
                substitutions[item.product.id] = {
                    original: item.product,
                    suggestions: availableSubstitutions,
                    bestOption: availableSubstitutions[0]
                };
            }
        }

        return substitutions;
    }

    /**
     * Get substitution statistics for reporting
     * @returns {Object} Statistics about available substitutions
     */
    getSubstitutionStatistics() {
        let totalProducts = 0;
        let productsWithSubstitutions = 0;
        let totalSubstitutions = 0;

        for (const product of this.products) {
            totalProducts++;
            if (product.substitutions && product.substitutions.length > 0) {
                productsWithSubstitutions++;
                totalSubstitutions += product.substitutions.length;
            }
        }

        return {
            totalProducts,
            productsWithSubstitutions,
            totalSubstitutions,
            averageSubstitutionsPerProduct: productsWithSubstitutions > 0 ? 
                (totalSubstitutions / productsWithSubstitutions).toFixed(1) : 0
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { SubstitutionEngine };
}
