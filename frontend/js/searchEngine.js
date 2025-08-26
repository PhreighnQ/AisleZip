/**
 * SearchEngine - Fuzzy search and autocomplete for grocery items
 * Provides intelligent search with typo tolerance and smart suggestions
 */

class SearchEngine {
    constructor() {
        this.products = [];
        this.searchIndex = new Map();
        this.categories = new Set();
        this.brands = new Set();
        this.searchHistory = new Map();
        this.maxHistorySize = 100;
        this.fuzzyThreshold = 0.6;
        this.maxSuggestions = 8;
        this.currentCategoryFilter = 'all'; // Track current category filter
        this.currentPriceRangeFilter = { min: 0, max: Infinity };
        this.currentBrandFilter = 'all';
        this.currentAvailabilityFilter = 'all';
        this.currentDietaryFilters = {
            glutenFree: false,
            vegan: false,
            vegetarian: false,
            dairyFree: false,
            organic: false,
            nonGMO: false
        };
        this.priceRanges = [];
        console.log('SearchEngine initialized');
    }

    /**
     * Initialize the search engine with product data
     * @param {Array} products - Array of product objects
     */
    initialize(products) {
        console.log('SearchEngine.initialize() called with productsData:', products);
        if (!products || !Array.isArray(products)) {
            console.error('SearchEngine.initialize(): products is not an array:', products);
            return;
        }
        console.log('SearchEngine.initialize(): Setting products array with length:', products.length);
        this.products = products;
        this.buildSearchIndex();
        this.extractCategoriesAndBrands();
        console.log('SearchEngine.initialize(): Final products array length:', this.products.length);
        console.log('SearchEngine initialization complete');
    }

    /**
     * Build a comprehensive search index for fast lookups
     */
    buildSearchIndex() {
        this.searchIndex.clear();
        
        this.products.forEach(product => {
            // Index by product name
            this.indexProduct(product.name, product, 'name');
            
            // Index by category
            this.indexProduct(product.category, product, 'category');
            
            // Index by brand if available
            if (product.brand) {
                this.indexProduct(product.brand, product, 'brand');
            }
            
            // Index by common synonyms/aliases
            if (product.synonyms) {
                product.synonyms.forEach(synonym => {
                    this.indexProduct(synonym, product, 'synonym');
                });
            }
            
            // Index by individual words for partial matching
            const words = product.name.toLowerCase().split(/\s+/);
            words.forEach(word => {
                if (word.length > 2) { // Only index words longer than 2 characters
                    this.indexProduct(word, product, 'word');
                }
            });
        });
        
        console.log('Search index built with', this.searchIndex.size, 'entries');
    }

    /**
     * Index a product under a specific search term
     * @param {string} term - Search term
     * @param {Object} product - Product object
     * @param {string} type - Type of indexing (name, category, brand, etc.)
     */
    indexProduct(term, product, type) {
        if (!term) return;
        
        const normalizedTerm = term.toLowerCase().trim();
        if (!this.searchIndex.has(normalizedTerm)) {
            this.searchIndex.set(normalizedTerm, []);
        }
        
        // Add product with metadata about how it was indexed
        const indexedProduct = {
            ...product,
            _indexType: type,
            _searchRelevance: this.calculateSearchRelevance(product, type)
        };
        
        this.searchIndex.get(normalizedTerm).push(indexedProduct);
    }

    /**
     * Calculate search relevance score for a product
     * @param {Object} product - Product object
     * @param {string} type - How the product was indexed
     * @returns {number} Relevance score (higher is better)
     */
    calculateSearchRelevance(product, type) {
        let score = 0;
        
        // Exact name matches are most relevant
        if (type === 'name') score += 100;
        // Category matches are moderately relevant
        else if (type === 'category') score += 50;
        // Brand matches are somewhat relevant
        else if (type === 'brand') score += 30;
        // Synonym matches are relevant
        else if (type === 'synonym') score += 40;
        // Word matches are least relevant
        else if (type === 'word') score += 10;
        
        // Popular products get a boost
        if (product.popularity) {
            score += product.popularity * 5;
        }
        
        // Recent products get a small boost
        if (product.lastUpdated) {
            const daysSinceUpdate = (Date.now() - new Date(product.lastUpdated)) / (1000 * 60 * 60 * 24);
            if (daysSinceUpdate < 30) score += 5;
        }
        
        return score;
    }

    /**
     * Extract unique categories and brands from products
     */
    extractCategoriesAndBrands() {
        this.categories.clear();
        this.brands.clear();
        
        this.products.forEach(product => {
            if (product.category) {
                this.categories.add(product.category);
            }
            if (product.brand) {
                this.brands.add(product.brand);
            }
        });
        
        console.log('Extracted', this.categories.size, 'categories and', this.brands.size, 'brands');
    }

    /**
     * Search for products with fuzzy matching
     * @param {string} query - Search query
     * @param {Object} options - Search options
     * @returns {Array} Array of search results with relevance scores
     */
    search(query, options = {}) {
        if (!query || query.trim().length === 0) {
            return this.getPopularProducts(options.limit || this.maxSuggestions);
        }

        const normalizedQuery = query.toLowerCase().trim();
        const results = new Map();
        
        // Track search for history
        this.recordSearch(normalizedQuery);
        
        // Direct index lookup (exact matches)
        if (this.searchIndex.has(normalizedQuery)) {
            this.searchIndex.get(normalizedQuery).forEach(product => {
                results.set(product.id, {
                    ...product,
                    _searchScore: product._searchRelevance + 1000, // Boost exact matches
                    _matchType: 'exact'
                });
            });
        }
        
        // Fuzzy matching for similar terms
        this.searchIndex.forEach((products, term) => {
            const similarity = this.calculateSimilarity(normalizedQuery, term);
            
            if (similarity >= this.fuzzyThreshold) {
                products.forEach(product => {
                    const existing = results.get(product.id);
                    const score = product._searchRelevance * similarity;
                    
                    if (!existing || score > existing._searchScore) {
                        results.set(product.id, {
                            ...product,
                            _searchScore: score,
                            _matchType: 'fuzzy',
                            _similarity: similarity
                        });
                    }
                });
            }
        });
        
        // Convert to array, sort by relevance, and limit results
        const searchResults = Array.from(results.values())
            .sort((a, b) => b._searchScore - a._searchScore)
            .slice(0, options.limit || this.maxSuggestions);
        
        // Apply category filter if set
        const filteredResults = this.filterByCategory(searchResults);
        
        console.log(`Search for "${query}" returned ${filteredResults.length} results (filtered from ${searchResults.length})`);
        return filteredResults;
    }

    /**
     * Calculate similarity between two strings using Levenshtein distance
     * @param {string} str1 - First string
     * @param {string} str2 - Second string
     * @returns {number} Similarity score (0-1, higher is more similar)
     */
    calculateSimilarity(str1, str2) {
        if (str1 === str2) return 1.0;
        if (str1.length === 0) return 0.0;
        if (str2.length === 0) return 0.0;
        
        const distance = this.levenshteinDistance(str1, str2);
        const maxLength = Math.max(str1.length, str2.length);
        
        return 1 - (distance / maxLength);
    }

    /**
     * Calculate Levenshtein distance between two strings
     * @param {string} str1 - First string
     * @param {string} str2 - Second string
     * @returns {number} Edit distance
     */
    levenshteinDistance(str1, str2) {
        const matrix = [];
        
        for (let i = 0; i <= str2.length; i++) {
            matrix[i] = [i];
        }
        
        for (let j = 0; j <= str1.length; j++) {
            matrix[0][j] = j;
        }
        
        for (let i = 1; i <= str2.length; i++) {
            for (let j = 1; j <= str1.length; j++) {
                if (str2.charAt(i - 1) === str1.charAt(j - 1)) {
                    matrix[i][j] = matrix[i - 1][j - 1];
                } else {
                    matrix[i][j] = Math.min(
                        matrix[i - 1][j - 1] + 1,
                        matrix[i][j - 1] + 1,
                        matrix[i - 1][j] + 1
                    );
                }
            }
        }
        
        return matrix[str2.length][str1.length];
    }

    /**
     * Get autocomplete suggestions for a partial query
     * @param {string} partialQuery - Partial search query
     * @param {Object} options - Options for suggestions
     * @returns {Array} Array of autocomplete suggestions
     */
    getAutocompleteSuggestions(partialQuery, options = {}) {
        if (!partialQuery || partialQuery.trim().length === 0) {
            return this.getPopularProducts(options.limit || this.maxSuggestions);
        }

        const normalizedQuery = partialQuery.toLowerCase().trim();
        const suggestions = new Map();
        
        // Find products that start with the query
        this.searchIndex.forEach((products, term) => {
            if (term.startsWith(normalizedQuery)) {
                products.forEach(product => {
                    if (!suggestions.has(product.id)) {
                        suggestions.set(product.id, {
                            ...product,
                            _suggestionType: 'prefix',
                            _suggestionText: product.name,
                            _searchScore: product._searchRelevance + 500
                        });
                    }
                });
            }
        });
        
        // Add category suggestions
        this.categories.forEach(category => {
            if (category.toLowerCase().startsWith(normalizedQuery)) {
                suggestions.set(`category_${category}`, {
                    id: `category_${category}`,
                    name: category,
                    type: 'category',
                    _suggestionType: 'category',
                    _suggestionText: `${category} (category)`,
                    _searchScore: 200
                });
            }
        });
        
        // Add brand suggestions
        this.brands.forEach(brand => {
            if (brand.toLowerCase().startsWith(normalizedQuery)) {
                suggestions.set(`brand_${brand}`, {
                    id: `brand_${brand}`,
                    name: brand,
                    type: 'brand',
                    _suggestionType: 'brand',
                    _suggestionText: `${brand} (brand)`,
                    _searchScore: 150
                });
            }
        });
        
        // Convert to array, sort by relevance, and limit results
        const autocompleteResults = Array.from(suggestions.values())
            .sort((a, b) => b._searchScore - a._searchScore)
            .slice(0, options.limit || this.maxSuggestions);
        
        // Apply category filter if set
        const filteredResults = this.filterByCategory(autocompleteResults);
        
        console.log(`Autocomplete for "${partialQuery}" returned ${filteredResults.length} suggestions (filtered from ${autocompleteResults.length})`);
        return filteredResults;
    }

    /**
     * Get popular products for default suggestions
     * @param {number} limit - Maximum number of products to return
     * @returns {Array} Array of popular products
     */
    getPopularProducts(limit = this.maxSuggestions) {
        console.log('SearchEngine.getPopularProducts() called with limit:', limit);
        console.log('SearchEngine.getPopularProducts(): this.products:', this.products);
        
        if (!this.products || !Array.isArray(this.products)) {
            console.error('SearchEngine.getPopularProducts(): products is not an array:', this.products);
            return [];
        }
        
        if (this.products.length === 0) {
            console.log('SearchEngine.getPopularProducts(): products array is empty');
            return [];
        }
        
        // Sort by popularity and return top results
        const sortedProducts = [...this.products].sort((a, b) => (b.popularity || 0) - (a.popularity || 0));
        const filteredResults = sortedProducts.slice(0, limit).map(product => ({
            ...product,
            _suggestionType: 'popular',
            _suggestionText: product.name,
            _searchScore: product.popularity || 0
        }));
        
        console.log('SearchEngine.getPopularProducts(): Returning filtered results:', filteredResults);
        return filteredResults;
    }

    /**
     * Get search suggestions based on user's search history
     * @param {string} userId - User identifier (optional)
     * @param {number} limit - Maximum number of suggestions
     * @returns {Array} Array of search history suggestions
     */
    getSearchHistorySuggestions(userId = 'default', limit = 5) {
        const userHistory = this.searchHistory.get(userId) || [];
        return userHistory
            .sort((a, b) => b.count - a.count)
            .slice(0, limit)
            .map(item => ({
                id: `history_${item.query}`,
                name: item.query,
                type: 'search_history',
                _suggestionType: 'history',
                _suggestionText: item.query,
                _searchScore: item.count,
                _lastSearched: item.lastSearched
            }));
    }

    /**
     * Record a search query for history tracking
     * @param {string} query - Search query
     * @param {string} userId - User identifier (optional)
     */
    recordSearch(query, userId = 'default') {
        if (!this.searchHistory.has(userId)) {
            this.searchHistory.set(userId, []);
        }
        
        const userHistory = this.searchHistory.get(userId);
        const existingIndex = userHistory.findIndex(item => item.query === query);
        
        if (existingIndex >= 0) {
            userHistory[existingIndex].count++;
            userHistory[existingIndex].lastSearched = new Date();
        } else {
            userHistory.push({
                query,
                count: 1,
                firstSearched: new Date(),
                lastSearched: new Date()
            });
        }
        
        // Keep history size manageable
        if (userHistory.length > this.maxHistorySize) {
            userHistory.sort((a, b) => b.count - a.count);
            userHistory.splice(this.maxHistorySize);
        }
    }

    /**
     * Get search statistics
     * @returns {Object} Search statistics
     */
    getSearchStats() {
        const totalSearches = Array.from(this.searchHistory.values())
            .reduce((total, userHistory) => total + userHistory.length, 0);
        
        const totalQueries = Array.from(this.searchHistory.values())
            .reduce((total, userHistory) => 
                total + userHistory.reduce((sum, item) => sum + item.count, 0), 0);
        
        return {
            totalSearches,
            totalQueries,
            uniqueUsers: this.searchHistory.size,
            indexedTerms: this.searchIndex.size,
            totalProducts: this.products.length,
            categories: this.categories.size,
            brands: this.brands.size
        };
    }

    /**
     * Clear search history for a user
     * @param {string} userId - User identifier (optional)
     */
    clearSearchHistory(userId = 'default') {
        if (userId === 'all') {
            this.searchHistory.clear();
        } else {
            this.searchHistory.delete(userId);
        }
    }

    /**
     * Update fuzzy search threshold
     * @param {number} threshold - New threshold (0-1)
     */
    setFuzzyThreshold(threshold) {
        this.fuzzyThreshold = Math.max(0, Math.min(1, threshold));
        console.log('Fuzzy threshold updated to:', this.fuzzyThreshold);
    }

    /**
     * Update maximum suggestions limit
     * @param {number} limit - New limit
     */
    setMaxSuggestions(limit) {
        this.maxSuggestions = Math.max(1, Math.min(50, limit));
        console.log('Max suggestions updated to:', this.maxSuggestions);
    }

    /**
     * Set the current category filter
     * @param {string} category - Category to filter by, or 'all' for no filter
     */
    setCategoryFilter(category) {
        this.currentCategoryFilter = category;
        console.log('Category filter set to:', category);
    }

    /**
     * Get the current category filter
     * @returns {string} Current category filter
     */
    getCategoryFilter() {
        return this.currentCategoryFilter;
    }

    /**
     * Get all available categories
     * @returns {Array} Array of category names
     */
    getAvailableCategories() {
        return Array.from(this.categories).sort();
    }

    /**
     * Get products filtered by current category
     * @param {Array} products - Products to filter
     * @returns {Array} Filtered products
     */
    filterByCategory(products) {
        if (this.currentCategoryFilter === 'all') {
            return products;
        }
        
        return products.filter(product => 
            product.category && 
            product.category.toLowerCase() === this.currentCategoryFilter.toLowerCase()
        );
    }

    /**
     * Get products in a specific category
     * @param {string} category - Category name
     * @param {number} limit - Maximum number of products to return
     * @returns {Array} Products in the category
     */
    getProductsByCategory(category, limit = 20) {
        const categoryProducts = this.products.filter(product => 
            product.category && 
            product.category.toLowerCase() === category.toLowerCase()
        );
        
        return categoryProducts
            .sort((a, b) => (b.popularity || 0) - (a.popularity || 0))
            .slice(0, limit)
            .map(product => ({
                ...product,
                _suggestionType: 'category',
                _suggestionText: product.name,
                _searchScore: product.popularity || 0
            }));
    }

    /**
     * Get category statistics
     * @returns {Object} Statistics about products in each category
     */
    getCategoryStatistics() {
        const stats = {};
        
        this.categories.forEach(category => {
            const categoryProducts = this.products.filter(product => 
                product.category === category
            );
            
            stats[category] = {
                count: categoryProducts.length,
                totalPopularity: categoryProducts.reduce((sum, p) => sum + (p.popularity || 0), 0),
                averagePrice: categoryProducts.reduce((sum, p) => sum + p.basePrice, 0) / categoryProducts.length
            };
        });
        
        return stats;
    }

    setPriceRangeFilter(min, max) {
        this.currentPriceRangeFilter = { min: min || 0, max: max || Infinity };
        console.log('SearchEngine: Price range filter set to:', this.currentPriceRangeFilter);
    }

    getPriceRangeFilter() {
        return this.currentPriceRangeFilter;
    }

    setBrandFilter(brand) {
        this.currentBrandFilter = brand || 'all';
        console.log('SearchEngine: Brand filter set to:', this.currentBrandFilter);
    }

    getBrandFilter() {
        return this.currentBrandFilter;
    }

    setAvailabilityFilter(availability) {
        this.currentAvailabilityFilter = availability || 'all';
        console.log('SearchEngine: Availability filter set to:', this.currentAvailabilityFilter);
    }

    getAvailabilityFilter() {
        return this.currentAvailabilityFilter;
    }

    setDietaryFilter(dietaryType, value) {
        if (this.currentDietaryFilters.hasOwnProperty(dietaryType)) {
            this.currentDietaryFilters[dietaryType] = value;
        }
    }

    getDietaryFilters() {
        return { ...this.currentDietaryFilters };
    }

    clearAllFilters() {
        this.currentCategoryFilter = 'all';
        this.currentPriceRangeFilter = { min: 0, max: Infinity };
        this.currentBrandFilter = 'all';
        this.currentAvailabilityFilter = 'all';
        this.currentDietaryFilters = {
            glutenFree: false,
            vegan: false,
            vegetarian: false,
            dairyFree: false,
            organic: false,
            nonGMO: false
        };
        console.log('SearchEngine: All filters cleared');
    }

    getAvailableBrands() {
        return Array.from(this.brands).sort();
    }

    getPriceRangeStatistics() {
        if (!this.products || this.products.length === 0) return { min: 0, max: 0, avg: 0 };
        
        const prices = this.products
            .filter(product => product.price && typeof product.price === 'number')
            .map(product => product.price);
        
        if (prices.length === 0) return { min: 0, max: 0, avg: 0 };
        
        const min = Math.min(...prices);
        const max = Math.max(...prices);
        const avg = prices.reduce((sum, price) => sum + price, 0) / prices.length;
        
        return { min, max, avg };
    }

    getAvailabilityStatistics() {
        if (!this.products || this.products.length === 0) return { inStock: 0, outOfStock: 0, limited: 0 };
        
        const stats = { inStock: 0, outOfStock: 0, limited: 0 };
        
        this.products.forEach(product => {
            if (product.availability === 'in_stock') stats.inStock++;
            else if (product.availability === 'out_of_stock') stats.outOfStock++;
            else if (product.availability === 'limited') stats.limited++;
        });
        
        return stats;
    }

    getDietaryStatistics() {
        if (!this.products || this.products.length === 0) return { glutenFree: 0, vegan: 0, vegetarian: 0, dairyFree: 0, organic: 0, nonGMO: 0 };
        
        const stats = { glutenFree: 0, vegan: 0, vegetarian: 0, dairyFree: 0, organic: 0, nonGMO: 0 };
        
        this.products.forEach(product => {
            if (product.dietary) {
                if (product.dietary.glutenFree) stats.glutenFree++;
                if (product.dietary.vegan) stats.vegan++;
                if (product.dietary.vegetarian) stats.vegetarian++;
                if (product.dietary.dairyFree) stats.dairyFree++;
                if (product.dietary.organic) stats.organic++;
                if (product.dietary.nonGMO) stats.nonGMO++;
            }
        });
        
        return stats;
    }

    applyFilters(products) {
        if (!products || !Array.isArray(products)) return [];
        
        let filteredProducts = [...products];
        
        // Apply category filter
        if (this.currentCategoryFilter !== 'all') {
            filteredProducts = filteredProducts.filter(product => 
                product.category === this.currentCategoryFilter
            );
        }
        
        // Apply price range filter
        if (this.currentPriceRangeFilter.min > 0 || this.currentPriceRangeFilter.max < Infinity) {
            filteredProducts = filteredProducts.filter(product => {
                if (!product.price || typeof product.price !== 'number') return false;
                return product.price >= this.currentPriceRangeFilter.min && 
                       product.price <= this.currentPriceRangeFilter.max;
            });
        }
        
        // Apply brand filter
        if (this.currentBrandFilter !== 'all') {
            filteredProducts = filteredProducts.filter(product => 
                product.brand === this.currentBrandFilter
            );
        }
        
        // Apply availability filter
        if (this.currentAvailabilityFilter !== 'all') {
            filteredProducts = filteredProducts.filter(product => 
                product.availability === this.currentAvailabilityFilter
            );
        }

        // Apply dietary filters
        const activeDietaryFilters = Object.entries(this.currentDietaryFilters)
            .filter(([key, value]) => value === true);
        
        if (activeDietaryFilters.length > 0) {
            filteredProducts = filteredProducts.filter(product => {
                if (!product.dietary) return false;
                
                return activeDietaryFilters.every(([dietaryType, value]) => {
                    return product.dietary[dietaryType] === value;
                });
            });
        }
        
        return filteredProducts;
    }

    search(query, limit = this.maxSuggestions) {
        if (!query || !this.products || !Array.isArray(this.products)) {
            return [];
        }

        const queryLower = query.toLowerCase();
        const results = [];

        // Search through products
        for (const product of this.products) {
            if (!product.name) continue;

            const nameLower = product.name.toLowerCase();
            const brandLower = (product.brand || '').toLowerCase();
            const categoryLower = (product.category || '').toLowerCase();

            let score = 0;
            let matchedFields = [];

            // Exact name match (highest priority)
            if (nameLower === queryLower) {
                score = 100;
                matchedFields.push('exact_name');
            }
            // Starts with query
            else if (nameLower.startsWith(queryLower)) {
                score = 80;
                matchedFields.push('starts_with');
            }
            // Contains query
            else if (nameLower.includes(queryLower)) {
                score = 60;
                matchedFields.push('contains');
            }
            // Brand match
            else if (brandLower.includes(queryLower)) {
                score = 40;
                matchedFields.push('brand');
            }
            // Category match
            else if (categoryLower.includes(queryLower)) {
                score = 30;
                matchedFields.push('category');
            }

            if (score > 0) {
                // Apply filters to search results
                const filteredProduct = this.applyFilters([product])[0];
                if (filteredProduct) {
                    results.push({
                        ...product,
                        _searchScore: score,
                        _suggestionType: 'search',
                        _suggestionText: product.name,
                        _matchedFields: matchedFields
                    });
                }
            }
        }

        // Sort by score and limit results
        results.sort((a, b) => b._searchScore - a._searchScore);
        const limitedResults = results.slice(0, limit);

        // Add to search history
        if (limitedResults.length > 0) {
            this.recordSearch(query);
        }

        return limitedResults;
    }

    getProductsByCategory(category, limit = this.maxSuggestions) {
        if (!this.products || !Array.isArray(this.products)) return [];
        
        const categoryProducts = this.products.filter(product => 
            product.category === category
        );
        
        // Apply other filters
        const filteredProducts = this.applyFilters(categoryProducts);
        
        return filteredProducts.slice(0, limit).map(product => ({
            ...product,
            _suggestionType: 'category',
            _suggestionText: product.name,
            _searchScore: product.popularity || 0
        }));
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SearchEngine;
}
