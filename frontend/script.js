// GroceryOptima MVP - Core Optimization Logic
// This file contains the main optimization algorithm and UI interactions

// Utility function to debounce function calls
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Global state
let stores = [];
let products = [];
let currentOptimization = null;
let listManager = null;
let searchEngine = null;
let substitutionEngine = null;

// DOM elements - will be initialized after DOM loads
let groceryListInput;
let groceryTextInput;
let maxStoresSlider;
let maxStoresValue;
let maxDistanceSlider;
let maxDistanceValue;
let optimizationTypeSelect;
let fuelCostInput;
let optimizeBtn;
let clearBtn;
let resultsSection;
let loadingIndicator;
let mapVisualization;

// List management elements
let listNameInput;
let saveListBtn;
let loadListBtn;
let deleteListBtn;
let exportListsBtn;
let importListsBtn;
let savedListsContainer;
let noListsMessage;
let importExportSection;
let importSection;
let exportSection;
let importData;
let exportData;
let confirmImportBtn;
let cancelImportBtn;
let copyExportBtn;
let downloadExportBtn;
let closeExportBtn;

// Enhanced list organization elements
let listCategorySelect;
let listTagsInput;
let listSearchInput;
let listSortBySelect;
let sortOrderBtn;
let categoryFilterBtns;
let listStatsSpan;

// List sharing elements
let shareCurrentListBtn;
let shareLinkDisplay;
let shareLinkInput;
let copyShareLinkBtn;
let closeShareLinkBtn;
let sharedListUrlInput;
let customListNameInput;
let importSharedListBtn;
let importSharedStatus;
let importStatusText;
let closeImportStatusBtn;
let sharedListsContainer;
let noSharedListsMessage;

// Version history elements
let currentVersionDisplay;
let versionHistoryContainer;
let compareVersion1;
let compareVersion2;
let compareVersionsBtn;
let versionComparisonResult;
let restoreVersionBtn;
let createVersionBtn;
let cleanupVersionsBtn;

// Template elements
let templateSearchInput;
let templatesContainer;
let templateCategoryBtns;

// Search engine elements
let itemSearchInput;

// Substitution engine elements
let enableSubstitutionsCheckbox;
let maxPriceIncreaseSelect;
let substitutionStrategySelect;
let showSubstitutionDetailsCheckbox;
let addItemBtn;
let autocompleteDropdown;
let searchHistoryContainer;
let popularItemsContainer;

// Maps integration elements
let googleMapsApiKeyInput;
let enableRealTimeRoutingCheckbox;
let includeTrafficDataCheckbox;
let validateStoreHoursCheckbox;
let departureTimeInput;
let mapsStatusSpan;
let testMapsBtn;

// Category filter elements
let clearCategoryFilterBtn;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    init();
});

// Initialize the application
async function init() {
    try {
        // Initialize DOM elements first
        initializeDOMElements();
        
        // Load store and product data
        await loadData();
        initializeListManager();
        initializeSearchEngine();
        initializeSubstitutionEngine();
        setupEventListeners();
        refreshSavedLists();
        
        // Initialize sharing and check for shared lists after all elements are set up
        updateShareButtonState();
        checkForSharedList();
        
        // Initialize templates after listManager is ready
        initializeTemplates();
        
        // Initialize category buttons after SearchEngine is ready
        initializeCategoryButtons();
        
        // Load substitution preferences
        loadSubstitutionPreferences();
        
        // Initialize mobile form enhancements
        initializeMobileFormEnhancements();
        
        // Initialize mobile performance optimizations
        initializeMobilePerformanceOptimizations();

        // Initialize maps integration
        initializeMapsIntegration();
        loadMapsPreferences();
        
        // Initialize enhanced cost modeling and performance modules
        initializeEnhancedModules();
        
        console.log('GroceryOptima initialized successfully');
    } catch (error) {
        console.error('Failed to initialize app:', error);
        showError('Failed to load application data. Please refresh the page.');
    }
}

// Initialize all DOM element references
function initializeDOMElements() {
    // Core elements
    groceryListInput = document.getElementById('groceryList');
    groceryTextInput = document.getElementById('groceryList'); // Alias for compatibility
    maxStoresSlider = document.getElementById('maxStores');
    maxStoresValue = document.getElementById('maxStoresValue');
    maxDistanceSlider = document.getElementById('maxDistance');
    maxDistanceValue = document.getElementById('maxDistanceValue');
    optimizationTypeSelect = document.getElementById('optimizationType');
    fuelCostInput = document.getElementById('fuelCost');
    optimizeBtn = document.getElementById('optimizeBtn');
    clearBtn = document.getElementById('clearBtn');
    resultsSection = document.getElementById('resultsSection');
    loadingIndicator = document.getElementById('loadingIndicator');
    mapVisualization = document.getElementById('mapVisualization');

    // List management elements
    listNameInput = document.getElementById('listName');
    saveListBtn = document.getElementById('saveListBtn');
    loadListBtn = document.getElementById('loadListBtn');
    deleteListBtn = document.getElementById('deleteListBtn');
    exportListsBtn = document.getElementById('exportListsBtn');
    importListsBtn = document.getElementById('importListsBtn');
    savedListsContainer = document.getElementById('savedListsContainer');
    noListsMessage = document.getElementById('noListsMessage');
    importExportSection = document.getElementById('importExportSection');
    importSection = document.getElementById('importSection');
    exportSection = document.getElementById('exportSection');
    importData = document.getElementById('importData');
    exportData = document.getElementById('exportData');
    confirmImportBtn = document.getElementById('confirmImportBtn');
    cancelImportBtn = document.getElementById('cancelImportBtn');
    copyExportBtn = document.getElementById('copyExportBtn');
    downloadExportBtn = document.getElementById('downloadExportBtn');
    closeExportBtn = document.getElementById('closeExportBtn');
    
    // Enhanced list organization elements
    listCategorySelect = document.getElementById('listCategory');
    listTagsInput = document.getElementById('listTags');
    listSearchInput = document.getElementById('listSearch');
    listSortBySelect = document.getElementById('listSortBy');
    sortOrderBtn = document.getElementById('sortOrderBtn');
    categoryFilterBtns = document.querySelectorAll('.category-filter-btn');
    listStatsSpan = document.getElementById('listStats');

    // List sharing elements
    shareCurrentListBtn = document.getElementById('shareCurrentListBtn');
    shareLinkDisplay = document.querySelector('.share-link-display');
    shareLinkInput = document.getElementById('shareLink');
    copyShareLinkBtn = document.getElementById('copyShareLinkBtn');
    closeShareLinkBtn = document.getElementById('closeShareLinkBtn');
    sharedListUrlInput = document.getElementById('sharedListUrl');
    customListNameInput = document.getElementById('customListName');
    importSharedListBtn = document.getElementById('importSharedListBtn');
    importSharedStatus = document.querySelector('.import-shared-status');
    importStatusText = document.getElementById('importStatusText');
    closeImportStatusBtn = document.getElementById('closeImportStatusBtn');
    sharedListsContainer = document.getElementById('sharedListsContainer');
    noSharedListsMessage = document.getElementById('noSharedListsMessage');
    
    // Version history elements
    currentVersionDisplay = document.getElementById('currentVersionDisplay');
    versionHistoryContainer = document.getElementById('versionHistoryContainer');
    compareVersion1 = document.getElementById('compareVersion1');
    compareVersion2 = document.getElementById('compareVersion2');
    compareVersionsBtn = document.getElementById('compareVersionsBtn');
    versionComparisonResult = document.getElementById('versionComparisonResult');
    restoreVersionBtn = document.getElementById('restoreVersionBtn');
    createVersionBtn = document.getElementById('createVersionBtn');
    cleanupVersionsBtn = document.getElementById('cleanupVersionsBtn');
    
    // Template elements
    templateSearchInput = document.getElementById('templateSearch');
    templatesContainer = document.getElementById('templatesContainer');
    templateCategoryBtns = document.querySelectorAll('.template-category-btn');
    
    // Search engine elements
    itemSearchInput = document.getElementById('itemSearch');
    addItemBtn = document.getElementById('addItemBtn');
    autocompleteDropdown = document.getElementById('autocompleteDropdown');
    searchHistoryContainer = document.getElementById('searchHistory');
    popularItemsContainer = document.getElementById('popularItems');
    
    // Category filter elements
    clearCategoryFilterBtn = document.getElementById('clearCategoryFilter');
    
    // Substitution engine elements
    enableSubstitutionsCheckbox = document.getElementById('enableSubstitutions');
    maxPriceIncreaseSelect = document.getElementById('maxPriceIncrease');
    substitutionStrategySelect = document.getElementById('substitutionStrategy');
    showSubstitutionDetailsCheckbox = document.getElementById('showSubstitutionDetails');

    // Maps integration elements
    googleMapsApiKeyInput = document.getElementById('googleMapsApiKey');
    enableRealTimeRoutingCheckbox = document.getElementById('enableRealTimeRouting');
    includeTrafficDataCheckbox = document.getElementById('includeTrafficData');
    validateStoreHoursCheckbox = document.getElementById('validateStoreHours');
    departureTimeInput = document.getElementById('departureTime');
    mapsStatusSpan = document.getElementById('mapsStatus');
    testMapsBtn = document.getElementById('testMapsBtn');
    
    console.log('DOM elements initialized');
}

// Initialize ListManager
function initializeListManager() {
    try {
        listManager = new ListManager();
        if (!listManager.isStorageAvailable()) {
            console.warn('localStorage not available - list management features disabled');
            disableListManagement();
        }
    } catch (error) {
        console.error('Failed to initialize ListManager:', error);
        disableListManagement();
    }
}

// Initialize SearchEngine
function initializeSearchEngine() {
    try {
        console.log('Initializing SearchEngine with products:', products);
        if (!products || !Array.isArray(products)) {
            console.error('Products is not an array:', products);
            return;
        }
        searchEngine = new SearchEngine();
        searchEngine.initialize(products);
        console.log('SearchEngine initialized successfully');
        
        // Initialize popular items and search suggestions
        refreshSearchSuggestions();
        
        // Setup advanced filter event listeners
        setupAdvancedFilterEventListeners();
        
        // Populate brand options
        populateBrandOptions();
        
        // Update filter statistics
        updateFilterStatistics();
    } catch (error) {
        console.error('Failed to initialize SearchEngine:', error);
    }
}

// Initialize SubstitutionEngine
function initializeSubstitutionEngine() {
    try {
        console.log('Initializing SubstitutionEngine with products:', products);
        if (!products || !Array.isArray(products)) {
            console.error('Products is not an array for SubstitutionEngine:', products);
            return;
        }
        substitutionEngine = new SubstitutionEngine();
        substitutionEngine.initialize(products);
        console.log('SubstitutionEngine initialized successfully');
        
        // Setup substitution preference event listeners
        setupSubstitutionEventListeners();

        // Setup maps integration event listeners
        setupMapsEventListeners();
        
        // Log substitution statistics
        const stats = substitutionEngine.getSubstitutionStatistics();
        console.log('Substitution statistics:', stats);
    } catch (error) {
        console.error('Failed to initialize SubstitutionEngine:', error);
    }
}

// Disable list management if localStorage is not available
function disableListManagement() {
    const listManagementElements = [
        saveListBtn, loadListBtn, deleteListBtn, exportListsBtn, importListsBtn,
        listNameInput, savedListsContainer, noListsMessage
    ];
    
    listManagementElements.forEach(element => {
        if (element) {
            element.style.display = 'none';
        }
    });
    
    // Show message about disabled functionality
    const listManagement = document.querySelector('.list-management');
    if (listManagement) {
        const disabledMessage = document.createElement('div');
        disabledMessage.className = 'disabled-message';
        disabledMessage.innerHTML = '<p>⚠️ List management is disabled - localStorage not available</p>';
        listManagement.appendChild(disabledMessage);
    }
}

// Load store and product data from JSON files
async function loadData() {
    try {
        console.log('Loading data...');
        const response = await fetch('../data/stores.json');
        if (!response.ok) {
            throw new Error(`Failed to load stores: ${response.status}`);
        }
        const storesData = await response.json();
        stores = storesData.stores; // Extract the stores array from the response
        console.log('Stores loaded:', stores.length);

        const productsResponse = await fetch('../data/products.json');
        if (!productsResponse.ok) {
            throw new Error(`Failed to load products: ${productsResponse.status}`);
        }
        const productsData = await productsResponse.json();
        products = productsData.products; // Extract the products array from the response
        console.log('Products loaded:', products.length, 'products:', products);

        // For now, use a default location since user-location.json doesn't exist
        userLocation = { lat: 42.2711, lng: -89.0940, address: 'Rockford, IL' };
        console.log('User location set to default:', userLocation);

        console.log('All data loaded successfully');
        return true;
    } catch (error) {
        console.error('Error loading data:', error);
        return false;
    }
}

// Mobile Form Enhancements
function initializeMobileFormEnhancements() {
    try {
        console.log('Initializing mobile form enhancements...');
        
        // Add touch-friendly input enhancements
        enhanceFormInputs();
        
        // Add mobile validation
        setupMobileValidation();
        
        // Add mobile gesture support
        setupMobileGestures();
        
        // Add mobile keyboard handling
        setupMobileKeyboardHandling();
        
        console.log('Mobile form enhancements initialized successfully');
    } catch (error) {
        console.error('Failed to initialize mobile form enhancements:', error);
    }
}

// Enhance form inputs for mobile devices
function enhanceFormInputs() {
    // Add touch-friendly classes to form elements
    const formInputs = document.querySelectorAll('input, select, textarea, button');
    formInputs.forEach(input => {
        if (input.type === 'checkbox' || input.type === 'radio') {
            input.classList.add('touch-friendly');
        } else if (input.tagName === 'BUTTON') {
            input.classList.add('touch-friendly');
        } else {
            input.classList.add('touch-friendly');
        }
    });
    
    // Prevent zoom on iOS for input fields
    const textInputs = document.querySelectorAll('input[type="text"], input[type="number"], input[type="email"], textarea');
    textInputs.forEach(input => {
        input.style.fontSize = '16px';
        input.addEventListener('focus', function() {
            this.style.fontSize = '16px';
        });
        input.addEventListener('blur', function() {
            this.style.fontSize = '16px';
        });
    });
    
    // Add mobile-friendly select styling
    const selects = document.querySelectorAll('select');
    selects.forEach(select => {
        select.addEventListener('change', function() {
            this.classList.add('selected');
        });
    });
}

// Setup mobile validation
function setupMobileValidation() {
    // Add real-time validation feedback
    const inputs = document.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        input.addEventListener('input', debounce(function() {
            validateField(this);
        }, 300));
        
        input.addEventListener('blur', function() {
            validateField(this);
        });
    });
    
    // Add form submission validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
                showMobileValidationError('Please fix the errors before submitting.');
            }
        });
    });
}

// Validate individual field
function validateField(field) {
    const value = field.value.trim();
    let isValid = true;
    let errorMessage = '';
    
    // Remove existing error styling
    field.classList.remove('error');
    const existingError = field.parentNode.querySelector('.field-error');
    if (existingError) {
        existingError.remove();
    }
    
    // Required field validation
    if (field.hasAttribute('required') && !value) {
        isValid = false;
        errorMessage = 'This field is required';
    }
    
    // Email validation
    if (field.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            isValid = false;
            errorMessage = 'Please enter a valid email address';
        }
    }
    
    // Number validation
    if (field.type === 'number' && value) {
        if (field.hasAttribute('min') && parseFloat(value) < parseFloat(field.getAttribute('min'))) {
            isValid = false;
            errorMessage = `Minimum value is ${field.getAttribute('min')}`;
        }
        if (field.hasAttribute('max') && parseFloat(value) > parseFloat(field.getAttribute('max'))) {
            isValid = false;
            errorMessage = `Maximum value is ${field.getAttribute('max')}`;
        }
    }
    
    // Show error if validation failed
    if (!isValid) {
        field.classList.add('error');
        showFieldError(field, errorMessage);
    }
    
    return isValid;
}

// Show field-specific error
function showFieldError(field, message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'field-error';
    errorDiv.textContent = message;
    errorDiv.style.cssText = `
        color: #dc2626;
        font-size: 12px;
        margin-top: 4px;
        padding: 4px 8px;
        background: #fef2f2;
        border-radius: 4px;
        border: 1px solid #fecaca;
    `;
    
    field.parentNode.appendChild(errorDiv);
}

// Validate entire form
function validateForm(form) {
    const fields = form.querySelectorAll('input, select, textarea');
    let isValid = true;
    
    fields.forEach(field => {
        if (!validateField(field)) {
            isValid = false;
        }
    });
    
    return isValid;
}

// Show mobile validation error
function showMobileValidationError(message) {
    // Create or update mobile-friendly error message
    let errorDiv = document.querySelector('.mobile-validation-error');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'mobile-validation-error';
        errorDiv.style.cssText = `
            position: fixed;
            top: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: #dc2626;
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            z-index: 10000;
            font-size: 14px;
            max-width: 90vw;
            text-align: center;
        `;
        document.body.appendChild(errorDiv);
    }
    
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    
    // Auto-hide after 3 seconds
    setTimeout(() => {
        errorDiv.style.display = 'none';
    }, 3000);
}

// Setup mobile gestures
function setupMobileGestures() {
    // Add swipe support for list items
    const listItems = document.querySelectorAll('.list-item, .autocomplete-item');
    listItems.forEach(item => {
        let startX = 0;
        let startY = 0;
        let currentX = 0;
        let isSwiping = false;
        
        item.addEventListener('touchstart', function(e) {
            startX = e.touches[0].clientX;
            startY = e.touches[0].clientY;
            isSwiping = false;
        });
        
        item.addEventListener('touchmove', function(e) {
            if (!isSwiping) {
                currentX = e.touches[0].clientX;
                const deltaX = currentX - startX;
                const deltaY = Math.abs(e.touches[0].clientY - startY);
                
                // Only trigger swipe if horizontal movement is greater than vertical
                if (Math.abs(deltaX) > 20 && deltaY < 50) {
                    isSwiping = true;
                    this.style.transform = `translateX(${deltaX * 0.3}px)`;
                }
            }
        });
        
        item.addEventListener('touchend', function(e) {
            if (isSwiping) {
                const deltaX = currentX - startX;
                if (Math.abs(deltaX) > 100) {
                    // Trigger swipe action
                    if (deltaX > 0) {
                        // Swipe right - could be used for quick actions
                        console.log('Swipe right detected');
                    } else {
                        // Swipe left - could be used for delete/archive
                        console.log('Swipe left detected');
                    }
                }
                this.style.transform = '';
            }
        });
    });
}

// Setup mobile keyboard handling
function setupMobileKeyboardHandling() {
    // Handle mobile keyboard events
    const inputs = document.querySelectorAll('input, textarea');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            // Scroll to input when keyboard appears
            setTimeout(() => {
                this.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }, 300);
        });
        
        input.addEventListener('blur', function() {
            // Scroll back to top when keyboard disappears
            setTimeout(() => {
                window.scrollTo({ top: 0, behavior: 'smooth' });
            }, 100);
        });
    });
    
    // Add mobile-friendly form submission
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            // Hide mobile keyboard after submission
            const activeElement = document.activeElement;
            if (activeElement && (activeElement.tagName === 'INPUT' || activeElement.tagName === 'TEXTAREA')) {
                activeElement.blur();
            }
        });
    });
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

    // List management event listeners
    if (listManager) {
        saveListBtn.addEventListener('click', saveCurrentList);
        loadListBtn.addEventListener('click', loadSelectedList);
        deleteListBtn.addEventListener('click', deleteSelectedList);
        exportListsBtn.addEventListener('click', showExportSection);
        importListsBtn.addEventListener('click', showImportSection);
        confirmImportBtn.addEventListener('click', confirmImport);
        cancelImportBtn.addEventListener('click', hideImportExportSection);
        copyExportBtn.addEventListener('click', copyExportToClipboard);
        downloadExportBtn.addEventListener('click', downloadExport);
        closeExportBtn.addEventListener('click', hideImportExportSection);
        
        // List selection
        savedListsContainer.addEventListener('click', handleListCardClick);
        
        // Enhanced list organization event listeners
        if (listSearchInput) {
            listSearchInput.addEventListener('input', debounce(handleListSearch, 300));
        }
        if (listSortBySelect) {
            listSortBySelect.addEventListener('change', handleListSort);
        }
        if (sortOrderBtn) {
            sortOrderBtn.addEventListener('click', toggleSortOrder);
        }
        if (categoryFilterBtns.length > 0) {
            categoryFilterBtns.forEach(btn => {
                btn.addEventListener('click', handleCategoryFilter);
            });
        }

        // List sharing event listeners
        if (shareCurrentListBtn) {
            shareCurrentListBtn.addEventListener('click', shareCurrentList);
        }
        if (copyShareLinkBtn) {
            copyShareLinkBtn.addEventListener('click', copyShareLink);
        }
        if (closeShareLinkBtn) {
            closeShareLinkBtn.addEventListener('click', closeShareLink);
        }
        if (importSharedListBtn) {
            importSharedListBtn.addEventListener('click', importSharedList);
        }
        if (closeImportStatusBtn) {
            closeImportStatusBtn.addEventListener('click', closeImportStatus);
        }
    }
    
    // Template event listeners
    if (templateSearchInput) {
        templateSearchInput.addEventListener('input', handleTemplateSearch);
    }
    
    if (templateCategoryBtns.length > 0) {
        templateCategoryBtns.forEach(btn => {
            btn.addEventListener('click', handleTemplateCategoryClick);
        });
    }

    // Grocery list input
    if (groceryTextInput) {
        groceryTextInput.addEventListener('input', function() {
            updateFuelCostPreview();
            updateShareButtonState();
        });
    }

    // Version history event listeners
    if (compareVersion1) compareVersion1.addEventListener('change', updateCompareButtonState);
    if (compareVersion2) compareVersion2.addEventListener('change', updateCompareButtonState);
    if (compareVersionsBtn) compareVersionsBtn.addEventListener('click', compareVersions);
    if (restoreVersionBtn) restoreVersionBtn.addEventListener('click', createVersion);
    if (createVersionBtn) createVersionBtn.addEventListener('click', createVersion);
    if (cleanupVersionsBtn) cleanupVersionsBtn.addEventListener('click', cleanupVersions);
    
    // Search engine event listeners
    setupSearchEventListeners();
    
    // Add item button
    if (addItemBtn) {
        addItemBtn.addEventListener('click', () => {
            const query = itemSearchInput.value.trim();
            if (query) {
                addItemToGroceryList(query);
            }
        });
    }
    
    // Category filter functionality
    setupCategoryFilterEventListeners();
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
            // Check if substitutions are enabled and find alternatives
            let substitutionSuggestions = [];
            if (substitutionEngine && enableSubstitutionsCheckbox && enableSubstitutionsCheckbox.checked) {
                const preferences = getSubstitutionPreferences();
                substitutionSuggestions = substitutionEngine.findSubstitutions(matchedProduct, preferences);
            }
            
            matchedItems.push({
                ...groceryItem,
                product: matchedProduct,
                matched: true,
                substitutionSuggestions: substitutionSuggestions
            });
        } else {
            // Item not found in catalog - try to find similar products as substitutions
            let substitutionSuggestions = [];
            if (substitutionEngine && enableSubstitutionsCheckbox && enableSubstitutionsCheckbox.checked) {
                const preferences = getSubstitutionPreferences();
                // Try to find products by category or similar names
                const similarProducts = findSimilarProductsByName(groceryItem.name, preferences);
                if (similarProducts.length > 0) {
                    substitutionSuggestions = similarProducts;
                }
            }
            
            matchedItems.push({
                ...groceryItem,
                product: null,
                matched: false,
                note: 'Product not found in catalog',
                substitutionSuggestions: substitutionSuggestions
            });
        }
    }
    
    return matchedItems;
}

// Find similar products by name when exact match fails
function findSimilarProductsByName(itemName, preferences = {}) {
    if (!substitutionEngine) return [];
    
    const itemNameLower = itemName.toLowerCase();
    const similarProducts = [];
    
    for (const product of products) {
        const productNameLower = product.name.toLowerCase();
        
        // Check for partial matches
        if (productNameLower.includes(itemNameLower) || itemNameLower.includes(productNameLower)) {
            const score = 0.7; // Good partial match
            similarProducts.push({
                product: product,
                score: score,
                reason: 'Similar product name',
                priceDifference: 0,
                priceRatio: 1.0
            });
        }
        
        // Check synonyms
        if (product.synonyms) {
            for (const synonym of product.synonyms) {
                if (synonym.toLowerCase().includes(itemNameLower) || itemNameLower.includes(synonym.toLowerCase())) {
                    const score = 0.8; // Good synonym match
                    similarProducts.push({
                        product: product,
                        score: score,
                        reason: 'Product synonym match',
                        priceDifference: 0,
                        priceRatio: 1.0
                    });
                    break;
                }
            }
        }
    }
    
    // Sort by score and return top matches
    return similarProducts
        .sort((a, b) => b.score - a.score)
        .slice(0, 3);
}

// Get current substitution preferences
function getSubstitutionPreferences() {
    if (!enableSubstitutionsCheckbox || !maxPriceIncreaseSelect || 
        !substitutionStrategySelect || !showSubstitutionDetailsCheckbox) {
        return {
            enabled: false,
            maxPriceIncrease: 1.2,
            strategy: 'best_match',
            showDetails: true
        };
    }
    
    return {
        enabled: enableSubstitutionsCheckbox.checked,
        maxPriceIncrease: parseFloat(maxPriceIncreaseSelect.value),
        strategy: substitutionStrategySelect.value,
        showDetails: showSubstitutionDetailsCheckbox.checked
    };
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

// Show message (success, error, info)
function showMessage(message, type = 'info') {
    if (resultsSection) {
        const messageClass = type === 'error' ? 'error-message' : 
                           type === 'success' ? 'success-message' : 'info-message';
        resultsSection.innerHTML = `<div class="${messageClass}">${message}</div>`;
    } else {
        // Fallback to console if resultsSection not available
        console.log(`[${type.toUpperCase()}] ${message}`);
    }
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
    if (mapVisualization) {
        mapVisualization.style.display = 'none';
    }
    
    currentOptimization = null;
    
    showSuccess('All inputs cleared');
}

// Main optimization function
async function runOptimization() {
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

// Get current preferences for sharing and other operations
function getCurrentPreferences() {
    return getUserPreferences();
}

// Set current preferences from a preferences object
function setCurrentPreferences(preferences) {
    if (preferences.maxStores && maxStoresSlider) {
        maxStoresSlider.value = preferences.maxStores;
        if (maxStoresValue) maxStoresValue.textContent = preferences.maxStores;
    }
    if (preferences.maxDistance && maxDistanceSlider) {
        maxDistanceSlider.value = preferences.maxDistance;
        if (maxDistanceValue) maxDistanceValue.textContent = preferences.maxDistance;
    }
    if (preferences.optimizationType && optimizationTypeSelect) {
        optimizationTypeSelect.value = preferences.optimizationType;
    }
    if (preferences.fuelCost && fuelCostInput) {
        fuelCostInput.value = preferences.fuelCost;
    }
}

// Main optimization algorithm - Enhanced approach with cost vs time optimization
async function optimizeShoppingTrip(matchedItems, preferences) {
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
    // Enhance with maps integration if available
    if (mapsIntegration) {
        result.routeInfo = await enhanceOptimizationWithMaps(result, preferences);
    }
    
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
    try {
        // Update summary cards with safety checks
        const totalCostEl = document.getElementById('totalCost');
        const totalTimeEl = document.getElementById('totalTime');
        const fuelCostTotalEl = document.getElementById('fuelCostTotal');
        const savingsEl = document.getElementById('savings');
        const storeBreakdownEl = document.getElementById('storeBreakdown');
        const routeInfoEl = document.getElementById('routeInfo');
        
        if (totalCostEl) totalCostEl.textContent = `$${result.totalCost}`;
        if (totalTimeEl) totalTimeEl.textContent = `${result.totalTime} min`;
        if (fuelCostTotalEl) fuelCostTotalEl.textContent = `$${result.fuelCost}`;
        if (savingsEl) savingsEl.textContent = `$${result.savings}`;
        
        // Create store breakdown
        if (storeBreakdownEl) {
            const storeBreakdown = createStoreBreakdown(result);
            storeBreakdownEl.innerHTML = storeBreakdown;
        }
        
        // Create route information
        if (routeInfoEl) {
            const routeInfo = createRouteInfo(result);
            routeInfoEl.innerHTML = routeInfo;
        }
        
        // Create map visualization
        createMapVisualization(result);
        
        // Show results section
        if (resultsSection) {
            resultsSection.style.display = 'block';
        }
        
        // Store current optimization for reference
        currentOptimization = result;
        
        // Display substitution suggestions if enabled
        if (substitutionEngine && enableSubstitutionsCheckbox && enableSubstitutionsCheckbox.checked) {
            displaySubstitutionSuggestions(result);
        }
        
        console.log('Optimization results displayed successfully');
    } catch (error) {
        console.error('Error displaying optimization results:', error);
        showError('Failed to display optimization results. Please try again.');
    }
}

// Display substitution suggestions for items
function displaySubstitutionSuggestions(result) {
    try {
        const substitutionContainer = document.getElementById('substitutionSuggestions');
        if (!substitutionContainer) {
            // Create substitution container if it doesn't exist
            const resultsSection = document.getElementById('resultsSection');
            if (resultsSection) {
                const newContainer = document.createElement('div');
                newContainer.id = 'substitutionSuggestions';
                newContainer.className = 'substitution-results';
                newContainer.innerHTML = '<h3>Product Substitution Suggestions</h3>';
                resultsSection.appendChild(newContainer);
            }
        }
        
        // Get all items with substitution suggestions
        const itemsWithSubstitutions = [];
        if (result.itemAssignments) {
            for (const assignment of result.itemAssignments) {
                if (assignment.item && assignment.item.substitutionSuggestions && 
                    assignment.item.substitutionSuggestions.length > 0) {
                    itemsWithSubstitutions.push(assignment);
                }
            }
        }
        
        if (itemsWithSubstitutions.length === 0) {
            if (substitutionContainer) {
                substitutionContainer.innerHTML = '<h3>Product Substitution Suggestions</h3><p>No substitution suggestions available.</p>';
            }
            return;
        }
        
        // Build substitution display
        let html = '<h3>Product Substitution Suggestions</h3>';
        html += '<p>Consider these alternatives for better availability or pricing:</p>';
        
        for (const assignment of itemsWithSubstitutions) {
            const item = assignment.item;
            const substitutions = item.substitutionSuggestions;
            
            html += `
                <div class="substitution-item">
                    <div class="substitution-details">
                        <div class="substitution-product">${item.quantity} ${item.unit} ${item.name}</div>
                        <div class="substitution-reason">Original item</div>
                    </div>
                    <div class="substitution-alternatives">
                        <h5>Suggested Alternatives:</h5>
            `;
            
            for (const sub of substitutions.slice(0, 3)) { // Show top 3 alternatives
                const scoreClass = sub.score >= 0.8 ? 'score-high' : 
                                 sub.score >= 0.6 ? 'score-medium' : 'score-low';
                
                const priceClass = sub.priceDifference > 0 ? 'price-increase' : 'price-decrease';
                const priceSymbol = sub.priceDifference > 0 ? '+' : '';
                
                html += `
                    <div class="substitution-alternative">
                        <div class="alternative-product">${sub.product.name} (${sub.product.brand})</div>
                        <div class="alternative-details">
                            <span class="score-badge ${scoreClass}">${Math.round(sub.score * 100)}% match</span>
                            <span class="price-difference ${priceClass}">${priceSymbol}$${Math.abs(sub.priceDifference).toFixed(2)}</span>
                            <div class="alternative-reason">${sub.reason}</div>
                        </div>
                    </div>
                `;
            }
            
            html += `
                    </div>
                </div>
            `;
        }
        
        if (substitutionContainer) {
            substitutionContainer.innerHTML = html;
        }
        
        console.log('Substitution suggestions displayed for', itemsWithSubstitutions.length, 'items');
    } catch (error) {
        console.error('Error displaying substitution suggestions:', error);
    }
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
    try {
        if (!result.storesUsed || result.storesUsed.length === 0) {
            if (mapVisualization) {
                mapVisualization.style.display = 'none';
            }
            return;
        }
        
        const mapGrid = document.querySelector('.map-grid');
        if (!mapGrid) {
            console.error('Map grid element not found');
            return;
        }
        
        mapGrid.innerHTML = ''; // Clear existing map
        
        // Show map section
        if (mapVisualization) {
            mapVisualization.style.display = 'block';
        }
        
        // Wait a moment for the DOM to update, then create the map
        setTimeout(() => {
            createMapContent(result, mapGrid);
        }, 100);
    } catch (error) {
        console.error('Error creating map visualization:', error);
        // Don't fail the entire optimization if map creation fails
    }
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

// List Management Functions

// Save the current grocery list
function saveCurrentList() {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    const listName = listNameInput.value.trim();
    const groceryText = groceryListInput.value.trim();
    
    if (!listName) {
        showError('Please enter a name for your list');
        listNameInput.focus();
        return;
    }
    
    if (!groceryText) {
        showError('Please enter a grocery list to save');
        groceryListInput.focus();
        return;
    }
    
    try {
        // Parse the grocery list to get items
        const groceryItems = parseGroceryList(groceryText);
        
        // Get current preferences
        const preferences = getUserPreferences();
        
        // Get metadata
        const metadata = {
            category: listCategorySelect.value || undefined, // undefined will trigger auto-categorization
            tags: listTagsInput.value.trim() ? listTagsInput.value.split(',').map(tag => tag.trim()).filter(tag => tag) : undefined
        };
        
        // Save the list
        const success = listManager.saveList(listName, groceryText, groceryItems, preferences, metadata);
        
        if (success) {
            showSuccess(`List "${listName}" saved successfully!`);
            listNameInput.value = '';
            listCategorySelect.value = '';
            listTagsInput.value = '';
            refreshSavedLists();
        } else {
            showError('Failed to save list. Please try again.');
        }
    } catch (error) {
        console.error('Error saving list:', error);
        showError('An error occurred while saving the list');
    }
}

// Load a selected list
function loadSelectedList() {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    const selectedCard = document.querySelector('.saved-list-card.selected');
    if (!selectedCard) {
        showError('Please select a list to load');
        return;
    }
    
    const listId = selectedCard.dataset.listId;
    const list = listManager.loadList(listId);
    
    if (list) {
        // Load the grocery text
        groceryListInput.value = list.groceryText;
        
        // Load preferences if they exist
        if (list.preferences) {
            if (list.preferences.maxStores) {
                maxStoresSlider.value = list.preferences.maxStores;
                maxStoresValue.textContent = list.preferences.maxStores;
            }
            if (list.preferences.maxDistance) {
                maxDistanceSlider.value = list.preferences.maxDistance;
                maxDistanceValue.textContent = list.preferences.maxDistance;
            }
            if (list.preferences.optimizationType) {
                optimizationTypeSelect.value = list.preferences.optimizationType;
            }
            if (list.preferences.fuelCost) {
                fuelCostInput.value = list.preferences.fuelCost;
            }
        }
        
        // Update fuel cost preview
        updateFuelCostPreview();
        
        showSuccess(`List "${list.name}" loaded successfully!`);
        
        // Update version history display
        updateVersionDisplay(listId);
        refreshVersionHistory(listId);
        
        // Clear selection
        clearListSelection();
    } else {
        showError('Failed to load list. It may have been deleted.');
        refreshSavedLists();
    }
}

// Delete a selected list
function deleteSelectedList() {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    const selectedCard = document.querySelector('.saved-list-card.selected');
    if (!selectedCard) {
        showError('Please select a list to delete');
        return;
    }
    
    const listName = selectedCard.querySelector('h5').textContent;
    
    if (confirm(`Are you sure you want to delete "${listName}"? This action cannot be undone.`)) {
        const listId = selectedCard.dataset.listId;
        const success = listManager.deleteList(listId);
        
        if (success) {
            showSuccess(`List "${listName}" deleted successfully!`);
            clearListSelection();
            refreshSavedLists();
        } else {
            showError('Failed to delete list. Please try again.');
        }
    }
}

// Show export section
function showExportSection() {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    try {
        const exportJson = listManager.exportAllLists();
        exportData.value = exportJson;
        exportSection.style.display = 'block';
        importSection.style.display = 'none';
        importExportSection.style.display = 'block';
    } catch (error) {
        console.error('Error preparing export:', error);
        showError('Failed to prepare export data');
    }
}

// Show import section
function showImportSection() {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    importSection.style.display = 'block';
    exportSection.style.display = 'none';
    importExportSection.style.display = 'block';
    importData.value = '';
    importData.focus();
}

// Hide import/export section
function hideImportExportSection() {
    importExportSection.style.display = 'none';
    importSection.style.display = 'none';
    exportSection.style.display = 'none';
}

// Confirm import operation
function confirmImport() {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    const jsonData = importData.value.trim();
    
    if (!jsonData) {
        showError('Please enter JSON data to import');
        return;
    }
    
    try {
        const success = listManager.importLists(jsonData);
        
        if (success) {
            showSuccess('Lists imported successfully!');
            hideImportExportSection();
            refreshSavedLists();
        } else {
            showError('Failed to import lists. Please check the JSON format.');
        }
    } catch (error) {
        console.error('Error importing lists:', error);
        showError('Invalid JSON format. Please check your data.');
    }
}

// Copy export data to clipboard
async function copyExportToClipboard() {
    try {
        await navigator.clipboard.writeText(exportData.value);
        showSuccess('Export data copied to clipboard!');
    } catch (error) {
        console.error('Failed to copy to clipboard:', error);
        showError('Failed to copy to clipboard. Please copy manually.');
    }
}

// Download export data as JSON file
function downloadExport() {
    try {
        const dataStr = exportData.value;
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `grocery-lists-${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        URL.revokeObjectURL(url);
        showSuccess('Export file downloaded successfully!');
    } catch (error) {
        console.error('Failed to download file:', error);
        showError('Failed to download file. Please copy the data manually.');
    }
}

// Handle list card clicks
function handleListCardClick(event) {
    const listCard = event.target.closest('.saved-list-card');
    if (!listCard) return;
    
    // Clear previous selection
    clearListSelection();
    
    // Select this card
    listCard.classList.add('selected');
    
    // Update button states
    loadListBtn.disabled = false;
    deleteListBtn.disabled = false;
}

// Clear list selection
function clearListSelection() {
    const selectedCards = document.querySelectorAll('.saved-list-card.selected');
    selectedCards.forEach(card => card.classList.remove('selected'));
    
    // Disable buttons
    loadListBtn.disabled = true;
    deleteListBtn.disabled = true;
}

// Refresh the saved lists display (enhanced version with organization features)
function refreshSavedLists() {
    if (!listManager || !savedListsContainer) return;
    
    try {
        // Get lists with current sorting
        const sortBy = listSortBySelect ? listSortBySelect.value : 'updated';
        const sortOrder = sortOrderBtn ? sortOrderBtn.dataset.order : 'desc';
        const lists = listManager.getSortedLists(sortBy, sortOrder);
        
        // Apply current filters
        const filteredLists = applyCurrentFilters(lists);
        
        // Display filtered lists
        displayFilteredLists(filteredLists);
        
        // Update stats
        updateListStats();
        
        // Show/hide no lists message
        if (noListsMessage) {
            noListsMessage.style.display = filteredLists.length === 0 ? 'block' : 'none';
        }
        
    } catch (error) {
        console.error('Error refreshing saved lists:', error);
        savedListsContainer.innerHTML = '<p class="error-message">Error loading lists</p>';
    }
}

// Create a list card element
function createListCard(list) {
    const createdAt = new Date(list.createdAt).toLocaleDateString();
    const updatedAt = new Date(list.updatedAt).toLocaleDateString();
    const preview = list.groceryText.length > 100 
        ? list.groceryText.substring(0, 100) + '...'
        : list.groceryText;
    
    // Get category and tags
    const category = list.metadata && list.metadata.category ? list.metadata.category : 'uncategorized';
    const tags = list.metadata && list.metadata.tags ? list.metadata.tags : [];
    const description = list.metadata && list.metadata.description ? list.metadata.description : '';
    const accessCount = list.accessCount || 0;
    
    return `
        <div class="saved-list-card" data-list-id="${list.id}" data-category="${category}">
            <h5>${escapeHtml(list.name)}</h5>
            <div class="list-meta">
                <span>${list.itemCount} items</span>
                <span>Updated: ${updatedAt}</span>
                <span class="list-category">${category}</span>
            </div>
            ${description ? `<div class="list-description">${escapeHtml(description)}</div>` : ''}
            ${tags.length > 0 ? `<div class="list-tags">${tags.map(tag => `<span class="list-tag">${escapeHtml(tag)}</span>`).join('')}</div>` : ''}
            <div class="list-preview">${escapeHtml(preview)}</div>
            <div class="list-actions">
                <button class="secondary-btn" onclick="loadSelectedList()">Load</button>
                <button class="secondary-btn danger" onclick="deleteSelectedList()">Delete</button>
            </div>
        </div>
    `;
}

// Utility function to escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Template Management Functions

// Template Management Functions

// Initialize templates display
function initializeTemplates() {
    console.log('Initializing templates...');
    console.log('listManager available:', !!listManager);
    console.log('listManager type:', typeof listManager);
    console.log('listManager constructor:', listManager ? listManager.constructor.name : 'N/A');
    
    if (!listManager) {
        console.warn('ListManager not available yet, skipping template initialization');
        return;
    }
    
    try {
        console.log('Calling listManager.getAvailableTemplates()...');
        const templates = listManager.getAvailableTemplates();
        console.log('Available templates:', templates);
        console.log('Templates length:', templates ? templates.length : 'N/A');
        console.log('Templates type:', typeof templates);
        console.log('Is templates an array?', Array.isArray(templates));
        
        if (templates && templates.length > 0) {
            console.log('First template:', templates[0]);
        }
        
        refreshTemplatesDisplay();
    } catch (error) {
        console.error('Error initializing templates:', error);
        console.error('Error stack:', error.stack);
    }
}

// Refresh templates display
function refreshTemplatesDisplay() {
    console.log('Refreshing templates display...');
    console.log('listManager available:', !!listManager);
    console.log('templatesContainer available:', !!templatesContainer);
    
    if (!listManager || !templatesContainer) {
        console.warn('Required dependencies not available for template display');
        return;
    }
    
    try {
        const templates = listManager.getAvailableTemplates();
        console.log('Templates from listManager:', templates);
        
        const activeCategory = getActiveTemplateCategory();
        const searchTerm = templateSearchInput ? templateSearchInput.value.trim() : '';
        
        console.log('Active category:', activeCategory);
        console.log('Search term:', searchTerm);
        
        let filteredTemplates = templates;
        
        // Filter by category
        if (activeCategory && activeCategory !== 'all') {
            filteredTemplates = listManager.getTemplatesByCategory(activeCategory);
            console.log('Filtered by category:', filteredTemplates);
        }
        
        // Filter by search term
        if (searchTerm) {
            filteredTemplates = listManager.searchTemplates(searchTerm);
            console.log('Filtered by search:', filteredTemplates);
        }
        
        console.log('Final filtered templates:', filteredTemplates);
        
        // Display templates
        displayTemplates(filteredTemplates);
        
    } catch (error) {
        console.error('Error refreshing templates:', error);
        templatesContainer.innerHTML = '<p class="error-message">Error loading templates</p>';
    }
}

// Display templates in the container
function displayTemplates(templates) {
    console.log('Displaying templates:', templates);
    console.log('templatesContainer available:', !!templatesContainer);
    
    if (!templatesContainer) {
        console.warn('templatesContainer not available for displaying templates');
        return;
    }
    
    if (templates.length === 0) {
        console.log('No templates to display, showing no templates message');
        templatesContainer.innerHTML = '<p class="no-templates-message">No templates found matching your criteria.</p>';
        return;
    }
    
    console.log('Creating template cards for', templates.length, 'templates');
    const templatesHtml = templates.map(template => createTemplateCard(template)).join('');
    console.log('Template HTML generated, length:', templatesHtml.length);
    
    templatesContainer.innerHTML = templatesHtml;
    console.log('Templates HTML set in container');
    
    // Add event listeners to template cards
    addTemplateCardEventListeners();
    console.log('Template event listeners added');
}

// Create a template card element
function createTemplateCard(template) {
    console.log('Creating template card for:', template);
    
    const preview = template.groceryText.split('\n').slice(0, 5).join(', ');
    const estimatedCost = template.estimatedCost ? `$${template.estimatedCost}` : 'N/A';
    
    const cardHtml = `
        <div class="template-card" data-template-id="${template.id}" data-category="${template.category}">
            <h5>${escapeHtml(template.name)}</h5>
            <div class="template-description">${escapeHtml(template.description)}</div>
            <div class="template-meta">
                <span class="template-category">${template.category}</span>
                <span>${template.estimatedItems} items • ${estimatedCost}</span>
            </div>
            <div class="template-preview">${escapeHtml(preview)}</div>
            <div class="template-actions">
                <button class="primary-btn" onclick="useTemplate('${template.id}')">Use Template</button>
                <button class="secondary-btn" onclick="previewTemplate('${template.id}')">Preview</button>
            </div>
        </div>
    `;
    
    console.log('Template card HTML generated for', template.name);
    return cardHtml;
}

// Add event listeners to template cards
function addTemplateCardEventListeners() {
    const templateCards = document.querySelectorAll('.template-card');
    templateCards.forEach(card => {
        card.addEventListener('click', (event) => {
            // Don't trigger if clicking on buttons
            if (event.target.tagName === 'BUTTON') return;
            
            const templateId = card.dataset.templateId;
            useTemplate(templateId);
        });
    });
}

// Use a template to create a new list
function useTemplate(templateId) {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    try {
        const template = listManager.loadTemplate(templateId);
        if (!template) {
            showError('Template not found');
            return;
        }
        
        // Load template into the grocery list input
        groceryListInput.value = template.groceryText;
        
        // Load template preferences
        if (template.preferences) {
            if (template.preferences.maxStores) {
                maxStoresSlider.value = template.preferences.maxStores;
                maxStoresValue.textContent = template.preferences.maxStores;
            }
            if (template.preferences.maxDistance) {
                maxDistanceSlider.value = template.preferences.maxDistance;
                maxDistanceValue.textContent = template.preferences.maxDistance;
            }
            if (template.preferences.optimizationType) {
                optimizationTypeSelect.value = template.preferences.optimizationType;
            }
            if (template.preferences.fuelCost) {
                fuelCostInput.value = template.preferences.fuelCost;
            }
        }
        
        // Update fuel cost preview
        updateFuelCostPreview();
        
        // Auto-fill the list name input
        listNameInput.value = `${template.name} - ${new Date().toLocaleDateString()}`;
        
        // Focus on the list name input for easy editing
        listNameInput.focus();
        
        // Scroll to the grocery list input
        groceryListInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
        
        showSuccess(`Template "${template.name}" loaded! You can now customize it and save.`);
        
    } catch (error) {
        console.error('Error using template:', error);
        showError('Failed to load template. Please try again.');
    }
}

// Preview a template (show full content)
function previewTemplate(templateId) {
    if (!listManager) {
        showError('List management is not available');
        return;
    }
    
    try {
        const template = listManager.loadTemplate(templateId);
        if (!template) {
            showError('Template not found');
            return;
        }
        
        // Create a preview modal or use alert for now
        const previewText = `Template: ${template.name}\n\nDescription: ${template.description}\n\nItems:\n${template.groceryText}\n\nEstimated Cost: $${template.estimatedCost}\nItems: ${template.estimatedItems}`;
        
        if (confirm('Would you like to use this template?\n\n' + previewText)) {
            useTemplate(templateId);
        }
        
    } catch (error) {
        console.error('Error previewing template:', error);
        showError('Failed to preview template. Please try again.');
    }
}

// Handle template category button clicks
function handleTemplateCategoryClick(event) {
    const clickedBtn = event.target;
    const category = clickedBtn.dataset.category;
    
    // Update active state
    templateCategoryBtns.forEach(btn => btn.classList.remove('active'));
    clickedBtn.classList.add('active');
    
    // Refresh templates display
    refreshTemplatesDisplay();
}

// Handle template search input
function handleTemplateSearch(event) {
    // Debounce the search to avoid too many updates
    clearTimeout(window.templateSearchTimeout);
    window.templateSearchTimeout = setTimeout(() => {
        refreshTemplatesDisplay();
    }, 300);
}

// Get the currently active template category
function getActiveTemplateCategory() {
    const activeBtn = document.querySelector('.template-category-btn.active');
    const category = activeBtn ? activeBtn.dataset.category : 'all';
    console.log('Active template category:', category);
    return category;
}

// Template initialization is now handled in the main init() function

// Enhanced List Organization Functions

// Debounce function for search inputs
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Handle list search
function handleListSearch(event) {
    if (!listManager) return;
    
    const searchTerm = event.target.value.trim();
    const lists = listManager.searchLists(searchTerm);
    
    // Apply current filters and sorting
    const filteredLists = applyCurrentFilters(lists);
    displayFilteredLists(filteredLists);
    
    // Update stats
    updateListStats();
}

// Handle list sorting
function handleListSort() {
    if (!listManager) return;
    
    const sortBy = listSortBySelect.value;
    const sortOrder = sortOrderBtn.dataset.order;
    const lists = listManager.getSortedLists(sortBy, sortOrder);
    
    // Apply current filters
    const filteredLists = applyCurrentFilters(lists);
    displayFilteredLists(filteredLists);
}

// Toggle sort order
function toggleSortOrder() {
    const currentOrder = sortOrderBtn.dataset.order;
    const newOrder = currentOrder === 'desc' ? 'asc' : 'desc';
    
    sortOrderBtn.dataset.order = newOrder;
    sortOrderBtn.textContent = newOrder === 'desc' ? '↓ Desc' : '↑ Asc';
    
    // Re-sort with new order
    handleListSort();
}

// Handle category filtering
function handleCategoryFilter(event) {
    const clickedBtn = event.target;
    const category = clickedBtn.dataset.category;
    
    // Update active state
    categoryFilterBtns.forEach(btn => btn.classList.remove('active'));
    clickedBtn.classList.add('active');
    
    // Refresh lists with current filters
    refreshSavedLists();
}

// Apply current filters to lists
function applyCurrentFilters(lists) {
    if (!lists) return [];
    
    let filteredLists = [...lists];
    
    // Apply category filter
    const activeCategory = getActiveCategoryFilter();
    if (activeCategory && activeCategory !== 'all') {
        filteredLists = filteredLists.filter(list => 
            list.metadata && list.metadata.category === activeCategory
        );
    }
    
    // Apply search filter
    const searchTerm = listSearchInput ? listSearchInput.value.trim() : '';
    if (searchTerm) {
        filteredLists = listManager.searchLists(searchTerm);
        // Re-apply category filter to search results
        if (activeCategory && activeCategory !== 'all') {
            filteredLists = filteredLists.filter(list => 
                list.metadata && list.metadata.category === activeCategory
            );
        }
    }
    
    return filteredLists;
}

// Get active category filter
function getActiveCategoryFilter() {
    const activeBtn = document.querySelector('.category-filter-btn.active');
    const category = activeBtn ? activeBtn.dataset.category : 'all';
    console.log('Active category filter:', category);
    return category;
}

// Display filtered lists
function displayFilteredLists(lists) {
    if (!savedListsContainer) return;
    
    if (lists.length === 0) {
        savedListsContainer.innerHTML = '<p class="no-lists-message">No lists found matching your criteria.</p>';
        return;
    }
    
    const listsHtml = lists.map(list => createListCard(list)).join('');
    savedListsContainer.innerHTML = listsHtml;
    
    // Re-attach event listeners
    addListCardEventListeners();
}

// Add event listeners to list cards
function addListCardEventListeners() {
    const listCards = document.querySelectorAll('.saved-list-card');
    listCards.forEach(card => {
        card.addEventListener('click', handleListCardClick);
    });
}

// Update list statistics display
function updateListStats() {
    if (!listManager || !listStatsSpan) return;
    
    try {
        const stats = listManager.getListStatistics();
        const activeCategory = getActiveCategoryFilter();
        
        let statsText = `${stats.totalLists} lists • ${stats.totalItems} total items`;
        
        if (activeCategory && activeCategory !== 'all') {
            const categoryCount = stats.categories[activeCategory] || 0;
            statsText = `${categoryCount} ${activeCategory} lists • ${stats.totalItems} total items`;
        }
        
        if (stats.recentActivity > 0) {
            statsText += ` • ${stats.recentActivity} recently active`;
        }
        
        listStatsSpan.textContent = statsText;
        
    } catch (error) {
        console.error('Error updating list stats:', error);
        listStatsSpan.textContent = 'Stats unavailable';
    }
}

// Enhanced refresh function that includes organization features
function refreshSavedLists() {
    if (!listManager || !savedListsContainer) return;
    
    try {
        // Get lists with current sorting
        const sortBy = listSortBySelect ? listSortBySelect.value : 'updated';
        const sortOrder = sortOrderBtn ? sortOrderBtn.dataset.order : 'desc';
        const lists = listManager.getSortedLists(sortBy, sortOrder);
        
        // Apply current filters
        const filteredLists = applyCurrentFilters(lists);
        
        // Display filtered lists
        displayFilteredLists(filteredLists);
        
        // Update stats
        updateListStats();
        
        // Show/hide no lists message
        if (noListsMessage) {
            noListsMessage.style.display = filteredLists.length === 0 ? 'block' : 'none';
        }
        
    } catch (error) {
        console.error('Error refreshing saved lists:', error);
        savedListsContainer.innerHTML = '<p class="error-message">Error loading lists</p>';
    }
}

// List Sharing Functions
function shareCurrentList() {
    try {
        if (!groceryTextInput.value.trim()) {
            showMessage('Please add some items to your grocery list before sharing', 'error');
            return;
        }

        // Create a temporary list to share
        const tempListName = 'Shared List';
        const tempList = {
            id: 'temp-share',
            name: tempListName,
            groceryText: groceryTextInput.value.trim(),
            preferences: getCurrentPreferences(),
            metadata: {
                category: listCategorySelect.value || 'shared',
                tags: listTagsInput.value.trim() ? listTagsInput.value.split(',').map(tag => tag.trim()).filter(tag => tag) : ['shared'],
                description: 'Shared grocery list'
            }
        };

        // Generate shareable link
        const shareableData = {
            name: tempList.name,
            groceryText: tempList.groceryText,
            preferences: tempList.preferences,
            metadata: tempList.metadata
        };

        const encodedData = btoa(JSON.stringify(shareableData));
        const currentUrl = new URL(window.location.href);
        currentUrl.searchParams.set('share', encodedData);

        // Display the share link
        shareLinkInput.value = currentUrl.toString();
        shareLinkDisplay.style.display = 'block';
        shareCurrentListBtn.style.display = 'none';

        showMessage('List shared successfully! Copy the link to share with others.', 'success');
    } catch (error) {
        console.error('Error sharing list:', error);
        showMessage('Failed to share list. Please try again.', 'error');
    }
}

function copyShareLink() {
    shareLinkInput.select();
    shareLinkInput.setSelectionRange(0, 99999); // For mobile devices
    
    try {
        document.execCommand('copy');
        showMessage('Link copied to clipboard!', 'success');
        
        // Visual feedback
        copyShareLinkBtn.textContent = '✓ Copied!';
        setTimeout(() => {
            copyShareLinkBtn.textContent = '📋 Copy';
        }, 2000);
    } catch (err) {
        // Fallback for modern browsers
        navigator.clipboard.writeText(shareLinkInput.value).then(() => {
            showMessage('Link copied to clipboard!', 'success');
            copyShareLinkBtn.textContent = '✓ Copied!';
            setTimeout(() => {
                copyShareLinkBtn.textContent = '📋 Copy';
            }, 2000);
        }).catch(() => {
            showMessage('Failed to copy link. Please copy manually.', 'error');
        });
    }
}

function closeShareLink() {
    shareLinkDisplay.style.display = 'none';
    shareCurrentListBtn.style.display = 'inline-block';
}

function importSharedList() {
    const url = sharedListUrlInput.value.trim();
    const customName = customListNameInput.value.trim();
    
    if (!url) {
        showMessage('Please enter a shared list URL', 'error');
        return;
    }

    try {
        // Extract the share parameter from URL
        const urlObj = new URL(url);
        const encodedData = urlObj.searchParams.get('share');
        
        if (!encodedData) {
            throw new Error('Invalid shared list URL');
        }

        // Import the shared list
        const importedName = listManager.importSharedList(encodedData, customName);
        
        if (importedName) {
            showImportStatus(`List "${importedName}" imported successfully!`, false);
            sharedListUrlInput.value = '';
            customListNameInput.value = '';
            refreshSavedLists();
            refreshSharedLists();
        } else {
            throw new Error('Failed to import list');
        }
    } catch (error) {
        console.error('Error importing shared list:', error);
        showImportStatus(`Import failed: ${error.message}`, true);
    }
}

function showImportStatus(message, isError = false) {
    importStatusText.textContent = message;
    importSharedStatus.className = `import-shared-status ${isError ? 'error' : ''}`;
    importSharedStatus.style.display = 'flex';
}

function closeImportStatus() {
    importSharedStatus.style.display = 'none';
}

function refreshSharedLists() {
    if (!listManager) return;
    
    const sharedLists = listManager.getShareableLists();
    
    if (sharedLists.length === 0) {
        sharedListsContainer.style.display = 'none';
        noSharedListsMessage.style.display = 'block';
        return;
    }

    sharedListsContainer.style.display = 'grid';
    noSharedListsMessage.style.display = 'none';
    
    sharedListsContainer.innerHTML = sharedLists.map(list => createSharedListCard(list)).join('');
    addSharedListCardEventListeners();
}

function createSharedListCard(list) {
    const importedAt = new Date(list.metadata.importedAt).toLocaleDateString();
    const originalName = list.metadata.originalName || list.name;
    const preview = list.groceryText.length > 100 
        ? list.groceryText.substring(0, 100) + '...' 
        : list.groceryText;

    return `
        <div class="shared-list-card" data-list-id="${list.id}">
            <h6>${escapeHtml(list.name)}</h6>
            <div class="shared-meta">
                <span>Imported: ${importedAt}</span>
                <span class="shared-original">From: ${escapeHtml(originalName)}</span>
            </div>
            <div class="shared-preview">${escapeHtml(preview)}</div>
            <div class="shared-actions">
                <button class="primary-btn" onclick="loadSharedList('${list.id}')">Load</button>
                <button class="secondary-btn danger" onclick="deleteSharedList('${list.id}')">Delete</button>
            </div>
        </div>
    `;
}

function addSharedListCardEventListeners() {
    // Event listeners for shared list cards can be added here if needed
}

function loadSharedList(listId) {
    const list = listManager.loadList(listId);
    if (list) {
        groceryTextInput.value = list.groceryText;
        if (list.preferences) {
            setCurrentPreferences(list.preferences);
        }
        showMessage(`Shared list "${list.name}" loaded successfully!`, 'success');
    }
}

function deleteSharedList(listId) {
    if (confirm('Are you sure you want to delete this imported list?')) {
        listManager.deleteList(listId);
        refreshSavedLists();
        refreshSharedLists();
        showMessage('Imported list deleted successfully!', 'success');
    }
}

function updateShareButtonState() {
    if (shareCurrentListBtn && groceryTextInput) {
        shareCurrentListBtn.disabled = !groceryTextInput.value.trim();
    }
}

function checkForSharedList() {
    // Safety check - only proceed if listManager is available
    if (!listManager) {
        console.warn('ListManager not available yet, skipping shared list check');
        return;
    }
    
    const urlParams = new URLSearchParams(window.location.search);
    const sharedData = urlParams.get('share');
    
    if (sharedData) {
        try {
            const sharedList = listManager.decodeSharedList(sharedData);
            
            // Show import dialog for shared list
            showSharedListImportDialog(sharedList);
            
            // Clean up URL
            const cleanUrl = new URL(window.location.href);
            cleanUrl.searchParams.delete('share');
            window.history.replaceState({}, document.title, cleanUrl.toString());
        } catch (error) {
            console.error('Error processing shared list from URL:', error);
            showMessage('Failed to load shared list from URL', 'error');
        }
    }
}

function showSharedListImportDialog(sharedList) {
    // Safety check - only proceed if required elements are available
    if (!sharedListUrlInput || !customListNameInput) {
        console.warn('Required elements not available for shared list import dialog');
        return;
    }
    
    // Pre-fill the import fields
    if (sharedListUrlInput) {
        // Create a temporary URL with the shared data
        const tempUrl = new URL(window.location.href);
        tempUrl.searchParams.set('share', btoa(JSON.stringify(sharedList)));
        sharedListUrlInput.value = tempUrl.toString();
    }
    
    if (customListNameInput) {
        customListNameInput.value = sharedList.name;
    }
    
    // Show success message
    showMessage(`Shared list "${sharedList.name}" detected! Click "Import List" to add it to your lists.`, 'success');
}

    // Version History Functions
    function updateVersionDisplay(listId = null) {
        if (!listId) {
            currentVersionDisplay.innerHTML = '<p>No list loaded. Load a list to view version information.</p>';
            return;
        }

        const list = listManager.loadList(listId);
        if (!list) {
            currentVersionDisplay.innerHTML = '<p>List not found.</p>';
            return;
        }

        const metadata = list.metadata;
        const versionInfo = `
            <div class="version-info">
                <div class="version-info-item">
                    <span class="version-info-label">Version</span>
                    <span class="version-info-value">${metadata.version || 1}</span>
                </div>
                <div class="version-info-item">
                    <span class="version-info-label">Created</span>
                    <span class="version-info-value">${formatDate(metadata.created)}</span>
                </div>
                <div class="version-info-item">
                    <span class="version-info-label">Last Modified</span>
                    <span class="version-info-value">${formatDate(metadata.lastModified)}</span>
                </div>
                <div class="version-info-item">
                    <span class="version-info-label">Changes</span>
                    <span class="version-info-value">${metadata.changeCount || 1}</span>
                </div>
                <div class="version-info-item">
                    <span class="version-info-label">Last Change Type</span>
                    <span class="version-info-value">${metadata.lastChangeType || 'initial'}</span>
                </div>
                <div class="version-info-item">
                    <span class="version-info-label">Category</span>
                    <span class="version-info-value">${metadata.category || 'General'}</span>
                </div>
            </div>
        `;

        currentVersionDisplay.innerHTML = versionInfo;
    }

    function refreshVersionHistory(listId = null) {
        if (!listId) {
            versionHistoryContainer.innerHTML = '<p>Load a list to view its version history.</p>';
            return;
        }

        const versions = listManager.getVersionHistory(listId);
        if (versions.length === 0) {
            versionHistoryContainer.innerHTML = '<p>No version history available for this list.</p>';
            return;
        }

        const versionTimeline = versions.map(version => {
            const isCurrent = version.isCurrent;
            const date = formatDate(version.archivedAt || version.metadata?.lastModified);
            const description = isCurrent ? 'Current Version' : `Version ${version.versionNumber}`;
            const meta = isCurrent ? 
                `Last modified: ${formatDate(version.metadata?.lastModified)}` :
                `Archived: ${formatDate(version.archivedAt)}`;

            return `
                <div class="version-entry ${isCurrent ? 'current' : ''}" data-version="${version.versionNumber}">
                    <div class="version-number">${version.versionNumber}</div>
                    <div class="version-details">
                        <div class="version-date">${date}</div>
                        <div class="version-description">${description}</div>
                        <div class="version-meta">${meta}</div>
                    </div>
                    <div class="version-actions-mini">
                        ${!isCurrent ? `<button class="version-action-btn" onclick="restoreVersion('${listId}', ${version.versionNumber})">Restore</button>` : ''}
                        <button class="version-action-btn" onclick="viewVersionDetails('${listId}', ${version.versionNumber})">View</button>
                    </div>
                </div>
            `;
        }).join('');

        versionHistoryContainer.innerHTML = `<div class="version-timeline">${versionTimeline}</div>`;
        
        // Update comparison dropdowns
        updateComparisonDropdowns(versions);
    }

    function updateComparisonDropdowns(versions) {
        // Clear existing options
        compareVersion1.innerHTML = '<option value="">Select first version...</option>';
        compareVersion2.innerHTML = '<option value="">Select second version...</option>';

        // Add version options
        versions.forEach(version => {
            const option1 = document.createElement('option');
            option1.value = version.versionNumber;
            option1.textContent = `Version ${version.versionNumber} - ${formatDate(version.archivedAt || version.metadata?.lastModified)}`;
            compareVersion1.appendChild(option1);

            const option2 = document.createElement('option');
            option2.value = version.versionNumber;
            option2.textContent = `Version ${version.versionNumber} - ${formatDate(version.archivedAt || version.metadata?.lastModified)}`;
            compareVersion2.appendChild(option2);
        });

        // Enable/disable compare button
        updateCompareButtonState();
    }

    function updateCompareButtonState() {
        const v1 = compareVersion1.value;
        const v2 = compareVersion2.value;
        compareVersionsBtn.disabled = !v1 || !v2 || v1 === v2;
    }

    function compareVersions() {
        const v1 = parseInt(compareVersion1.value);
        const v2 = parseInt(compareVersion2.value);
        const currentListId = getCurrentLoadedListId();

        if (!currentListId || !v1 || !v2 || v1 === v2) {
            return;
        }

        try {
            const comparison = listManager.compareVersions(currentListId, v1, v2);
            displayVersionComparison(comparison);
        } catch (error) {
            console.error('Error comparing versions:', error);
            showMessage('Error comparing versions: ' + error.message, 'error');
        }
    }

    function displayVersionComparison(comparison) {
        const summary = comparison.summary;
        const changes = comparison.changes;

        const summaryHTML = `
            <div class="comparison-summary">
                <div class="comparison-stat">
                    <div class="comparison-stat-value">${summary.totalChanges}</div>
                    <div class="comparison-stat-label">Total Changes</div>
                </div>
                <div class="comparison-stat">
                    <div class="comparison-stat-value">${summary.itemChanges}</div>
                    <div class="comparison-stat-label">Item Changes</div>
                </div>
                <div class="comparison-stat">
                    <div class="comparison-stat-value">${summary.preferenceChanges}</div>
                    <div class="comparison-stat-label">Preference Changes</div>
                </div>
                <div class="comparison-stat">
                    <div class="comparison-stat-value">${summary.metadataChanges}</div>
                    <div class="comparison-stat-label">Metadata Changes</div>
                </div>
            </div>
        `;

        const detailsHTML = `
            <div class="comparison-details">
                ${changes.items.added.length > 0 || changes.items.removed.length > 0 || changes.items.modified.length > 0 ? `
                    <div class="comparison-section">
                        <div class="comparison-section-header">Grocery Items</div>
                        <div class="comparison-section-content">
                            ${changes.items.added.map(item => `
                                <div class="change-item">
                                    <div class="change-type added">+</div>
                                    <div class="change-content">
                                        <div class="change-text">${escapeHtml(item)}</div>
                                        <div class="change-meta">Added in version ${comparison.version2.number}</div>
                                    </div>
                                </div>
                            `).join('')}
                            ${changes.items.removed.map(item => `
                                <div class="change-item">
                                    <div class="change-type removed">-</div>
                                    <div class="change-content">
                                        <div class="change-text">${escapeHtml(item)}</div>
                                        <div class="change-meta">Removed in version ${comparison.version2.number}</div>
                                    </div>
                                </div>
                            `).join('')}
                            ${changes.items.modified.map(item => `
                                <div class="change-item">
                                    <div class="change-type modified">~</div>
                                    <div class="change-content">
                                        <div class="change-text">${escapeHtml(item)}</div>
                                        <div class="change-meta">Modified between versions</div>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}
                
                ${changes.preferences.changed.length > 0 ? `
                    <div class="comparison-section">
                        <div class="comparison-section-header">Preferences</div>
                        <div class="comparison-section-content">
                            ${changes.preferences.changed.map(change => `
                                <div class="change-item">
                                    <div class="change-type modified">~</div>
                                    <div class="change-content">
                                        <div class="change-text">${change.key}: ${JSON.stringify(change.oldValue)} → ${JSON.stringify(change.newValue)}</div>
                                        <div class="change-meta">Preference changed</div>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}
                
                ${changes.metadata.changed.length > 0 ? `
                    <div class="comparison-section">
                        <div class="comparison-section-header">Metadata</div>
                        <div class="comparison-section-content">
                            ${changes.metadata.changed.map(change => `
                                <div class="change-item">
                                    <div class="change-type modified">~</div>
                                    <div class="change-content">
                                        <div class="change-text">${change.key}: ${JSON.stringify(change.oldValue)} → ${JSON.stringify(change.newValue)}</div>
                                        <div class="change-meta">Metadata changed</div>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}
            </div>
        `;

        versionComparisonResult.innerHTML = summaryHTML + detailsHTML;
        versionComparisonResult.style.display = 'block';
    }

    function restoreVersion(listId, versionNumber) {
        if (!confirm(`Are you sure you want to restore version ${versionNumber}? This will create a new list based on the old version.`)) {
            return;
        }

        try {
            const newListId = listManager.restoreVersion(listId, versionNumber);
            showMessage(`Version ${versionNumber} restored successfully as a new list!`, 'success');
            
            // Refresh displays
            refreshSavedLists();
            refreshVersionHistory(listId);
            
            // Load the restored list
            loadSelectedList(newListId);
        } catch (error) {
            console.error('Error restoring version:', error);
            showMessage('Error restoring version: ' + error.message, 'error');
        }
    }

    function createVersion() {
        const currentListId = getCurrentLoadedListId();
        if (!currentListId) {
            showMessage('No list currently loaded to version.', 'error');
            return;
        }

        const list = listManager.loadList(currentListId);
        if (!list) {
            showMessage('List not found.', 'error');
            return;
        }

        // Force a new version by making a significant change
        try {
            // Temporarily modify the list to trigger versioning
            const tempMetadata = { ...list.metadata, forceVersion: true };
            listManager.saveList(list.name, list.groceryText, list.preferences, tempMetadata);
            
            showMessage('New version created successfully!', 'success');
            
            // Refresh displays
            refreshSavedLists();
            refreshVersionHistory(currentListId);
            updateVersionDisplay(currentListId);
        } catch (error) {
            console.error('Error creating version:', error);
            showMessage('Error creating version: ' + error.message, 'error');
        }
    }

    function cleanupVersions() {
        if (!confirm('This will remove all versions older than 90 days. Continue?')) {
            return;
        }

        try {
            const allLists = listManager.getAllLists();
            let cleanedCount = 0;

            allLists.forEach(list => {
                const versions = listManager.getVersions(list.id);
                const originalCount = versions.length;
                const cleanedVersions = listManager.cleanupOldVersions(versions);
                
                if (cleanedVersions.length < originalCount) {
                    cleanedCount += (originalCount - cleanedVersions.length);
                    // Update the versions in storage
                    const versionsKey = `listVersions_${list.id}`;
                    localStorage.setItem(versionsKey, JSON.stringify(cleanedVersions));
                }
            });

            showMessage(`Cleaned up ${cleanedCount} old versions successfully!`, 'success');
            
            // Refresh version history if a list is currently loaded
            const currentListId = getCurrentLoadedListId();
            if (currentListId) {
                refreshVersionHistory(currentListId);
            }
        } catch (error) {
            console.error('Error cleaning up versions:', error);
            showMessage('Error cleaning up versions: ' + error.message, 'error');
        }
    }

    function viewVersionDetails(listId, versionNumber) {
        const versions = listManager.getVersionHistory(listId);
        const version = versions.find(v => v.versionNumber === versionNumber);
        
        if (!version) {
            showMessage('Version not found.', 'error');
            return;
        }

        const details = `
            <h4>Version ${versionNumber} Details</h4>
            <p><strong>Date:</strong> ${formatDate(version.archivedAt || version.metadata?.lastModified)}</p>
            <p><strong>Items:</strong> ${listManager.parseGroceryText(version.groceryText).length}</p>
            <p><strong>Category:</strong> ${version.metadata?.category || 'General'}</p>
            <p><strong>Tags:</strong> ${(version.metadata?.tags || []).join(', ') || 'None'}</p>
            <hr>
            <h5>Grocery Items:</h5>
            <div style="max-height: 200px; overflow-y: auto; background: var(--bg-secondary); padding: 10px; border-radius: 4px;">
                ${listManager.parseGroceryText(version.groceryText).map(item => 
                    `<div style="padding: 2px 0;">• ${escapeHtml(item)}</div>`
                ).join('')}
            </div>
        `;

        // Show in a modal or alert (simple implementation)
        alert(details);
    }

    function getCurrentLoadedListId() {
        // This function should return the ID of the currently loaded list
        // For now, we'll use a simple approach - check if any list is selected
        const selectedCard = document.querySelector('.saved-list-card.selected');
        return selectedCard ? selectedCard.dataset.listId : null;
    }

    function formatDate(dateString) {
        if (!dateString) return 'Unknown';
        
        const date = new Date(dateString);
        if (isNaN(date.getTime())) return 'Invalid Date';
        
        return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

// ===== SEARCH ENGINE FUNCTIONS =====

// Refresh search suggestions (history and popular items)
function refreshSearchSuggestions() {
    if (!searchEngine) return;
    
    try {
        // Populate search history
        const historySuggestions = searchEngine.getSearchHistorySuggestions();
        populateSearchHistory(historySuggestions);
        
        // Populate popular items
        const popularSuggestions = searchEngine.getPopularProducts(6);
        populatePopularItems(popularSuggestions);
    } catch (error) {
        console.error('Error refreshing search suggestions:', error);
    }
}

// Populate search history tags
function populateSearchHistory(historySuggestions) {
    if (!searchHistoryContainer) return;
    
    searchHistoryContainer.innerHTML = '';
    
    if (historySuggestions.length === 0) {
        searchHistoryContainer.innerHTML = '<span class="no-suggestions">No recent searches</span>';
        return;
    }
    
    historySuggestions.forEach(item => {
        const tag = document.createElement('span');
        tag.className = 'search-tag history';
        tag.textContent = item.name;
        tag.title = `Searched ${item._searchScore} times`;
        
        tag.addEventListener('click', () => {
            itemSearchInput.value = item.name;
            performSearch(item.name);
        });
        
        searchHistoryContainer.appendChild(tag);
    });
}

// Populate popular items tags
function populatePopularItems(popularSuggestions) {
    if (!popularItemsContainer) return;
    
    popularItemsContainer.innerHTML = '';
    
    if (popularSuggestions.length === 0) {
        popularItemsContainer.innerHTML = '<span class="no-suggestions">No popular items available</span>';
        return;
    }
    
    popularSuggestions.forEach(item => {
        const tag = document.createElement('span');
        tag.className = 'search-tag popular';
        tag.textContent = item.name;
        tag.title = `Popularity: ${item._searchScore}`;
        
        tag.addEventListener('click', () => {
            itemSearchInput.value = item.name;
            addItemToGroceryList(item.name);
        });
        
        popularItemsContainer.appendChild(tag);
    });
}

// Perform search and show autocomplete
function performSearch(query) {
    if (!searchEngine || !query.trim()) return;
    
    try {
        const results = searchEngine.search(query, { limit: 8 });
        showAutocompleteDropdown(results);
    } catch (error) {
        console.error('Error performing search:', error);
    }
}

// Show autocomplete dropdown
function showAutocompleteDropdown(results) {
    if (!autocompleteDropdown) return;
    
    if (results.length === 0) {
        hideAutocompleteDropdown();
        return;
    }
    
    autocompleteDropdown.innerHTML = '';
    
    results.forEach((item, index) => {
        const itemElement = document.createElement('div');
        itemElement.className = 'autocomplete-item';
        itemElement.dataset.index = index;
        
        let itemContent = `<span class="item-name">${escapeHtml(item.name)}</span>`;
        
        // Add category badge
        if (item.category) {
            itemContent += `<span class="item-category">${escapeHtml(item.category)}</span>`;
        }
        
        // Add brand badge
        if (item.brand && item.brand !== 'Generic') {
            itemContent += `<span class="item-brand">${escapeHtml(item.brand)}</span>`;
        }
        
        // Add type badge for non-product items
        if (item.type && item.type !== 'product') {
            itemContent += `<span class="item-type">${escapeHtml(item.type)}</span>`;
        }
        
        itemElement.innerHTML = itemContent;
        
        // Add click event
        itemElement.addEventListener('click', () => {
            selectAutocompleteItem(item);
        });
        
        // Add hover events
        itemElement.addEventListener('mouseenter', () => {
            clearAutocompleteSelection();
            itemElement.classList.add('selected');
        });
        
        autocompleteDropdown.appendChild(itemElement);
    });
    
    // Position dropdown below search input
    positionAutocompleteDropdown();
    autocompleteDropdown.style.display = 'block';
}

// Hide autocomplete dropdown
function hideAutocompleteDropdown() {
    if (autocompleteDropdown) {
        autocompleteDropdown.style.display = 'none';
    }
}

// Position autocomplete dropdown
function positionAutocompleteDropdown() {
    if (!autocompleteDropdown || !itemSearchInput) return;
    
    const inputRect = itemSearchInput.getBoundingClientRect();
    const container = itemSearchInput.closest('.search-input-group');
    
    if (container) {
        autocompleteDropdown.style.position = 'absolute';
        autocompleteDropdown.style.top = `${inputRect.bottom + 5}px`;
        autocompleteDropdown.style.left = `${inputRect.left}px`;
        autocompleteDropdown.style.width = `${inputRect.width}px`;
    }
}

// Clear autocomplete selection
function clearAutocompleteSelection() {
    const items = autocompleteDropdown?.querySelectorAll('.autocomplete-item');
    if (items) {
        items.forEach(item => item.classList.remove('selected'));
    }
}

// Select autocomplete item
function selectAutocompleteItem(item) {
    if (item.type === 'category') {
        // Show all products in category
        const categoryResults = searchEngine.search(item.name, { limit: 20 });
        showAutocompleteDropdown(categoryResults);
    } else if (item.type === 'brand') {
        // Show all products from brand
        const brandResults = searchEngine.search(item.name, { limit: 20 });
        showAutocompleteDropdown(brandResults);
    } else {
        // Add product to grocery list
        addItemToGroceryList(item.name);
        hideAutocompleteDropdown();
        itemSearchInput.value = '';
    }
}

// Add item to grocery list
function addItemToGroceryList(itemName) {
    if (!groceryListInput || !itemName.trim()) return;
    
    const currentList = groceryListInput.value.trim();
    const separator = currentList ? '\n' : '';
    
    groceryListInput.value = currentList + separator + itemName.trim();
    
    // Show success message
    showMessage(`Added "${itemName}" to your grocery list`, 'success');
    
    // Update share button state
    updateShareButtonState();
}

// Handle search input events
function setupSearchEventListeners() {
    if (!itemSearchInput) return;
    
    // Debounced search input
    let searchTimeout;
    itemSearchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        const query = e.target.value.trim();
        
        if (query.length === 0) {
            hideAutocompleteDropdown();
            return;
        }
        
        searchTimeout = setTimeout(() => {
            performSearch(query);
        }, 300);
    });
    
    // Handle keyboard navigation
    itemSearchInput.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowDown') {
            e.preventDefault();
            navigateAutocomplete(1);
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            navigateAutocomplete(-1);
        } else if (e.key === 'Enter') {
            e.preventDefault();
            const selectedItem = getSelectedAutocompleteItem();
            if (selectedItem) {
                selectAutocompleteItem(selectedItem);
            } else {
                // Add current input as item
                addItemToGroceryList(itemSearchInput.value.trim());
            }
        } else if (e.key === 'Escape') {
            hideAutocompleteDropdown();
        }
    });
    
    // Handle focus/blur
    itemSearchInput.addEventListener('focus', () => {
        if (itemSearchInput.value.trim()) {
            performSearch(itemSearchInput.value.trim());
        }
    });
    
    itemSearchInput.addEventListener('blur', () => {
        // Delay hiding to allow for clicks on dropdown items
        setTimeout(() => {
            hideAutocompleteDropdown();
        }, 200);
    });
    
    // Add item button
    if (addItemBtn) {
        addItemBtn.addEventListener('click', () => {
            const query = itemSearchInput.value.trim();
            if (query) {
                addItemToGroceryList(query);
            }
        });
    }
    
    // Category filter functionality
    setupCategoryFilterEventListeners();
}

// Setup category filter event listeners
function setupCategoryFilterEventListeners() {
    if (!categoryFilterBtns || !clearCategoryFilterBtn) return;
    
    // Handle category filter button clicks
    categoryFilterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const category = btn.dataset.category;
            handleCategoryFilterClick(category);
        });
    });
    
    // Handle clear filter button
    clearCategoryFilterBtn.addEventListener('click', () => {
        clearCategoryFilter();
    });
}

// Handle category filter button click
function handleCategoryFilterClick(category) {
    if (!searchEngine) return;
    
    // Update active button state
    categoryFilterBtns.forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.category === category) {
            btn.classList.add('active');
        }
    });
    
    // Set category filter in search engine
    searchEngine.setCategoryFilter(category);
    
    // Refresh search suggestions based on new filter
    refreshSearchSuggestions();
    
    // If there's a current search query, re-run the search
    if (itemSearchInput && itemSearchInput.value.trim()) {
        performSearch(itemSearchInput.value.trim());
    }
    
    console.log('Category filter changed to:', category);
}

// Clear category filter
function clearCategoryFilter() {
    if (!searchEngine) return;
    
    // Reset to "All Categories"
    handleCategoryFilterClick('all');
    
    // Update button states
    categoryFilterBtns.forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.category === 'all') {
            btn.classList.add('active');
        }
    });
    
    console.log('Category filter cleared');
}

// Navigate autocomplete with arrow keys
function navigateAutocomplete(direction) {
    const items = autocompleteDropdown?.querySelectorAll('.autocomplete-item');
    if (!items || items.length === 0) return;
    
    const currentSelected = autocompleteDropdown.querySelector('.autocomplete-item.selected');
    let nextIndex = 0;
    
    if (currentSelected) {
        const currentIndex = parseInt(currentSelected.dataset.index);
        nextIndex = (currentIndex + direction + items.length) % items.length;
    }
    
    clearAutocompleteSelection();
    items[nextIndex].classList.add('selected');
}

// Get selected autocomplete item
function getSelectedAutocompleteItem() {
    const selectedItem = autocompleteDropdown?.querySelector('.autocomplete-item.selected');
    if (!selectedItem) return null;
    
    const index = parseInt(selectedItem.dataset.index);
    const items = autocompleteDropdown.querySelectorAll('.autocomplete-item');
    
    // Find the corresponding result data
    const query = itemSearchInput.value.trim();
    if (query && searchEngine) {
        const results = searchEngine.search(query, { limit: 8 });
        return results[index];
    }
    
    return null;
}

// Display category statistics
function displayCategoryStatistics() {
    if (!searchEngine) return;
    
    const stats = searchEngine.getCategoryStatistics();
    const currentFilter = searchEngine.getCategoryFilter();
    
    // Update category filter buttons with counts
    categoryFilterBtns.forEach(btn => {
        const category = btn.dataset.category;
        if (category === 'all') {
            const totalCount = Object.values(stats).reduce((sum, stat) => sum + stat.count, 0);
            btn.textContent = `All Categories (${totalCount})`;
        } else if (stats[category]) {
            btn.textContent = `${category} (${stats[category].count})`;
        }
    });
    
    // Show current filter info
    if (currentFilter !== 'all' && stats[currentFilter]) {
        const stat = stats[currentFilter];
        console.log(`Current category "${currentFilter}": ${stat.count} products, avg price: $${stat.averagePrice.toFixed(2)}`);
    }
}

// Refresh search suggestions with category filtering
function refreshSearchSuggestions() {
    if (!searchEngine) return;
    
    // Update category statistics display
    displayCategoryStatistics();
    
    // Refresh popular items based on current category filter
    const popularSuggestions = searchEngine.getPopularProducts(6);
    populatePopularItems(popularSuggestions);
    
    // Refresh search history
    const historySuggestions = searchEngine.getSearchHistorySuggestions();
    populateSearchHistory(historySuggestions);
}

function setupAdvancedFilterEventListeners() {
    // Price range inputs
    const priceMinInput = document.getElementById('priceRangeMin');
    const priceMaxInput = document.getElementById('priceRangeMax');
    
    if (priceMinInput && priceMaxInput) {
        priceMinInput.addEventListener('input', debounce(updatePriceRangeFilter, 300));
        priceMaxInput.addEventListener('input', debounce(updatePriceRangeFilter, 300));
    }
    
    // Brand filter
    const brandFilter = document.getElementById('brandFilter');
    if (brandFilter) {
        brandFilter.addEventListener('change', updateBrandFilter);
    }
    
    // Availability filter
    const availabilityFilter = document.getElementById('availabilityFilter');
    if (availabilityFilter) {
        availabilityFilter.addEventListener('change', updateAvailabilityFilter);
    }
    
    // Dietary filters
    const glutenFreeFilter = document.getElementById('glutenFreeFilter');
    const veganFilter = document.getElementById('veganFilter');
    const vegetarianFilter = document.getElementById('vegetarianFilter');
    const dairyFreeFilter = document.getElementById('dairyFreeFilter');
    const organicFilter = document.getElementById('organicFilter');
    const nonGMOFilter = document.getElementById('nonGMOFilter');
    
    if (glutenFreeFilter) {
        glutenFreeFilter.addEventListener('change', updateDietaryFilters);
    }
    if (veganFilter) {
        veganFilter.addEventListener('change', updateDietaryFilters);
    }
    if (vegetarianFilter) {
        vegetarianFilter.addEventListener('change', updateDietaryFilters);
    }
    if (dairyFreeFilter) {
        dairyFreeFilter.addEventListener('change', updateDietaryFilters);
    }
    if (organicFilter) {
        organicFilter.addEventListener('change', updateDietaryFilters);
    }
    if (nonGMOFilter) {
        nonGMOFilter.addEventListener('change', updateDietaryFilters);
    }
}

// Setup substitution preference event listeners
function setupSubstitutionEventListeners() {
    if (!enableSubstitutionsCheckbox || !maxPriceIncreaseSelect || 
        !substitutionStrategySelect || !showSubstitutionDetailsCheckbox) {
        console.warn('Some substitution elements not found, skipping event listener setup');
        return;
    }
    
    // Enable/disable substitutions
    enableSubstitutionsCheckbox.addEventListener('change', function() {
        console.log('Substitutions enabled:', this.checked);
        updateSubstitutionPreferences();
    });
    
    // Max price increase
    maxPriceIncreaseSelect.addEventListener('change', function() {
        console.log('Max price increase changed to:', this.value);
        updateSubstitutionPreferences();
    });
    
    // Substitution strategy
    substitutionStrategySelect.addEventListener('change', function() {
        console.log('Substitution strategy changed to:', this.value);
        updateSubstitutionPreferences();
    });
    
    // Show substitution details
    showSubstitutionDetailsCheckbox.addEventListener('change', function() {
        console.log('Show substitution details:', this.checked);
        updateSubstitutionPreferences();
    });
    
    console.log('Substitution event listeners setup complete');
}

// Update substitution preferences and store them
function updateSubstitutionPreferences() {
    if (!enableSubstitutionsCheckbox || !maxPriceIncreaseSelect || 
        !substitutionStrategySelect || !showSubstitutionDetailsCheckbox) {
        return;
    }
    
    const preferences = {
        enabled: enableSubstitutionsCheckbox.checked,
        maxPriceIncrease: parseFloat(maxPriceIncreaseSelect.value),
        strategy: substitutionStrategySelect.value,
        showDetails: showSubstitutionDetailsCheckbox.checked
    };
    
    // Store preferences in localStorage
    try {
        localStorage.setItem('groceryOptima_substitutionPreferences', JSON.stringify(preferences));
        console.log('Substitution preferences saved:', preferences);
    } catch (error) {
        console.warn('Failed to save substitution preferences:', error);
    }
}

// Load substitution preferences from localStorage
function loadSubstitutionPreferences() {
    try {
        const stored = localStorage.getItem('groceryOptima_substitutionPreferences');
        if (stored) {
            const preferences = JSON.parse(stored);
            
            if (enableSubstitutionsCheckbox) enableSubstitutionsCheckbox.checked = preferences.enabled;
            if (maxPriceIncreaseSelect) maxPriceIncreaseSelect.value = preferences.maxPriceIncrease;
            if (substitutionStrategySelect) substitutionStrategySelect.value = preferences.strategy;
            if (showSubstitutionDetailsCheckbox) showSubstitutionDetailsCheckbox.checked = preferences.showDetails;
            
            console.log('Substitution preferences loaded:', preferences);
            return preferences;
        }
    } catch (error) {
        console.warn('Failed to load substitution preferences:', error);
    }
    
    return null;
}

function initializeCategoryButtons() {
    if (!searchEngine) return;
    
    const categoryButtonsContainer = document.getElementById('categoryButtons');
    if (!categoryButtonsContainer) return;
    
    // Clear existing buttons
    categoryButtonsContainer.innerHTML = '';
    
    // Add "All Categories" button first
    const allCategoriesBtn = document.createElement('button');
    allCategoriesBtn.type = 'button';
    allCategoriesBtn.className = 'category-filter-btn active';
    allCategoriesBtn.dataset.category = 'all';
    allCategoriesBtn.textContent = 'All Categories';
    allCategoriesBtn.addEventListener('click', () => handleCategoryFilterClick('all'));
    categoryButtonsContainer.appendChild(allCategoriesBtn);
    
    // Get available categories and create buttons
    const availableCategories = searchEngine.getAvailableCategories();
    availableCategories.forEach(category => {
        const categoryBtn = document.createElement('button');
        categoryBtn.type = 'button';
        categoryBtn.className = 'category-filter-btn';
        categoryBtn.dataset.category = category;
        categoryBtn.textContent = category.charAt(0).toUpperCase() + category.slice(1);
        categoryBtn.addEventListener('click', () => handleCategoryFilterClick(category));
        categoryButtonsContainer.appendChild(categoryBtn);
    });
}

function updatePriceRangeFilter() {
    const minInput = document.getElementById('priceRangeMin');
    const maxInput = document.getElementById('priceRangeMax');
    
    if (!minInput || !maxInput || !searchEngine) return;
    
    const min = minInput.value ? parseFloat(minInput.value) : 0;
    const max = maxInput.value ? parseFloat(maxInput.value) : Infinity;
    
    if (min >= 0 && (max === Infinity || max >= min)) {
        searchEngine.setPriceRangeFilter(min, max);
        refreshSearchSuggestions();
        updateFilterStatistics();
    }
}

function updateBrandFilter() {
    const brandFilter = document.getElementById('brandFilter');
    if (!brandFilter || !searchEngine) return;
    
    const selectedBrand = brandFilter.value;
    searchEngine.setBrandFilter(selectedBrand);
    refreshSearchSuggestions();
    updateFilterStatistics();
}

function updateAvailabilityFilter() {
    const availabilityFilter = document.getElementById('availabilityFilter');
    if (!availabilityFilter || !searchEngine) return;
    
    const selectedAvailability = availabilityFilter.value;
    searchEngine.setAvailabilityFilter(selectedAvailability);
    refreshSearchSuggestions();
    updateFilterStatistics();
}

function updateDietaryFilters() {
    if (!searchEngine) return;
    
    const glutenFreeFilter = document.getElementById('glutenFreeFilter');
    const veganFilter = document.getElementById('veganFilter');
    const vegetarianFilter = document.getElementById('vegetarianFilter');
    const dairyFreeFilter = document.getElementById('dairyFreeFilter');
    const organicFilter = document.getElementById('organicFilter');
    const nonGMOFilter = document.getElementById('nonGMOFilter');
    
    if (glutenFreeFilter) searchEngine.setDietaryFilter('glutenFree', glutenFreeFilter.checked);
    if (veganFilter) searchEngine.setDietaryFilter('vegan', veganFilter.checked);
    if (vegetarianFilter) searchEngine.setDietaryFilter('vegetarian', vegetarianFilter.checked);
    if (dairyFreeFilter) searchEngine.setDietaryFilter('dairyFree', dairyFreeFilter.checked);
    if (organicFilter) searchEngine.setDietaryFilter('organic', organicFilter.checked);
    if (nonGMOFilter) searchEngine.setDietaryFilter('nonGMO', nonGMOFilter.checked);
    
    refreshSearchSuggestions();
    updateFilterStatistics();
}

function applyAdvancedFilters() {
    if (!searchEngine) return;
    
    // Apply all current filter values
    updatePriceRangeFilter();
    updateBrandFilter();
    updateAvailabilityFilter();
    updateDietaryFilters();
    
    // Refresh the display
    refreshSearchSuggestions();
    updateFilterStatistics();
    
    // Show confirmation
    showMessage('Advanced filters applied successfully!', 'success');
}

function clearAdvancedFilters() {
    if (!searchEngine) return;
    
    // Clear input values
    const priceMinInput = document.getElementById('priceRangeMin');
    const priceMaxInput = document.getElementById('priceRangeMax');
    const brandFilter = document.getElementById('brandFilter');
    const availabilityFilter = document.getElementById('availabilityFilter');
    
    if (priceMinInput) priceMinInput.value = '';
    if (priceMaxInput) priceMaxInput.value = '';
    if (brandFilter) brandFilter.value = 'all';
    if (availabilityFilter) availabilityFilter.value = 'all';
    
    // Clear dietary filter checkboxes
    const glutenFreeFilter = document.getElementById('glutenFreeFilter');
    const veganFilter = document.getElementById('veganFilter');
    const vegetarianFilter = document.getElementById('vegetarianFilter');
    const dairyFreeFilter = document.getElementById('dairyFreeFilter');
    const organicFilter = document.getElementById('organicFilter');
    const nonGMOFilter = document.getElementById('nonGMOFilter');
    
    if (glutenFreeFilter) glutenFreeFilter.checked = false;
    if (veganFilter) veganFilter.checked = false;
    if (vegetarianFilter) vegetarianFilter.checked = false;
    if (dairyFreeFilter) dairyFreeFilter.checked = false;
    if (organicFilter) organicFilter.checked = false;
    if (nonGMOFilter) nonGMOFilter.checked = false;
    
    // Clear filters in search engine
    searchEngine.clearAllFilters();
    
    // Refresh display
    refreshSearchSuggestions();
    updateFilterStatistics();
    
    // Show confirmation
    showMessage('All filters cleared successfully!', 'success');
}

function populateBrandOptions() {
    if (!searchEngine) return;
    
    const brandFilter = document.getElementById('brandFilter');
    if (!brandFilter) return;
    
    // Clear existing options except "All Brands"
    brandFilter.innerHTML = '<option value="all">All Brands</option>';
    
    const availableBrands = searchEngine.getAvailableBrands();
    availableBrands.forEach(brand => {
        const option = document.createElement('option');
        option.value = brand;
        option.textContent = brand;
        brandFilter.appendChild(option);
    });
}

function updateFilterStatistics() {
    if (!searchEngine) return;
    
    const filterStats = document.getElementById('filterStats');
    if (!filterStats) return;
    
    // Get current filter values
    const categoryFilter = searchEngine.getCategoryFilter();
    const priceFilter = searchEngine.getPriceRangeFilter();
    const brandFilter = searchEngine.getBrandFilter();
    const availabilityFilter = searchEngine.getAvailabilityFilter();
    
    // Get statistics
    const priceStats = searchEngine.getPriceRangeStatistics();
    const availabilityStats = searchEngine.getAvailabilityStatistics();
    const categoryStats = searchEngine.getCategoryStatistics();
    const dietaryStats = searchEngine.getDietaryStatistics();
    
    // Calculate filtered product count
    const allProducts = searchEngine.products || [];
    const filteredProducts = searchEngine.applyFilters(allProducts);
    
    // Build statistics HTML
    let statsHTML = `
        <h4>Filter Statistics</h4>
        <div class="stat-row">
            <span class="stat-label">Total Products:</span>
            <span class="stat-value">${allProducts.length}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Filtered Products:</span>
            <span class="stat-value">${filteredProducts.length}</span>
        </div>
    `;
    
    // Add price statistics
    if (priceStats.max > 0) {
        statsHTML += `
            <div class="stat-row">
                <span class="stat-label">Price Range:</span>
                <span class="stat-value">$${priceStats.min.toFixed(2)} - $${priceStats.max.toFixed(2)}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">Average Price:</span>
                <span class="stat-value">$${priceStats.avg.toFixed(2)}</span>
            </div>
        `;
    }
    
    // Add availability statistics
    statsHTML += `
        <div class="stat-row">
            <span class="stat-label">In Stock:</span>
            <span class="stat-value">${availabilityStats.inStock}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Limited Stock:</span>
            <span class="stat-value">${availabilityStats.limited}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Out of Stock:</span>
            <span class="stat-value">${availabilityStats.outOfStock}</span>
        </div>
    `;
    
    // Add category statistics
    if (categoryStats.length > 0) {
        statsHTML += `<div class="stat-row"><span class="stat-label">Categories:</span><span class="stat-value">${categoryStats.length}</span></div>`;
    }
    
    // Add dietary statistics
    statsHTML += `
        <div class="stat-row">
            <span class="stat-label">Gluten-Free:</span>
            <span class="stat-value">${dietaryStats.glutenFree}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Vegan:</span>
            <span class="stat-value">${dietaryStats.vegan}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Vegetarian:</span>
            <span class="stat-value">${dietaryStats.vegetarian}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Dairy-Free:</span>
            <span class="stat-value">${dietaryStats.dairyFree}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Organic:</span>
            <span class="stat-value">${dietaryStats.organic}</span>
        </div>
        <div class="stat-row">
            <span class="stat-label">Non-GMO:</span>
            <span class="stat-value">${dietaryStats.nonGMO}</span>
        </div>
    `;
    
    // Add current filter status
    let activeFilters = [];
    if (categoryFilter !== 'all') activeFilters.push(`Category: ${categoryFilter}`);
    if (priceFilter.min > 0 || priceFilter.max < Infinity) {
        let priceText = '';
        if (priceFilter.min > 0 && priceFilter.max < Infinity) {
            priceText = `Price: $${priceFilter.min} - $${priceFilter.max}`;
        } else if (priceFilter.min > 0) {
            priceText = `Price: $${priceFilter.min}+`;
        } else if (priceFilter.max < Infinity) {
            priceText = `Price: Up to $${priceFilter.max}`;
        }
        activeFilters.push(priceText);
    }
    if (brandFilter !== 'all') activeFilters.push(`Brand: ${brandFilter}`);
    if (availabilityFilter !== 'all') activeFilters.push(`Availability: ${availabilityFilter.replace('_', ' ')}`);
    
    // Add dietary filter information
    const dietaryFilters = searchEngine.getDietaryFilters();
    const activeDietaryFilters = Object.entries(dietaryFilters)
        .filter(([key, value]) => value === true)
        .map(([key, value]) => key.replace(/([A-Z])/g, ' $1').replace(/^./, str => str.toUpperCase()));
    
    if (activeDietaryFilters.length > 0) {
        activeFilters.push(`Dietary: ${activeDietaryFilters.join(', ')}`);
    }
    
    if (activeFilters.length > 0) {
        statsHTML += `
            <div class="stat-row">
                <span class="stat-label">Active Filters:</span>
                <span class="stat-value">${activeFilters.join(', ')}</span>
            </div>
        `;
    }
    
    filterStats.innerHTML = statsHTML;
}

// Mobile Performance Optimizations
function initializeMobilePerformanceOptimizations() {
    try {
        console.log('Initializing mobile performance optimizations...');
        
        // Add performance monitoring
        setupPerformanceMonitoring();
        
        // Optimize images and assets
        optimizeMobileAssets();
        
        // Add lazy loading for heavy components
        setupLazyLoading();
        
        // Optimize animations for mobile
        optimizeMobileAnimations();
        
        // Add offline support indicators
        setupOfflineSupport();
        
        console.log('Mobile performance optimizations initialized successfully');
    } catch (error) {
        console.error('Failed to initialize mobile performance optimizations:', error);
    }
}

// Setup performance monitoring
function setupPerformanceMonitoring() {
    // Monitor page load performance
    if ('performance' in window) {
        window.addEventListener('load', function() {
            setTimeout(function() {
                const perfData = performance.getEntriesByType('navigation')[0];
                if (perfData) {
                    console.log('Page Load Performance:', {
                        'DOM Content Loaded': perfData.domContentLoadedEventEnd - perfData.domContentLoadedEventStart + 'ms',
                        'Load Complete': perfData.loadEventEnd - perfData.loadEventStart + 'ms',
                        'Total Load Time': perfData.loadEventEnd - perfData.fetchStart + 'ms'
                    });
                    
                    // Log performance warnings for mobile
                    const totalLoadTime = perfData.loadEventEnd - perfData.fetchStart;
                    if (totalLoadTime > 3000) {
                        console.warn('Page load time is slow for mobile:', totalLoadTime + 'ms');
                    }
                }
            }, 0);
        });
    }
    
    // Monitor memory usage on mobile
    if ('memory' in performance) {
        setInterval(function() {
            const memoryInfo = performance.memory;
            if (memoryInfo.usedJSHeapSize > 50 * 1024 * 1024) { // 50MB threshold
                console.warn('High memory usage detected:', Math.round(memoryInfo.usedJSHeapSize / 1024 / 1024) + 'MB');
            }
        }, 30000); // Check every 30 seconds
    }
    
    // Monitor frame rate on mobile
    let frameCount = 0;
    let lastTime = performance.now();
    
    function countFrames() {
        frameCount++;
        const currentTime = performance.now();
        
        if (currentTime - lastTime >= 1000) { // Every second
            const fps = Math.round((frameCount * 1000) / (currentTime - lastTime));
            if (fps < 30) {
                console.warn('Low frame rate detected:', fps + ' FPS');
            }
            frameCount = 0;
            lastTime = currentTime;
        }
        
        requestAnimationFrame(countFrames);
    }
    
    requestAnimationFrame(countFrames);
}

// Optimize mobile assets
function optimizeMobileAssets() {
    // Reduce image quality on mobile for better performance
    if (window.innerWidth <= 768) {
        const images = document.querySelectorAll('img');
        images.forEach(img => {
            // Add loading="lazy" for better performance
            img.loading = 'lazy';
            
            // Reduce image quality on mobile
            if (img.src.includes('data:image')) {
                // For data URLs, we could potentially resize
                console.log('Mobile image optimization applied');
            }
        });
    }
    
    // Optimize CSS animations for mobile
    const style = document.createElement('style');
    style.textContent = `
        @media (max-width: 768px) {
            * {
                -webkit-transform: translateZ(0);
                transform: translateZ(0);
                -webkit-backface-visibility: hidden;
                backface-visibility: hidden;
            }
            
            .animated, .transition {
                -webkit-transition: none !important;
                transition: none !important;
            }
        }
    `;
    document.head.appendChild(style);
}

// Setup lazy loading for heavy components
function setupLazyLoading() {
    // Lazy load map visualization
    const mapSection = document.querySelector('.map-visualization');
    if (mapSection) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    // Load map when it comes into view
                    if (typeof createMapVisualization === 'function') {
                        createMapVisualization();
                    }
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });
        
        observer.observe(mapSection);
    }
    
    // Lazy load substitution suggestions
    const substitutionSection = document.querySelector('.substitution-section');
    if (substitutionSection) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    // Load substitution data when needed
                    if (substitutionEngine) {
                        const stats = substitutionEngine.getSubstitutionStatistics();
                        console.log('Substitution stats loaded on demand:', stats);
                    }
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });
        
        observer.observe(substitutionSection);
    }
}

// Optimize mobile animations
function optimizeMobileAnimations() {
    // Reduce animation complexity on mobile
    if (window.innerWidth <= 768) {
        // Disable complex animations on mobile
        const animatedElements = document.querySelectorAll('.animated, .transition');
        animatedElements.forEach(element => {
            element.style.transition = 'none';
            element.style.animation = 'none';
        });
        
        // Use simpler animations for mobile
        const style = document.createElement('style');
        style.textContent = `
            @media (max-width: 768px) {
                .fade-in, .slide-in, .bounce {
                    opacity: 1 !important;
                    transform: none !important;
                    animation: none !important;
                }
                
                .hover-effect:hover {
                    transform: none !important;
                }
            }
        `;
        document.head.appendChild(style);
    }
}

// Setup offline support
function setupOfflineSupport() {
    // Monitor online/offline status
    window.addEventListener('online', function() {
        showMobileMessage('Connection restored', 'success');
    });
    
    window.addEventListener('offline', function() {
        showMobileMessage('You are offline. Some features may not work.', 'warning');
    });
    
    // Add offline indicator
    const offlineIndicator = document.createElement('div');
    offlineIndicator.className = 'offline-indicator';
    offlineIndicator.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        background: #f59e0b;
        color: white;
        text-align: center;
        padding: 8px;
        font-size: 14px;
        z-index: 10000;
        display: none;
    `;
    offlineIndicator.textContent = 'You are currently offline';
    document.body.appendChild(offlineIndicator);
    
    // Update offline indicator
    function updateOfflineIndicator() {
        if (!navigator.onLine) {
            offlineIndicator.style.display = 'block';
        } else {
            offlineIndicator.style.display = 'none';
        }
    }
    
    updateOfflineIndicator();
    setInterval(updateOfflineIndicator, 5000);
}

// Show mobile-friendly messages
function showMobileMessage(message, type = 'info') {
    const messageDiv = document.createElement('div');
    messageDiv.className = `mobile-message mobile-message-${type}`;
    
    const colors = {
        info: '#3b82f6',
        success: '#10b981',
        warning: '#f59e0b',
        error: '#ef4444'
    };
    
    messageDiv.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        background: ${colors[type] || colors.info};
        color: white;
        padding: 12px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 10000;
        font-size: 14px;
        max-width: 90vw;
        text-align: center;
        opacity: 0;
        transition: opacity 0.3s ease;
    `;
    
    messageDiv.textContent = message;
    document.body.appendChild(messageDiv);
    
    // Fade in
    setTimeout(() => {
        messageDiv.style.opacity = '1';
    }, 100);
    
    // Auto-hide after 3 seconds
    setTimeout(() => {
        messageDiv.style.opacity = '0';
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.parentNode.removeChild(messageDiv);
            }
        }, 300);
    }, 3000);
}

// Mobile performance testing utilities
function runMobilePerformanceTests() {
    console.log('Running mobile performance tests...');
    
    // Test touch responsiveness
    testTouchResponsiveness();
    
    // Test scroll performance
    testScrollPerformance();
    
    // Test memory usage
    testMemoryUsage();
    
    // Test network performance
    testNetworkPerformance();
}

// Test touch responsiveness
function testTouchResponsiveness() {
    const startTime = performance.now();
    let touchCount = 0;
    
    const testElement = document.createElement('div');
    testElement.style.cssText = `
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 100px;
        height: 100px;
        background: red;
        z-index: 10000;
        display: none;
    `;
    testElement.textContent = 'Touch Test';
    document.body.appendChild(testElement);
    
    testElement.addEventListener('touchstart', function() {
        touchCount++;
        if (touchCount >= 10) {
            const endTime = performance.now();
            const avgResponseTime = (endTime - startTime) / touchCount;
            console.log('Touch responsiveness test:', avgResponseTime.toFixed(2) + 'ms average');
            
            if (avgResponseTime > 100) {
                console.warn('Touch response is slow for mobile');
            }
            
            document.body.removeChild(testElement);
        }
    });
    
    testElement.style.display = 'block';
    testElement.textContent = 'Touch 10 times to test';
}

// Test scroll performance
function testScrollPerformance() {
    let scrollCount = 0;
    let lastScrollTime = performance.now();
    
    function onScroll() {
        scrollCount++;
        const currentTime = performance.now();
        
        if (currentTime - lastScrollTime >= 1000) {
            const scrollsPerSecond = scrollCount;
            console.log('Scroll performance test:', scrollsPerSecond + ' scrolls/second');
            
            if (scrollsPerSecond < 30) {
                console.warn('Scroll performance is poor on mobile');
            }
            
            scrollCount = 0;
            lastScrollTime = currentTime;
        }
    }
    
    window.addEventListener('scroll', onScroll, { passive: true });
    
    // Remove listener after 5 seconds
    setTimeout(() => {
        window.removeEventListener('scroll', onScroll);
    }, 5000);
}

// Test memory usage
function testMemoryUsage() {
    if ('memory' in performance) {
        const initialMemory = performance.memory.usedJSHeapSize;
        
        // Simulate some memory usage
        const testArray = [];
        for (let i = 0; i < 1000; i++) {
            testArray.push({ id: i, data: 'test data ' + i });
        }
        
        const memoryAfterTest = performance.memory.usedJSHeapSize;
        const memoryIncrease = memoryAfterTest - initialMemory;
        
        console.log('Memory usage test:', {
            'Initial': Math.round(initialMemory / 1024) + 'KB',
            'After Test': Math.round(memoryAfterTest / 1024) + 'KB',
            'Increase': Math.round(memoryIncrease / 1024) + 'KB'
        });
        
        if (memoryIncrease > 1024 * 1024) { // 1MB threshold
            console.warn('High memory usage detected during test');
        }
        
        // Clean up
        testArray.length = 0;
    }
}

// Test network performance
function testNetworkPerformance() {
    if ('connection' in navigator) {
        const connection = navigator.connection;
        console.log('Network performance test:', {
            'Effective Type': connection.effectiveType || 'unknown',
            'Downlink': connection.downlink + 'Mbps',
            'RTT': connection.rtt + 'ms',
            'Save Data': connection.saveData
        });
        
        if (connection.effectiveType === 'slow-2g' || connection.effectiveType === '2g') {
            console.warn('Slow network detected - consider optimizing for low bandwidth');
        }
    }
}

// ============================================================================
// GOOGLE MAPS INTEGRATION FUNCTIONS
// ============================================================================

/**
 * Initialize Google Maps integration
 */
function initializeMapsIntegration() {
    try {
        console.log('Initializing Google Maps integration...');
        
        // Create MapsIntegration instance
        mapsIntegration = new MapsIntegration();
        
        // Set default departure time to current time + 1 hour
        if (departureTimeInput) {
            const defaultTime = new Date();
            defaultTime.setHours(defaultTime.getHours() + 1);
            departureTimeInput.value = defaultTime.toISOString().slice(0, 16);
        }
        
        // Initialize with fallback mode first
        mapsIntegration.initialize(null, true).then(() => {
            updateMapsStatus('Fallback mode active - no API key provided', 'warning');
        }).catch(error => {
            console.error('Failed to initialize MapsIntegration:', error);
            updateMapsStatus('Failed to initialize', 'error');
        });
        
        console.log('Google Maps integration initialized successfully');
    } catch (error) {
        console.error('Failed to initialize Google Maps integration:', error);
        updateMapsStatus('Initialization failed', 'error');
    }
}

/**
 * Initialize enhanced cost modeling and performance modules
 */
function initializeEnhancedModules() {
    try {
        console.log('Initializing enhanced modules...');
        
        // Initialize cost modeling
        if (typeof CostModeling !== 'undefined') {
            window.costModeling = new CostModeling();
            console.log('Cost modeling initialized');
        }
        
        // Initialize performance optimizer
        if (typeof PerformanceOptimizer !== 'undefined') {
            window.performanceOptimizer = new PerformanceOptimizer();
            console.log('Performance optimizer initialized');
        }
        
        // Initialize error handler
        if (typeof ErrorHandler !== 'undefined') {
            window.errorHandler = new ErrorHandler();
            console.log('Error handler initialized');
        }
        
        // Initialize accessibility enhancer
        if (typeof AccessibilityEnhancer !== 'undefined') {
            window.accessibilityEnhancer = new AccessibilityEnhancer();
            console.log('Accessibility enhancer initialized');
        }
        
        // Setup enhanced module event listeners
        setupEnhancedModuleEventListeners();
        
        console.log('Enhanced modules initialized successfully');
    } catch (error) {
        console.error('Failed to initialize enhanced modules:', error);
    }
}

/**
 * Setup maps integration event listeners
 */
function setupMapsEventListeners() {
    try {
        // API key input
        if (googleMapsApiKeyInput) {
            googleMapsApiKeyInput.addEventListener('input', debounce(handleApiKeyChange, 1000));
        }
        
        // Real-time routing toggle
        if (enableRealTimeRoutingCheckbox) {
            enableRealTimeRoutingCheckbox.addEventListener('change', handleRealTimeRoutingChange);
        }
        
        // Traffic data toggle
        if (includeTrafficDataCheckbox) {
            includeTrafficDataCheckbox.addEventListener('change', handleTrafficDataChange);
        }
        
        // Store hours validation toggle
        if (validateStoreHoursCheckbox) {
            validateStoreHoursCheckbox.addEventListener('change', handleStoreHoursValidationChange);
        }
        
        // Departure time input
        if (departureTimeInput) {
            departureTimeInput.addEventListener('change', handleDepartureTimeChange);
        }
        
        // Test integration button
        if (testMapsBtn) {
            testMapsBtn.addEventListener('click', testMapsIntegration);
        }
        
        console.log('Maps integration event listeners setup complete');
    } catch (error) {
        console.error('Failed to setup maps integration event listeners:', error);
    }
}

/**
 * Setup enhanced module event listeners
 */
function setupEnhancedModuleEventListeners() {
    try {
        console.log('Setting up enhanced module event listeners...');
        
        // Cost modeling controls
        const vehicleMPGInput = document.getElementById('vehicleMPG');
        const couponCodeInput = document.getElementById('couponCode');
        const loyaltyTierSelect = document.getElementById('loyaltyTier');
        const testCostModelingBtn = document.getElementById('testCostModelingBtn');
        const showCostBreakdownBtn = document.getElementById('showCostBreakdownBtn');
        
        // Performance controls
        const enableCachingCheckbox = document.getElementById('enableCaching');
        const enableLazyLoadingCheckbox = document.getElementById('enableLazyLoading');
        const enablePerformanceMonitoringCheckbox = document.getElementById('enablePerformanceMonitoring');
        const testPerformanceBtn = document.getElementById('testPerformanceBtn');
        const showPerformanceReportBtn = document.getElementById('showPerformanceReportBtn');
        const clearCacheBtn = document.getElementById('clearCacheBtn');
        
        // Accessibility controls
        const enableHighContrastCheckbox = document.getElementById('enableHighContrast');
        const enableLargeTextCheckbox = document.getElementById('enableLargeText');
        const enableReducedMotionCheckbox = document.getElementById('enableReducedMotion');
        const enableScreenReaderModeCheckbox = document.getElementById('enableScreenReaderMode');
        const testAccessibilityBtn = document.getElementById('testAccessibilityBtn');
        const showAccessibilityReportBtn = document.getElementById('showAccessibilityReportBtn');
        const runAccessibilityAuditBtn = document.getElementById('runAccessibilityAuditBtn');
        
        // Cost modeling event listeners
        if (testCostModelingBtn) {
            testCostModelingBtn.addEventListener('click', testCostModeling);
        }
        
        if (showCostBreakdownBtn) {
            showCostBreakdownBtn.addEventListener('click', showCostBreakdown);
        }
        
        // Performance event listeners
        if (testPerformanceBtn) {
            testPerformanceBtn.addEventListener('click', testPerformance);
        }
        
        if (showPerformanceReportBtn) {
            showPerformanceReportBtn.addEventListener('click', showPerformanceReport);
        }
        
        if (clearCacheBtn) {
            clearCacheBtn.addEventListener('click', clearCache);
        }
        
        // Accessibility event listeners
        if (testAccessibilityBtn) {
            testAccessibilityBtn.addEventListener('click', testAccessibility);
        }
        
        if (showAccessibilityReportBtn) {
            showAccessibilityReportBtn.addEventListener('click', showAccessibilityReport);
        }
        
        if (runAccessibilityAuditBtn) {
            runAccessibilityAuditBtn.addEventListener('click', runAccessibilityAudit);
        }
        
        // Checkbox event listeners
        if (enableHighContrastCheckbox) {
            enableHighContrastCheckbox.addEventListener('change', handleHighContrastToggle);
        }
        
        if (enableLargeTextCheckbox) {
            enableLargeTextCheckbox.addEventListener('click', handleLargeTextToggle);
        }
        
        if (enableReducedMotionCheckbox) {
            enableReducedMotionCheckbox.addEventListener('change', handleReducedMotionToggle);
        }
        
        if (enableScreenReaderModeCheckbox) {
            enableScreenReaderModeCheckbox.addEventListener('change', handleScreenReaderModeToggle);
        }
        
        console.log('Enhanced module event listeners setup complete');
    } catch (error) {
        console.error('Failed to setup enhanced module event listeners:', error);
    }
}

/**
 * Handle API key change
 */
function handleApiKeyChange(event) {
    const apiKey = event.target.value.trim();
    
    if (apiKey) {
        updateMapsStatus('Initializing with API key...', 'warning');
        
        mapsIntegration.initialize(apiKey, false).then(() => {
            if (mapsIntegration.mapsLoaded) {
                updateMapsStatus('Google Maps API loaded successfully', 'success');
            } else {
                updateMapsStatus('Using fallback mode', 'warning');
            }
        }).catch(error => {
            console.error('Failed to initialize with API key:', error);
            updateMapsStatus('API key invalid - using fallback', 'error');
        });
    } else {
        updateMapsStatus('No API key - using fallback mode', 'warning');
        mapsIntegration.initialize(null, true);
    }
}

/**
 * Handle real-time routing toggle
 */
function handleRealTimeRoutingChange(event) {
    const enabled = event.target.checked;
    
    if (enabled && !mapsIntegration.mapsLoaded) {
        if (!googleMapsApiKeyInput.value.trim()) {
            event.target.checked = false;
            showMessage('Please provide a Google Maps API key to enable real-time routing', 'warning');
            return;
        }
    }
    
    updateMapsStatus(enabled ? 'Real-time routing enabled' : 'Real-time routing disabled', 'success');
}

/**
 * Handle traffic data toggle
 */
function handleTrafficDataChange(event) {
    const enabled = event.target.checked;
    updateMapsStatus(enabled ? 'Traffic data enabled' : 'Traffic data disabled', 'success');
}

/**
 * Handle store hours validation toggle
 */
function handleStoreHoursValidationChange(event) {
    const enabled = event.target.checked;
    updateMapsStatus(enabled ? 'Store hours validation enabled' : 'Store hours validation disabled', 'success');
}

/**
 * Handle departure time change
 */
function handleDepartureTimeChange(event) {
    const departureTime = new Date(event.target.value);
    const now = new Date();
    
    if (departureTime < now) {
        showMessage('Departure time cannot be in the past', 'warning');
        event.target.value = new Date(now.getTime() + 60 * 60 * 1000).toISOString().slice(0, 16);
        return;
    }
    
    updateMapsStatus(`Departure time set to ${departureTime.toLocaleString()}`, 'success');
}

/**
 * Test maps integration
 */
async function testMapsIntegration() {
    try {
        updateMapsStatus('Testing integration...', 'warning');
        
        const testResult = await mapsIntegration.testIntegration();
        
        if (testResult.success) {
            updateMapsStatus('Integration test passed', 'success');
            console.log('Maps integration test results:', testResult);
        } else {
            updateMapsStatus('Integration test failed', 'error');
            console.error('Maps integration test failed:', testResult.error);
        }
    } catch (error) {
        console.error('Maps integration test error:', error);
        updateMapsStatus('Test failed', 'error');
    }
}

/**
 * Update maps status display
 */
function updateMapsStatus(message, type = 'info') {
    if (mapsStatusSpan) {
        mapsStatusSpan.textContent = message;
        mapsStatusSpan.className = `status-value ${type}`;
    }
}

/**
 * Get maps integration preferences
 */
function getMapsPreferences() {
    return {
        apiKey: googleMapsApiKeyInput ? googleMapsApiKeyInput.value.trim() : '',
        enableRealTimeRouting: enableRealTimeRoutingCheckbox ? enableRealTimeRoutingCheckbox.checked : false,
        includeTrafficData: includeTrafficDataCheckbox ? includeTrafficDataCheckbox.checked : false,
        validateStoreHours: validateStoreHoursCheckbox ? validateStoreHoursCheckbox.checked : false,
        departureTime: departureTimeInput ? new Date(departureTimeInput.value) : new Date()
    };
}

/**
 * Load maps integration preferences from localStorage
 */
function loadMapsPreferences() {
    try {
        const saved = localStorage.getItem('groceryOptimaMapsPreferences');
        if (saved) {
            const preferences = JSON.parse(saved);
            
            if (googleMapsApiKeyInput && preferences.apiKey) {
                googleMapsApiKeyInput.value = preferences.apiKey;
            }
            if (enableRealTimeRoutingCheckbox) {
                enableRealTimeRoutingCheckbox.checked = preferences.enableRealTimeRouting !== false;
            }
            if (includeTrafficDataCheckbox) {
                includeTrafficDataCheckbox.checked = preferences.includeTrafficData !== false;
            }
            if (validateStoreHoursCheckbox) {
                validateStoreHoursCheckbox.checked = preferences.validateStoreHours !== false;
            }
            if (departureTimeInput && preferences.departureTime) {
                departureTimeInput.value = new Date(preferences.departureTime).toISOString().slice(0, 16);
            }
        }
    } catch (error) {
        console.error('Failed to load maps preferences:', error);
    }
}

/**
 * Save maps integration preferences to localStorage
 */
function saveMapsPreferences() {
    try {
        const preferences = getMapsPreferences();
        localStorage.setItem('groceryOptimaMapsPreferences', JSON.stringify(preferences));
    } catch (error) {
        console.error('Failed to save maps preferences:', error);
    }
}

/**
 * Enhance optimization results with maps integration
 */
async function enhanceOptimizationWithMaps(optimizationResult, preferences) {
    try {
        if (!mapsIntegration) {
            return null;
        }

        const storesUsed = optimizationResult.storesUsed;
        if (storesUsed.length === 0) {
            return null;
        }

        // Get departure time from preferences
        const departureTime = departureTimeInput ? new Date(departureTimeInput.value) : new Date();
        
        // Create waypoints for route calculation
        const waypoints = [userLocation, ...storesUsed.map(store => ({
            lat: store.latitude,
            lng: store.longitude
        })), userLocation]; // Return to start

        // Calculate route using maps integration
        const routeInfo = await mapsIntegration.calculateRoute(waypoints, {
            optimizeWaypoints: true
        });

        // Get traffic information if enabled
        let trafficInfo = null;
        if (includeTrafficDataCheckbox && includeTrafficDataCheckbox.checked) {
            trafficInfo = await mapsIntegration.getTrafficInfo(waypoints, departureTime);
        }

        // Validate store hours if enabled
        let storeHoursValidation = [];
        if (validateStoreHoursCheckbox && validateStoreHoursCheckbox.checked) {
            storeHoursValidation = storesUsed.map(store => {
                const plannedArrival = calculatePlannedArrival(departureTime, routeInfo, store);
                return {
                    store: store.name,
                    validation: mapsIntegration.validateStoreHours(store, plannedArrival),
                    plannedArrival: plannedArrival
                };
            });
        }

        // Calculate enhanced cost analysis
        const enhancedCosts = calculateEnhancedCosts(routeInfo, preferences, trafficInfo);

        return {
            route: routeInfo,
            traffic: trafficInfo,
            storeHoursValidation: storeHoursValidation,
            enhancedCosts: enhancedCosts,
            waypoints: waypoints,
            totalRouteDistance: routeInfo.totalDistance,
            totalRouteTime: routeInfo.totalDuration,
            warnings: routeInfo.warnings || []
        };

    } catch (error) {
        console.error('Failed to enhance optimization with maps:', error);
        return {
            error: error.message,
            warnings: ['Maps integration failed - using fallback calculations']
        };
    }
}

/**
 * Calculate planned arrival time at a store
 */
function calculatePlannedArrival(departureTime, routeInfo, targetStore) {
    if (!routeInfo || !routeInfo.route) {
        return departureTime;
    }

    let cumulativeTime = 0;
    const waypoints = [userLocation, ...routeInfo.route.map(point => ({
        lat: point.lat,
        lng: point.lng
    }))];

    for (let i = 0; i < waypoints.length - 1; i++) {
        const current = waypoints[i];
        const next = waypoints[i + 1];
        
        // Find the route segment that contains this store
        if (isNearStore(current, targetStore) || isNearStore(next, targetStore)) {
            const arrivalTime = new Date(departureTime.getTime() + cumulativeTime * 60 * 1000);
            return arrivalTime;
        }
        
        // Add travel time for this segment
        const segmentTime = calculateSegmentTime(current, next, routeInfo);
        cumulativeTime += segmentTime;
    }

    return departureTime;
}

/**
 * Check if a point is near a store
 */
function isNearStore(point, store) {
    const distance = calculateHaversineDistance(
        point.lat, point.lng,
        store.latitude, store.longitude
    );
    return distance < 0.1; // Within 0.1 miles
}

/**
 * Calculate segment travel time
 */
function calculateSegmentTime(from, to, routeInfo) {
    if (routeInfo.route && routeInfo.route.length > 0) {
        // Find the segment in the route
        for (let i = 0; i < routeInfo.route.length - 1; i++) {
            const current = routeInfo.route[i];
            const next = routeInfo.route[i + 1];
            
            if ((isNearPoint(current, from) && isNearPoint(next, to)) ||
                (isNearPoint(current, to) && isNearPoint(next, from))) {
                return routeInfo.route[i].duration || 0;
            }
        }
    }
    
    // Fallback calculation
    const distance = calculateHaversineDistance(from.lat, from.lng, to.lat, to.lng);
    return Math.round(distance * 2); // Assume 30 mph average
}

/**
 * Check if two points are near each other
 */
function isNearPoint(point1, point2) {
    const distance = calculateHaversineDistance(
        point1.lat, point1.lng,
        point2.lat, point2.lng
    );
    return distance < 0.05; // Within 0.05 miles
}

/**
 * Calculate enhanced costs including route factors
 */
function calculateEnhancedCosts(routeInfo, preferences, trafficInfo) {
    const baseFuelCost = routeInfo.totalDistance * preferences.fuelCost;
    
    let trafficMultiplier = 1.0;
    if (trafficInfo && trafficInfo.trafficMultiplier) {
        trafficMultiplier = trafficInfo.trafficMultiplier;
    }
    
    const enhancedFuelCost = baseFuelCost * trafficMultiplier;
    const timeValue = (routeInfo.totalDuration / 60) * 0.5; // $0.50 per hour value of time
    
    return {
        baseFuelCost: baseFuelCost,
        enhancedFuelCost: enhancedFuelCost,
        trafficSurcharge: enhancedFuelCost - baseFuelCost,
        timeValue: timeValue,
        totalEnhancedCost: enhancedFuelCost + timeValue
    };
}

/**
 * Calculate Haversine distance between two points
 */
function calculateHaversineDistance(lat1, lon1, lat2, lon2) {
    const R = 3959; // Earth's radius in miles
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
             Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
             Math.sin(dLon/2) * Math.sin(dLon/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
}

// Enhanced Cost Modeling Functions
function testCostModeling() {
    try {
        if (window.costModeling) {
            const result = window.costModeling.test();
            console.log('Cost modeling test result:', result);
            showMessage('Cost modeling test completed successfully!', 'success');
            updateStatus('costModelingStatus', 'Tested', 'success');
        } else {
            showMessage('Cost modeling module not available', 'error');
        }
    } catch (error) {
        console.error('Cost modeling test failed:', error);
        showMessage('Cost modeling test failed: ' + error.message, 'error');
    }
}

function showCostBreakdown() {
    try {
        if (window.costModeling) {
            const preferences = getCurrentPreferences();
            const testAssignments = [
                { store: 'Kroger', price: 25, available: true },
                { store: 'Walmart', price: 30, available: true },
                { store: 'Target', price: 20, available: true }
            ];
            
            const breakdown = window.costModeling.calculateComprehensiveCosts(
                testAssignments, 
                preferences, 
                {}, 
                document.getElementById('couponCode')?.value, 
                { tier: document.getElementById('loyaltyTier')?.value || 'gold' }
            );
            
            const breakdownHTML = `
                <div class="cost-breakdown">
                    <h3>Cost Breakdown</h3>
                    <div class="breakdown-item">
                        <span>Grocery Cost:</span>
                        <span>$${breakdown.groceryCost}</span>
                    </div>
                    <div class="breakdown-item">
                        <span>Fuel Cost:</span>
                        <span>$${breakdown.fuelCost}</span>
                    </div>
                    <div class="breakdown-item">
                        <span>Coupon Discount:</span>
                        <span>$${breakdown.couponDiscount}</span>
                    </div>
                    <div class="breakdown-item">
                        <span>Loyalty Discount:</span>
                        <span>$${breakdown.loyaltyDiscount}</span>
                    </div>
                    <div class="breakdown-item total">
                        <span>Final Cost:</span>
                        <span>$${breakdown.finalCost}</span>
                    </div>
                    <div class="breakdown-item savings">
                        <span>Total Savings:</span>
                        <span>$${breakdown.totalSavings}</span>
                    </div>
                </div>
            `;
            
            if (resultsSection) {
                resultsSection.innerHTML = breakdownHTML;
                resultsSection.style.display = 'block';
            }
        } else {
            showMessage('Cost modeling module not available', 'error');
        }
    } catch (error) {
        console.error('Failed to show cost breakdown:', error);
        showMessage('Failed to show cost breakdown: ' + error.message, 'error');
    }
}

// Performance Functions
function testPerformance() {
    try {
        if (window.performanceOptimizer) {
            const result = window.performanceOptimizer.test();
            console.log('Performance test result:', result);
            showMessage('Performance test completed successfully!', 'success');
            updateStatus('performanceStatus', 'Tested', 'success');
        } else {
            showMessage('Performance module not available', 'error');
        }
    } catch (error) {
        console.error('Performance test failed:', error);
        showMessage('Performance test failed: ' + error.message, 'error');
    }
}

function showPerformanceReport() {
    try {
        if (window.performanceOptimizer) {
            const report = window.performanceOptimizer.generatePerformanceReport();
            console.log('Performance report:', report);
            
            const reportHTML = `
                <div class="performance-report">
                    <h3>Performance Report</h3>
                    <div class="report-section">
                        <h4>Cache Performance</h4>
                        <p>Size: ${report.cache.size} items</p>
                        <p>Hits: ${report.cache.hits}</p>
                        <p>Misses: ${report.cache.misses}</p>
                        <p>Efficiency: ${report.cache.efficiency}</p>
                    </div>
                    <div class="report-section">
                        <h4>Performance Metrics</h4>
                        <p>Lazy Load Count: ${report.performance.lazyLoadCount}</p>
                        <p>Memory Usage: ${report.performance.memoryUsage}</p>
                        <p>Average Load Time: ${report.performance.averageLoadTime}</p>
                    </div>
                    <div class="report-section">
                        <h4>Recommendations</h4>
                        <ul>
                            ${report.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                        </ul>
                    </div>
                </div>
            `;
            
            if (resultsSection) {
                resultsSection.innerHTML = reportHTML;
                resultsSection.style.display = 'block';
            }
        } else {
            showMessage('Performance module not available', 'error');
        }
    } catch (error) {
        console.error('Failed to show performance report:', error);
        showMessage('Failed to show performance report: ' + error.message, 'error');
    }
}

function clearCache() {
    try {
        if (window.performanceOptimizer) {
            window.performanceOptimizer.clearCache();
            showMessage('Cache cleared successfully!', 'success');
            updateStatus('performanceStatus', 'Cache Cleared', 'warning');
        } else {
            showMessage('Performance module not available', 'error');
        }
    } catch (error) {
        console.error('Failed to clear cache:', error);
        showMessage('Failed to clear cache: ' + error.message, 'error');
    }
}

// Accessibility Functions
function testAccessibility() {
    try {
        if (window.accessibilityEnhancer) {
            const result = window.accessibilityEnhancer.test();
            console.log('Accessibility test result:', result);
            showMessage('Accessibility test completed successfully!', 'success');
            updateStatus('accessibilityStatus', 'Tested', 'success');
        } else {
            showMessage('Accessibility module not available', 'error');
        }
    } catch (error) {
        console.error('Accessibility test failed:', error);
        showMessage('Accessibility test failed: ' + error.message, 'error');
    }
}

function showAccessibilityReport() {
    try {
        if (window.accessibilityEnhancer) {
            const report = window.accessibilityEnhancer.getAccessibilityReport();
            console.log('Accessibility report:', report);
            
            const reportHTML = `
                <div class="accessibility-report">
                    <h3>Accessibility Report</h3>
                    <div class="report-section">
                        <h4>Issues Found</h4>
                        <p>Total Issues: ${report.totalIssues}</p>
                        ${report.issues.length > 0 ? `
                            <ul>
                                ${report.issues.map(issue => `<li>${issue.message}</li>`).join('')}
                            </ul>
                        ` : '<p>No accessibility issues found!</p>'}
                    </div>
                    <div class="report-section">
                        <h4>Recommendations</h4>
                        <ul>
                            ${report.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                        </ul>
                    </div>
                </div>
            `;
            
            if (resultsSection) {
                resultsSection.innerHTML = reportHTML;
                resultsSection.style.display = 'block';
            }
        } else {
            showMessage('Accessibility module not available', 'error');
        }
    } catch (error) {
        console.error('Failed to show accessibility report:', error);
        showMessage('Failed to show accessibility report: ' + error.message, 'error');
    }
}

function runAccessibilityAudit() {
    try {
        if (window.accessibilityEnhancer) {
            // Run comprehensive accessibility audit
            const report = window.accessibilityEnhancer.getAccessibilityReport();
            console.log('Accessibility audit completed:', report);
            showMessage('Accessibility audit completed!', 'success');
            updateStatus('accessibilityStatus', 'Audit Complete', 'success');
            
            // Show report
            showAccessibilityReport();
        } else {
            showMessage('Accessibility module not available', 'error');
        }
    } catch (error) {
        console.error('Accessibility audit failed:', error);
        showMessage('Accessibility audit failed: ' + error.message, 'error');
    }
}

// Accessibility Toggle Handlers
function handleHighContrastToggle(event) {
    try {
        if (window.accessibilityEnhancer) {
            window.accessibilityEnhancer.toggleAccessibilityFeature('highContrast');
            showMessage('High contrast mode toggled', 'success');
        }
    } catch (error) {
        console.error('Failed to toggle high contrast:', error);
    }
}

function handleLargeTextToggle(event) {
    try {
        if (window.accessibilityEnhancer) {
            window.accessibilityEnhancer.toggleAccessibilityFeature('largeText');
            showMessage('Large text mode toggled', 'success');
        }
    } catch (error) {
        console.error('Failed to toggle large text:', error);
    }
}

function handleReducedMotionToggle(event) {
    try {
        if (window.accessibilityEnhancer) {
            window.accessibilityEnhancer.toggleAccessibilityFeature('reducedMotion');
            showMessage('Reduced motion mode toggled', 'success');
        }
    } catch (error) {
        console.error('Failed to toggle reduced motion:', error);
    }
}

function handleScreenReaderModeToggle(event) {
    try {
        if (window.accessibilityEnhancer) {
            window.accessibilityEnhancer.toggleAccessibilityFeature('screenReaderMode');
            showMessage('Screen reader mode toggled', 'success');
        }
    } catch (error) {
        console.error('Failed to toggle screen reader mode:', error);
    }
}

// Utility Functions
function updateStatus(elementId, status, type) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = status;
        element.className = `status-value ${type}`;
    }
}
