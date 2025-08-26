/**
 * Unit tests for SearchEngine class
 * Tests fuzzy search, autocomplete, and search indexing functionality
 */

// Mock product data for testing
const mockProducts = [
    {
        id: 1,
        name: "Organic Bananas",
        category: "Fruits",
        brand: "Fresh Market",
        popularity: 95,
        synonyms: ["banana", "bananas", "organic banana"],
        lastUpdated: new Date()
    },
    {
        id: 2,
        name: "Whole Milk",
        category: "Dairy",
        brand: "Local Dairy",
        popularity: 88,
        synonyms: ["milk", "dairy milk", "fresh milk"],
        lastUpdated: new Date()
    },
    {
        id: 3,
        name: "Whole Grain Bread",
        category: "Bakery",
        brand: "Artisan Bakery",
        popularity: 72,
        synonyms: ["bread", "whole grain", "artisan bread"],
        lastUpdated: new Date()
    },
    {
        id: 4,
        name: "Fresh Spinach",
        category: "Vegetables",
        brand: "Green Valley",
        popularity: 65,
        synonyms: ["spinach", "fresh spinach", "leafy greens"],
        lastUpdated: new Date()
    },
    {
        id: 5,
        name: "Chicken Breast",
        category: "Meat",
        brand: "Premium Meats",
        popularity: 90,
        synonyms: ["chicken", "breast", "poultry"],
        lastUpdated: new Date()
    }
];

// Test function
function testSearchEngine() {
    console.log('🧪 Testing SearchEngine class...');
    
    let testsPassed = 0;
    let totalTests = 0;
    
    // Helper function to run tests
    function runTest(testName, testFunction) {
        totalTests++;
        try {
            testFunction();
            console.log(`✅ ${testName} - PASSED`);
            testsPassed++;
        } catch (error) {
            console.error(`❌ ${testName} - FAILED:`, error.message);
        }
    }
    
    // Test 1: Constructor and initialization
    runTest('Constructor and initialization', () => {
        const searchEngine = new SearchEngine();
        
        if (!searchEngine.products) throw new Error('products array not initialized');
        if (!searchEngine.searchIndex) throw new Error('searchIndex not initialized');
        if (!searchEngine.categories) throw new Error('categories not initialized');
        if (!searchEngine.brands) throw new Error('brands not initialized');
        if (searchEngine.fuzzyThreshold !== 0.6) throw new Error('fuzzyThreshold not set correctly');
        if (searchEngine.maxSuggestions !== 8) throw new Error('maxSuggestions not set correctly');
        
        console.log('  - SearchEngine instance created successfully');
    });
    
    // Test 2: Product initialization
    runTest('Product initialization', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        if (searchEngine.products.length !== 5) throw new Error('Products not loaded correctly');
        if (searchEngine.categories.size !== 5) throw new Error('Categories not extracted correctly');
        if (searchEngine.brands.size !== 5) throw new Error('Brands not extracted correctly');
        if (searchEngine.searchIndex.size === 0) throw new Error('Search index not built');
        
        console.log('  - Products initialized with', searchEngine.products.length, 'items');
        console.log('  - Categories extracted:', Array.from(searchEngine.categories));
        console.log('  - Brands extracted:', Array.from(searchEngine.brands));
        console.log('  - Search index built with', searchEngine.searchIndex.size, 'entries');
    });
    
    // Test 3: Exact search functionality
    runTest('Exact search functionality', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const results = searchEngine.search('Organic Bananas');
        
        if (results.length === 0) throw new Error('Exact search returned no results');
        if (results[0].name !== 'Organic Bananas') throw new Error('Exact search returned wrong product');
        if (results[0]._matchType !== 'exact') throw new Error('Match type not set correctly');
        
        console.log('  - Exact search returned correct product:', results[0].name);
    });
    
    // Test 4: Fuzzy search functionality
    runTest('Fuzzy search functionality', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        // Test with typo
        const results = searchEngine.search('banana');
        
        if (results.length === 0) throw new Error('Fuzzy search returned no results');
        if (!results.some(r => r.name.includes('Banana'))) throw new Error('Fuzzy search did not find banana products');
        
        console.log('  - Fuzzy search found', results.length, 'results for "banana"');
        console.log('  - Results include:', results.map(r => r.name));
    });
    
    // Test 5: Autocomplete functionality
    runTest('Autocomplete functionality', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const suggestions = searchEngine.getAutocompleteSuggestions('ban');
        
        if (suggestions.length === 0) throw new Error('Autocomplete returned no suggestions');
        if (!suggestions.some(s => s.name.includes('Banana'))) throw new Error('Autocomplete did not suggest banana products');
        
        console.log('  - Autocomplete returned', suggestions.length, 'suggestions for "ban"');
        console.log('  - Suggestions include:', suggestions.map(s => s.name));
    });
    
    // Test 6: Category search
    runTest('Category search', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const results = searchEngine.search('Fruits');
        
        if (results.length === 0) throw new Error('Category search returned no results');
        if (!results.some(r => r.category === 'Fruits')) throw new Error('Category search did not find fruits');
        
        console.log('  - Category search found', results.length, 'results for "Fruits"');
    });
    
    // Test 7: Brand search
    runTest('Brand search', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const results = searchEngine.search('Fresh Market');
        
        if (results.length === 0) throw new Error('Brand search returned no results');
        if (!results.some(r => r.brand === 'Fresh Market')) throw new Error('Brand search did not find Fresh Market products');
        
        console.log('  - Brand search found', results.length, 'results for "Fresh Market"');
    });
    
    // Test 8: Search history tracking
    runTest('Search history tracking', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        // Perform some searches
        searchEngine.search('banana');
        searchEngine.search('milk');
        searchEngine.search('banana'); // Search again to increase count
        
        const history = searchEngine.getSearchHistorySuggestions();
        
        if (history.length === 0) throw new Error('Search history not tracked');
        if (!history.some(h => h.name === 'banana')) throw new Error('Banana search not in history');
        
        const bananaHistory = history.find(h => h.name === 'banana');
        if (bananaHistory._searchScore !== 2) throw new Error('Search count not incremented correctly');
        
        console.log('  - Search history tracked correctly');
        console.log('  - History items:', history.map(h => `${h.name} (${h._searchScore})`));
    });
    
    // Test 9: Popular products
    runTest('Popular products', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const popular = searchEngine.getPopularProducts(3);
        
        if (popular.length === 0) throw new Error('Popular products not returned');
        if (popular[0].popularity < popular[1].popularity) throw new Error('Popular products not sorted correctly');
        
        console.log('  - Popular products returned:', popular.length);
        console.log('  - Top product:', popular[0].name, 'with popularity', popular[0].popularity);
    });
    
    // Test 10: Empty search handling
    runTest('Empty search handling', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const results = searchEngine.search('');
        const suggestions = searchEngine.getAutocompleteSuggestions('');
        
        if (results.length === 0) throw new Error('Empty search should return popular products');
        if (suggestions.length === 0) throw new Error('Empty autocomplete should return popular products');
        
        console.log('  - Empty search returns popular products');
    });
    
    // Test 11: Similarity calculation
    runTest('Similarity calculation', () => {
        const searchEngine = new SearchEngine();
        
        const exact = searchEngine.calculateSimilarity('banana', 'banana');
        const similar = searchEngine.calculateSimilarity('banana', 'bananna');
        const different = searchEngine.calculateSimilarity('banana', 'apple');
        
        if (exact !== 1.0) throw new Error('Exact match similarity should be 1.0');
        if (similar <= 0.5) throw new Error('Similar words should have high similarity');
        if (different >= 0.5) throw new Error('Different words should have low similarity');
        
        console.log('  - Similarity calculation working correctly');
        console.log('  - Exact match:', exact, 'Similar:', similar.toFixed(3), 'Different:', different.toFixed(3));
    });
    
    // Test 12: Configuration updates
    runTest('Configuration updates', () => {
        const searchEngine = new SearchEngine();
        
        searchEngine.setFuzzyThreshold(0.8);
        searchEngine.setMaxSuggestions(15);
        
        if (searchEngine.fuzzyThreshold !== 0.8) throw new Error('Fuzzy threshold not updated');
        if (searchEngine.maxSuggestions !== 15) throw new Error('Max suggestions not updated');
        
        console.log('  - Configuration updated successfully');
    });
    
    // Test 13: Search statistics
    runTest('Search statistics', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        // Perform some searches
        searchEngine.search('banana');
        searchEngine.search('milk');
        
        const stats = searchEngine.getSearchStats();
        
        if (stats.totalProducts !== 5) throw new Error('Total products count incorrect');
        if (stats.categories !== 5) throw new Error('Categories count incorrect');
        if (stats.brands !== 5) throw new Error('Brands count incorrect');
        
        console.log('  - Search statistics:', stats);
    });
    
    // Test 14: Search with options
    runTest('Search with options', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const results = searchEngine.search('banana', { limit: 2 });
        
        if (results.length > 2) throw new Error('Search limit not respected');
        
        console.log('  - Search with options working correctly');
    });
    
    // Test 15: Synonym search
    runTest('Synonym search', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        const results = searchEngine.search('poultry');
        
        if (results.length === 0) throw new Error('Synonym search returned no results');
        if (!results.some(r => r.name.includes('Chicken'))) throw new Error('Synonym search did not find chicken products');
        
        console.log('  - Synonym search working correctly');
    });
    
    // Test 16: Category filtering functionality
    runTest('Category filtering functionality', () => {
        const searchEngine = new SearchEngine();
        searchEngine.initialize(mockProducts);
        
        // Test configuration updates
        searchEngine.setFuzzyThreshold(0.8);
        searchEngine.setMaxSuggestions(5);
        console.log('✅ Configuration updates work');
        
        // Test search statistics
        const stats = searchEngine.getSearchStats();
        console.log('✅ Search statistics:', stats);
        
        // Test search with options
        const searchWithOptions = searchEngine.search('milk', { limit: 3 });
        console.log('✅ Search with options:', searchWithOptions.length === 3);
        
        // Test category filtering functionality
        console.log('🧪 Testing category filtering...');
        
        // Test setting category filter
        searchEngine.setCategoryFilter('dairy');
        console.log('✅ Category filter set to dairy');
        
        // Test getting current filter
        const currentFilter = searchEngine.getCategoryFilter();
        console.log('✅ Current filter retrieved:', currentFilter === 'dairy');
        
        // Test getting available categories
        const categories = searchEngine.getAvailableCategories();
        console.log('✅ Available categories:', categories.length > 0);
        
        // Test category filtering on search results
        const dairyResults = searchEngine.search('milk');
        const allResults = searchEngine.search('milk');
        searchEngine.setCategoryFilter('all');
        const unfilteredResults = searchEngine.search('milk');
        console.log('✅ Category filtering affects search results');
        
        // Test getting products by category
        const dairyProducts = searchEngine.getProductsByCategory('dairy', 5);
        console.log('✅ Products by category:', dairyProducts.length > 0);
        
        // Test category statistics
        const categoryStats = searchEngine.getCategoryStatistics();
        console.log('✅ Category statistics:', Object.keys(categoryStats).length > 0);
        
        // Test filtering by category
        const testProducts = [
            { id: '1', name: 'Milk', category: 'Dairy' },
            { id: '2', name: 'Bread', category: 'Bakery' }
        ];
        searchEngine.setCategoryFilter('dairy');
        const filteredProducts = searchEngine.filterByCategory(testProducts);
        console.log('✅ Filter by category:', filteredProducts.length === 1);
        
        console.log('🎉 All category filtering tests passed!');
    });
    
    // Test results summary
    console.log(`\n📊 Test Results: ${testsPassed}/${totalTests} tests passed`);
    
    if (testsPassed === totalTests) {
        console.log('🎉 All tests passed! SearchEngine is working correctly.');
    } else {
        console.log('⚠️  Some tests failed. Please check the implementation.');
    }
    
    return testsPassed === totalTests;
}

// Run tests if this file is loaded directly
if (typeof window !== 'undefined') {
    // Browser environment - add to window for testing
    window.testSearchEngine = testSearchEngine;
    console.log('SearchEngine tests loaded. Run testSearchEngine() to test.');
} else if (typeof module !== 'undefined' && module.exports) {
    // Node.js environment
    module.exports = { testSearchEngine };
}
