/**
 * GroceryOptima Phase 2 - List Manager
 * Handles localStorage-based save/load functionality for grocery lists
 * Enhanced with naming conventions, categorization, and organization features
 */

class ListManager {
    constructor() {
        console.log('ListManager constructor called');
        this.storageKey = 'groceryLists';
        this.maxLists = 50;
        this.maxItemsPerList = 200;
        this.maxListNameLength = 100;
        this.maxGroceryTextLength = 5000;
        
        // Enhanced naming patterns and categories
        this.namePatterns = {
            weekly: /weekly|week|monday|tuesday|wednesday|thursday|friday|saturday|sunday/i,
            party: /party|celebration|birthday|anniversary|holiday|event/i,
            holiday: /christmas|thanksgiving|easter|halloween|valentine|new year/i,
            lunch: /lunch|work|office|school|picnic/i,
            healthy: /healthy|organic|diet|fitness|wellness/i,
            budget: /budget|cheap|economy|frugal|sale/i
        };
        
        this.defaultCategories = ['General', 'Weekly', 'Party', 'Holiday', 'Lunch', 'Healthy', 'Budget'];
        this.commonTags = ['urgent', 'bulk', 'fresh', 'frozen', 'pantry', 'household', 'personal care'];
        
        // Versioning and history settings
        this.maxVersionsPerList = 10;
        this.autoVersionThreshold = 5; // Number of changes before auto-versioning
        this.versionRetentionDays = 90; // Keep versions for 90 days
        
        console.log('ListManager constructor completed');
        console.log('this.getAvailableTemplates:', typeof this.getAvailableTemplates);
        console.log('this.getAvailableTemplates bound:', this.getAvailableTemplates === ListManager.prototype.getAvailableTemplates);
    }

    /**
     * Save a grocery list to localStorage with enhanced organization
     * @param {string} listName - Name of the list
     * @param {string} groceryText - Raw grocery list text
     * @param {Array} parsedItems - Parsed grocery items
     * @param {Object} preferences - User preferences at time of creation
     * @param {Object} metadata - Additional metadata (category, tags, description)
     * @returns {boolean} Success status
     */
    saveList(name, groceryText, preferences = {}, metadata = {}) {
        // Validate inputs
        const validation = this.validateListInputs(name, groceryText);
        if (!validation.isValid) {
            throw new Error(validation.error);
        }

        // Check if list with this name already exists
        const existingList = this.loadListByName(name);
        let listId;
        let isNewVersion = false;

        if (existingList) {
            // Check if significant changes warrant a new version
            const hasSignificantChanges = this.hasSignificantChanges(existingList, groceryText, preferences, metadata);
            
            if (hasSignificantChanges) {
                // Create a new version
                listId = this.generateListId();
                isNewVersion = true;
                
                // Archive the old version
                this.archiveVersion(existingList.id, existingList);
                
                // Update the existing list with new data
                existingList.id = listId;
                existingList.groceryText = groceryText;
                existingList.preferences = preferences;
                existingList.metadata = {
                    ...existingList.metadata,
                    ...metadata,
                    lastModified: new Date().toISOString(),
                    version: (existingList.metadata.version || 1) + 1,
                    previousVersionId: existingList.id,
                    changeCount: (existingList.metadata.changeCount || 0) + 1
                };
                
                // Save the new version
                this.saveListData(existingList);
            } else {
                // Update existing list without versioning
                existingList.groceryText = groceryText;
                existingList.preferences = preferences;
                existingList.metadata = {
                    ...existingList.metadata,
                    ...metadata,
                    lastModified: new Date().toISOString(),
                    changeCount: (existingList.metadata.changeCount || 0) + 1,
                    lastChangeType: 'minor'
                };
                
                this.saveListData(existingList);
                return existingList.id;
            }
        } else {
            // Create new list
            listId = this.generateListId();
        }

        // Auto-categorize and enhance metadata
        const enhancedMetadata = {
            created: new Date().toISOString(),
            lastModified: new Date().toISOString(),
            version: 1,
            changeCount: 1,
            lastChangeType: isNewVersion ? 'major' : 'minor',
            ...this.autoCategorizeList(groceryText, name),
            ...metadata
        };

        const newList = {
            id: listId,
            name: this.formatListName(name),
            groceryText,
            preferences,
            metadata: enhancedMetadata
        };

        this.saveListData(newList);
        return listId;
    }

    /**
     * Enhanced validation for list inputs
     * @param {string} listName - Name of the list
     * @param {string} groceryText - Raw grocery list text
     * @param {Object} metadata - Additional metadata
     * @returns {Object} Validation result with valid flag and errors array
     */
    validateListInputs(listName, groceryText, metadata = {}) {
        const errors = [];
        
        // Name validation
        if (!listName || !listName.trim()) {
            errors.push('List name is required');
        } else if (listName.length > 50) {
            errors.push('List name too long (max 50 characters)');
        } else if (listName.length < 2) {
            errors.push('List name too short (min 2 characters)');
        }
        
        // Check for invalid characters in name
        if (listName && /[<>:"/\\|?*]/.test(listName)) {
            errors.push('List name contains invalid characters');
        }
        
        // Grocery text validation
        if (!groceryText || !groceryText.trim()) {
            errors.push('Grocery list text is required');
        } else if (groceryText.length > 1000) {
            errors.push('Grocery list too long (max 1000 characters)');
        }
        
        // Metadata validation
        if (metadata.category && !this.defaultCategories.includes(metadata.category)) {
            errors.push('Invalid category specified');
        }
        
        if (metadata.tags && Array.isArray(metadata.tags)) {
            if (metadata.tags.length > 10) {
                errors.push('Too many tags (max 10)');
            }
            if (metadata.tags.some(tag => tag.length > 20)) {
                errors.push('Tags too long (max 20 characters each)');
            }
        }
        
        return {
            valid: errors.length === 0,
            errors: errors
        };
    }

    /**
     * Auto-categorize list based on name patterns
     * @param {string} listName - Name of the list
     * @returns {string} Suggested category
     */
    autoCategorizeList(listName) {
        const name = listName.toLowerCase();
        
        for (const [pattern, category] of Object.entries(this.namePatterns)) {
            if (category.test(name)) {
                return pattern;
            }
        }
        
        // Additional pattern matching
        if (name.includes('work') || name.includes('office')) return 'work';
        if (name.includes('home') || name.includes('house')) return 'home';
        if (name.includes('travel') || name.includes('trip')) return 'travel';
        if (name.includes('quick') || name.includes('fast')) return 'quick';
        if (name.includes('bulk') || name.includes('wholesale')) return 'bulk';
        
        return 'special'; // Default category
    }

    /**
     * Auto-generate tags based on list name and content
     * @param {string} listName - Name of the list
     * @param {string} groceryText - Grocery list text
     * @returns {Array} Array of suggested tags
     */
    autoGenerateTags(listName, groceryText) {
        const tags = [];
        const text = (listName + ' ' + groceryText).toLowerCase();
        
        // Budget-related tags
        if (text.includes('budget') || text.includes('cheap') || text.includes('sale')) {
            tags.push('budget');
        }
        
        // Quality-related tags
        if (text.includes('organic') || text.includes('premium') || text.includes('quality')) {
            tags.push('premium');
        }
        
        // Time-related tags
        if (text.includes('quick') || text.includes('fast') || text.includes('express')) {
            tags.push('quick');
        }
        
        // Size-related tags
        if (text.includes('bulk') || text.includes('wholesale') || text.includes('large')) {
            tags.push('bulk');
        }
        
        // Storage-related tags
        if (text.includes('frozen') || text.includes('freezer')) {
            tags.push('frozen');
        }
        if (text.includes('fresh') || text.includes('produce')) {
            tags.push('fresh');
        }
        if (text.includes('pantry') || text.includes('dry')) {
            tags.push('pantry');
        }
        
        return tags.slice(0, 5); // Limit to 5 tags
    }

    /**
     * Generate a description based on grocery list content
     * @param {string} groceryText - Grocery list text
     * @returns {string} Generated description
     */
    generateDescription(groceryText) {
        const items = groceryText.split('\n').filter(item => item.trim());
        const itemCount = items.length;
        
        if (itemCount === 0) return 'Empty grocery list';
        if (itemCount <= 5) return `Small list with ${itemCount} items`;
        if (itemCount <= 15) return `Medium list with ${itemCount} items`;
        if (itemCount <= 30) return `Large list with ${itemCount} items`;
        return `Extra large list with ${itemCount} items`;
    }

    /**
     * Estimate budget based on parsed items
     * @param {Array} parsedItems - Parsed grocery items
     * @returns {number|null} Estimated budget or null if cannot estimate
     */
    estimateBudget(parsedItems) {
        if (!parsedItems || parsedItems.length === 0) return null;
        
        // Rough estimation: $2-5 per item depending on type
        const baseEstimate = parsedItems.length * 3.5;
        return Math.round(baseEstimate * 100) / 100; // Round to 2 decimal places
    }

    /**
     * Format list name with proper capitalization and spacing
     * @param {string} listName - Raw list name
     * @returns {string} Formatted list name
     */
    formatListName(listName) {
        return listName.trim()
            .replace(/\s+/g, ' ') // Replace multiple spaces with single space
            .replace(/\b\w/g, l => l.toUpperCase()) // Capitalize first letter of each word
            .replace(/\b(weekly|monthly|party|holiday|special|work|home|travel)\b/gi, 
                (match) => match.charAt(0).toUpperCase() + match.slice(1).toLowerCase()
            );
    }

    /**
     * Load a grocery list by ID
     * @param {string} listId - ID of the list to load
     * @returns {Object|null} List data or null if not found
     */
    loadList(listId) {
        try {
            const lists = this.getAllLists();
            const list = lists.find(l => l.id === listId);
            
            if (list) {
                // Update last accessed time and access count
                list.lastAccessed = new Date().toISOString();
                list.accessCount = (list.accessCount || 0) + 1;
                this.saveAllLists(lists);
                return list;
            }
            
            return null;
        } catch (error) {
            console.error('Error loading list:', error);
            return null;
        }
    }

    /**
     * Load a grocery list by name
     * @param {string} listName - Name of the list to load
     * @returns {Object|null} List data or null if not found
     */
    loadListByName(listName) {
        try {
            const lists = this.getAllLists();
            const list = lists.find(l => 
                l.name.toLowerCase() === listName.toLowerCase()
            );
            
            if (list) {
                // Update last accessed time and access count
                list.lastAccessed = new Date().toISOString();
                list.accessCount = (list.accessCount || 0) + 1;
                this.saveAllLists(lists);
                return list;
            }
            
            return null;
        } catch (error) {
            console.error('Error loading list by name:', error);
            return null;
        }
    }

    /**
     * Get all saved lists
     * @returns {Array} Array of all saved lists
     */
    getAllLists() {
        try {
            const stored = localStorage.getItem(this.storageKey);
            if (!stored) return [];
            
            const lists = JSON.parse(stored);
            return Array.isArray(lists) ? lists : [];
        } catch (error) {
            console.error('Error getting all lists:', error);
            return [];
        }
    }

    /**
     * Delete a list by ID
     * @param {string} listId - ID of the list to delete
     * @returns {boolean} Success status
     */
    deleteList(listId) {
        try {
            const lists = this.getAllLists();
            const filteredLists = lists.filter(l => l.id !== listId);
            
            if (filteredLists.length === lists.length) {
                console.warn('List not found for deletion');
                return false;
            }
            
            this.saveAllLists(filteredLists);
            console.log('List deleted successfully');
            return true;
        } catch (error) {
            console.error('Error deleting list:', error);
            return false;
        }
    }

    /**
     * Delete a list by name
     * @param {string} listName - Name of the list to delete
     * @returns {boolean} Success status
     */
    deleteListByName(listName) {
        try {
            const lists = this.getAllLists();
            const filteredLists = lists.filter(l => 
                l.name.toLowerCase() !== listName.toLowerCase()
            );
            
            if (filteredLists.length === lists.length) {
                console.warn('List not found for deletion');
                return false;
            }
            
            this.saveAllLists(filteredLists);
            console.log('List deleted successfully');
            return true;
        } catch (error) {
            console.error('Error deleting list by name:', error);
            return false;
        }
    }

    /**
     * Clear all saved lists
     * @returns {boolean} Success status
     */
    clearAllLists() {
        try {
            localStorage.removeItem(this.storageKey);
            console.log('All lists cleared successfully');
            return true;
        } catch (error) {
            console.error('Error clearing all lists:', error);
            return false;
        }
    }

    /**
     * Get storage usage information
     * @returns {Object} Storage usage stats
     */
    getStorageInfo() {
        try {
            const lists = this.getAllLists();
            const totalItems = lists.reduce((sum, list) => sum + list.itemCount, 0);
            const totalSize = JSON.stringify(lists).length;
            
            return {
                listCount: lists.length,
                totalItems: totalItems,
                totalSize: totalSize,
                maxLists: this.maxLists,
                maxListSize: this.maxListSize
            };
        } catch (error) {
            console.error('Error getting storage info:', error);
            return {
                listCount: 0,
                totalItems: 0,
                totalSize: 0,
                maxLists: this.maxLists,
                maxListSize: this.maxListSize
            };
        }
    }

    /**
     * Export all lists as JSON
     * @returns {string} JSON string of all lists
     */
    exportAllLists() {
        try {
            const lists = this.getAllLists();
            return JSON.stringify(lists, null, 2);
        } catch (error) {
            console.error('Error exporting lists:', error);
            return '[]';
        }
    }

    /**
     * Import lists from JSON
     * @param {string} jsonData - JSON string of lists to import
     * @returns {boolean} Success status
     */
    importLists(jsonData) {
        try {
            const importedLists = JSON.parse(jsonData);
            
            if (!Array.isArray(importedLists)) {
                console.error('Invalid import data format');
                return false;
            }

            // Validate imported lists
            const validLists = importedLists.filter(list => 
                list.name && 
                list.groceryText && 
                list.id && 
                list.createdAt
            );

            if (validLists.length === 0) {
                console.error('No valid lists found in import data');
                return false;
            }

            // Merge with existing lists
            const existingLists = this.getAllLists();
            const mergedLists = [...existingLists];

            for (const importedList of validLists) {
                const existingIndex = existingLists.findIndex(list => 
                    list.id === importedList.id
                );

                if (existingIndex !== -1) {
                    // Update existing list
                    mergedLists[existingIndex] = {
                        ...mergedLists[existingIndex],
                        ...importedList,
                        updatedAt: new Date().toISOString()
                    };
                } else {
                    // Add new list
                    mergedLists.push({
                        ...importedList,
                        updatedAt: new Date().toISOString()
                    });
                }
            }

            // Enforce limits
            if (mergedLists.length > this.maxLists) {
                mergedLists.sort((a, b) => new Date(a.createdAt) - new Date(b.createdAt));
                mergedLists.splice(0, mergedLists.length - this.maxLists);
            }

            this.saveAllLists(mergedLists);
            console.log(`Successfully imported ${validLists.length} lists`);
            return true;

        } catch (error) {
            console.error('Error importing lists:', error);
            return false;
        }
    }

    /**
     * Save all lists to localStorage (internal method)
     * @param {Array} lists - Array of lists to save
     * @private
     */
    saveAllLists(lists) {
        try {
            localStorage.setItem(this.storageKey, JSON.stringify(lists));
        } catch (error) {
            console.error('Error saving all lists:', error);
            throw error;
        }
    }

    /**
     * Generate a unique list ID
     * @returns {string} Unique ID
     * @private
     */
    generateListId() {
        return 'list_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    /**
     * Check if localStorage is available and has sufficient space
     * @returns {boolean} Availability status
     */
    isStorageAvailable() {
        try {
            const testKey = '__test__';
            localStorage.setItem(testKey, 'test');
            localStorage.removeItem(testKey);
            return true;
        } catch (error) {
            console.warn('localStorage not available:', error);
            return false;
        }
    }

    /**
     * Clean up old or corrupted lists
     * @returns {number} Number of lists cleaned up
     */
    cleanupLists() {
        try {
            const lists = this.getAllLists();
            const validLists = lists.filter(list => 
                list.name && 
                list.groceryText && 
                list.id && 
                list.createdAt &&
                list.name.length <= 50 &&
                list.groceryText.length <= 1000
            );

            const cleanedCount = lists.length - validLists.length;
            
            if (cleanedCount > 0) {
                this.saveAllLists(validLists);
                console.log(`Cleaned up ${cleanedCount} invalid lists`);
            }

            return cleanedCount;
        } catch (error) {
            console.error('Error cleaning up lists:', error);
            return 0;
        }
    }

    /**
     * Get available list templates
     * @returns {Array} Array of available templates
     */
    getAvailableTemplates() {
        console.log('getAvailableTemplates method called');
        console.log('this context:', this);
        console.log('this constructor:', this.constructor.name);
        
        const templates = [
            {
                id: 'weekly-basics',
                name: 'Weekly Basics',
                description: 'Essential groceries for a typical week',
                category: 'weekly',
                groceryText: `Milk
Bread
Eggs
Bananas
Apples
Chicken Breast
Ground Beef
Pasta
Tomato Sauce
Cheese
Yogurt
Cereal
Orange Juice
Potatoes
Onions
Carrots
Butter
Olive Oil
Salt
Pepper`,
                preferences: {
                    maxStores: 2,
                    maxDistance: 15,
                    optimizationType: 'balanced',
                    fuelCost: 0.15
                },
                estimatedItems: 20,
                estimatedCost: 45.00
            },
            {
                id: 'party-snacks',
                name: 'Party Snacks',
                description: 'Snacks and appetizers for entertaining',
                category: 'party',
                groceryText: `Chips (3 bags)
Popcorn
Nuts (mixed)
Cheese and Crackers
Veggie Tray
Fruit Tray
Dip (2 containers)
Soda (12-pack)
Juice Boxes (24-pack)
Paper Plates
Paper Cups
Napkins
Plastic Forks
Plastic Spoons`,
                preferences: {
                    maxStores: 2,
                    maxDistance: 20,
                    optimizationType: 'cost',
                    fuelCost: 0.15
                },
                estimatedItems: 14,
                estimatedCost: 35.00
            },
            {
                id: 'holiday-dinner',
                name: 'Holiday Dinner',
                description: 'Complete holiday meal ingredients',
                category: 'holiday',
                groceryText: `Turkey (12-15 lbs)
Stuffing Mix
Cranberry Sauce
Gravy Mix
Mashed Potatoes
Sweet Potatoes
Green Beans
Corn
Rolls
Butter (2 sticks)
Milk
Eggs
Flour
Sugar
Vanilla Extract
Pumpkin Pie
Whipped Cream
Wine (2 bottles)
Sparkling Cider`,
                preferences: {
                    maxStores: 3,
                    maxDistance: 25,
                    optimizationType: 'balanced',
                    fuelCost: 0.15
                },
                estimatedItems: 19,
                estimatedCost: 85.00
            },
            {
                id: 'quick-lunch',
                name: 'Quick Lunch',
                description: 'Easy lunch items for the week',
                category: 'lunch',
                groceryText: `Sandwich Bread
Lunch Meat
Cheese Slices
Mayonnaise
Mustard
Lettuce
Tomatoes
Cucumber
Apples
Bananas
Granola Bars
Yogurt Cups
Juice Boxes
Crackers
Peanut Butter
Jelly`,
                preferences: {
                    maxStores: 1,
                    maxDistance: 10,
                    optimizationType: 'time',
                    fuelCost: 0.15
                },
                estimatedItems: 16,
                estimatedCost: 28.00
            },
            {
                id: 'healthy-week',
                name: 'Healthy Week',
                description: 'Nutritious options for healthy eating',
                category: 'healthy',
                groceryText: `Greek Yogurt
Quinoa
Brown Rice
Chicken Breast
Salmon Fillets
Spinach
Kale
Broccoli
Sweet Potatoes
Avocados
Almonds
Chia Seeds
Protein Bars
Almond Milk
Coconut Water
Green Tea
Fresh Berries
Oatmeal`,
                preferences: {
                    maxStores: 2,
                    maxDistance: 20,
                    optimizationType: 'cost',
                    fuelCost: 0.15
                },
                estimatedItems: 18,
                estimatedCost: 65.00
            },
            {
                id: 'budget-friendly',
                name: 'Budget Friendly',
                description: 'Affordable staples for tight budgets',
                category: 'budget',
                groceryText: `Rice (5 lb bag)
Beans (dry, 2 lbs)
Pasta (3 boxes)
Canned Tomatoes
Canned Beans
Potatoes (10 lb bag)
Onions (3 lb bag)
Carrots (2 lb bag)
Bananas
Apples
Eggs (18 count)
Milk (gallon)
Bread (2 loaves)
Peanut Butter
Jelly
Oatmeal
Cereal
Tuna (3 cans)
Chicken (frozen)`,
                preferences: {
                    maxStores: 1,
                    maxDistance: 15,
                    optimizationType: 'cost',
                    fuelCost: 0.15
                },
                estimatedItems: 19,
                estimatedCost: 32.00
            }
        ];
        
        console.log('Templates array created, length:', templates.length);
        console.log('Returning templates:', templates);
        return templates;
    }

    /**
     * Load a template by ID
     * @param {string} templateId - ID of the template to load
     * @returns {Object|null} Template data or null if not found
     */
    loadTemplate(templateId) {
        const templates = this.getAvailableTemplates();
        return templates.find(template => template.id === templateId) || null;
    }

    /**
     * Get templates by category
     * @param {string} category - Category to filter by
     * @returns {Array} Array of templates in the specified category
     */
    getTemplatesByCategory(category) {
        const templates = this.getAvailableTemplates();
        return templates.filter(template => template.category === category);
    }

    /**
     * Get all template categories
     * @returns {Array} Array of unique template categories
     */
    getTemplateCategories() {
        const templates = this.getAvailableTemplates();
        const categories = [...new Set(templates.map(template => template.category))];
        return categories.sort();
    }

    /**
     * Create a list from a template
     * @param {string} templateId - ID of the template to use
     * @param {string} customName - Optional custom name for the list
     * @param {Object} customPreferences - Optional custom preferences
     * @returns {Object|null} Created list data or null if failed
     */
    createListFromTemplate(templateId, customName = null, customPreferences = null) {
        try {
            const template = this.loadTemplate(templateId);
            if (!template) {
                console.error('Template not found:', templateId);
                return null;
            }

            // Generate list name if not provided
            const listName = customName || `${template.name} - ${new Date().toLocaleDateString()}`;
            
            // Merge template preferences with custom preferences
            const preferences = {
                ...template.preferences,
                ...customPreferences
            };

            // Create list from template
            const success = this.saveList(
                listName,
                template.groceryText,
                [], // Will be parsed when loaded
                preferences
            );

            if (success) {
                // Return the newly created list
                return this.loadListByName(listName);
            }

            return null;
        } catch (error) {
            console.error('Error creating list from template:', error);
            return null;
        }
    }

    /**
     * Search templates by name or description
     * @param {string} searchTerm - Search term to look for
     * @returns {Array} Array of matching templates
     */
    searchTemplates(searchTerm) {
        if (!searchTerm || searchTerm.trim() === '') {
            return this.getAvailableTemplates();
        }

        const term = searchTerm.toLowerCase().trim();
        const templates = this.getAvailableTemplates();
        
        return templates.filter(template => 
            template.name.toLowerCase().includes(term) ||
            template.description.toLowerCase().includes(term) ||
            template.category.toLowerCase().includes(term) ||
            template.groceryText.toLowerCase().includes(term)
        );
    }

    /**
     * Get lists by category
     * @param {string} category - Category to filter by
     * @returns {Array} Array of lists in the specified category
     */
    getListsByCategory(category) {
        try {
            const lists = this.getAllLists();
            return lists.filter(list => 
                list.metadata && list.metadata.category === category
            );
        } catch (error) {
            console.error('Error getting lists by category:', error);
            return [];
        }
    }

    /**
     * Get lists by tag
     * @param {string} tag - Tag to filter by
     * @returns {Array} Array of lists with the specified tag
     */
    getListsByTag(tag) {
        try {
            const lists = this.getAllLists();
            return lists.filter(list => 
                list.metadata && 
                list.metadata.tags && 
                list.metadata.tags.includes(tag)
            );
        } catch (error) {
            console.error('Error getting lists by tag:', error);
            return [];
        }
    }

    /**
     * Search lists by name, description, or tags
     * @param {string} searchTerm - Search term
     * @returns {Array} Array of matching lists
     */
    searchLists(searchTerm) {
        try {
            if (!searchTerm || searchTerm.trim() === '') {
                return this.getAllLists();
            }
            
            const term = searchTerm.toLowerCase().trim();
            const lists = this.getAllLists();
            
            return lists.filter(list => {
                // Search in name
                if (list.name.toLowerCase().includes(term)) return true;
                
                // Search in description
                if (list.metadata && list.metadata.description && 
                    list.metadata.description.toLowerCase().includes(term)) return true;
                
                // Search in tags
                if (list.metadata && list.metadata.tags) {
                    return list.metadata.tags.some(tag => tag.toLowerCase().includes(term));
                }
                
                return false;
            });
        } catch (error) {
            console.error('Error searching lists:', error);
            return [];
        }
    }

    /**
     * Get lists sorted by various criteria
     * @param {string} sortBy - Sort criteria ('name', 'created', 'updated', 'accessed', 'items', 'category')
     * @param {string} sortOrder - Sort order ('asc' or 'desc')
     * @returns {Array} Sorted array of lists
     */
    getSortedLists(sortBy = 'updated', sortOrder = 'desc') {
        try {
            const lists = this.getAllLists();
            
            return lists.sort((a, b) => {
                let aValue, bValue;
                
                switch (sortBy) {
                    case 'name':
                        aValue = a.name.toLowerCase();
                        bValue = b.name.toLowerCase();
                        break;
                    case 'created':
                        aValue = new Date(a.createdAt);
                        bValue = new Date(b.createdAt);
                        break;
                    case 'updated':
                        aValue = new Date(a.updatedAt);
                        bValue = new Date(b.updatedAt);
                        break;
                    case 'accessed':
                        aValue = new Date(a.lastAccessed || a.createdAt);
                        bValue = new Date(b.lastAccessed || b.createdAt);
                        break;
                    case 'items':
                        aValue = a.itemCount;
                        bValue = b.itemCount;
                        break;
                    case 'category':
                        aValue = (a.metadata && a.metadata.category) || 'zzz';
                        bValue = (b.metadata && b.metadata.category) || 'zzz';
                        break;
                    default:
                        aValue = new Date(a.updatedAt);
                        bValue = new Date(b.updatedAt);
                }
                
                if (sortOrder === 'asc') {
                    return aValue > bValue ? 1 : -1;
                } else {
                    return aValue < bValue ? 1 : -1;
                }
            });
        } catch (error) {
            console.error('Error sorting lists:', error);
            return this.getAllLists();
        }
    }

    /**
     * Get list statistics and organization info
     * @returns {Object} Statistics object
     */
    getListStatistics() {
        try {
            const lists = this.getAllLists();
            
            const stats = {
                totalLists: lists.length,
                totalItems: lists.reduce((sum, list) => sum + list.itemCount, 0),
                categories: {},
                tags: {},
                recentActivity: 0,
                averageItemsPerList: 0
            };
            
            // Category breakdown
            lists.forEach(list => {
                const category = (list.metadata && list.metadata.category) || 'uncategorized';
                stats.categories[category] = (stats.categories[category] || 0) + 1;
            });
            
            // Tag breakdown
            lists.forEach(list => {
                if (list.metadata && list.metadata.tags) {
                    list.metadata.tags.forEach(tag => {
                        stats.tags[tag] = (stats.tags[tag] || 0) + 1;
                    });
                }
            });
            
            // Recent activity (lists accessed in last 7 days)
            const weekAgo = new Date();
            weekAgo.setDate(weekAgo.getDate() - 7);
            stats.recentActivity = lists.filter(list => 
                new Date(list.lastAccessed || list.createdAt) > weekAgo
            ).length;
            
            // Average items per list
            stats.averageItemsPerList = stats.totalLists > 0 
                ? Math.round(stats.totalItems / stats.totalLists * 10) / 10 
                : 0;
            
            return stats;
        } catch (error) {
            console.error('Error getting list statistics:', error);
            return {
                totalLists: 0,
                totalItems: 0,
                categories: {},
                tags: {},
                recentActivity: 0,
                averageItemsPerList: 0
            };
        }
    }

    /**
     * Get suggested list names based on existing patterns
     * @returns {Array} Array of suggested list names
     */
    getSuggestedListNames() {
        const suggestions = [];
        const lists = this.getAllLists();
        
        // Suggest based on common patterns
        const patterns = ['Weekly', 'Monthly', 'Party', 'Holiday', 'Quick', 'Healthy'];
        patterns.forEach(pattern => {
            if (!lists.some(list => list.name.toLowerCase().includes(pattern.toLowerCase()))) {
                suggestions.push(`${pattern} Groceries`);
            }
        });
        
        // Suggest based on current date
        const now = new Date();
        const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
        const monthNames = ['January', 'February', 'March', 'April', 'May', 'June', 
                           'July', 'August', 'September', 'October', 'November', 'December'];
        
        suggestions.push(`${dayNames[now.getDay()]} Shopping`);
        suggestions.push(`${monthNames[now.getMonth()]} Groceries`);
        
        return suggestions.slice(0, 5);
    }

    // List Sharing Functionality
    generateShareableLink(listId) {
        const list = this.loadList(listId);
        if (!list) {
            throw new Error('List not found');
        }
        
        // Create a shareable version of the list
        const shareableData = {
            name: list.name,
            groceryText: list.groceryText,
            preferences: list.preferences,
            metadata: {
                category: list.metadata.category,
                tags: list.metadata.tags,
                description: list.metadata.description
            }
        };
        
        // Encode the data for URL
        const encodedData = btoa(JSON.stringify(shareableData));
        const currentUrl = new URL(window.location.href);
        currentUrl.searchParams.set('share', encodedData);
        
        return currentUrl.toString();
    }

    decodeSharedList(encodedData) {
        try {
            const decodedData = JSON.parse(atob(encodedData));
            
            // Validate the decoded data
            if (!decodedData.name || !decodedData.groceryText) {
                throw new Error('Invalid shared list data');
            }
            
            return {
                name: decodedData.name,
                groceryText: decodedData.groceryText,
                preferences: decodedData.preferences || {},
                metadata: decodedData.metadata || {}
            };
        } catch (error) {
            console.error('Error decoding shared list:', error);
            throw new Error('Failed to decode shared list');
        }
    }

    importSharedList(encodedData, customName = null) {
        try {
            const sharedData = this.decodeSharedList(encodedData);
            
            // Generate a unique name if custom name is provided or if name already exists
            let finalName = customName || sharedData.name;
            if (customName || this.getAllLists().some(list => list.name === sharedData.name)) {
                finalName = this.generateUniqueName(sharedData.name);
            }
            
            // Save the imported list
            const success = this.saveList(
                finalName,
                sharedData.groceryText,
                null, // Will be parsed when loaded
                sharedData.preferences,
                {
                    ...sharedData.metadata,
                    imported: true,
                    originalName: sharedData.name,
                    importedAt: new Date().toISOString()
                }
            );
            
            return success ? finalName : null;
        } catch (error) {
            console.error('Error importing shared list:', error);
            throw error;
        }
    }

    generateUniqueName(baseName) {
        let counter = 1;
        let uniqueName = baseName;
        
        while (this.getAllLists().some(list => list.name === uniqueName)) {
            uniqueName = `${baseName} (${counter})`;
            counter++;
        }
        
        return uniqueName;
    }

    getShareableLists() {
        return this.getAllLists().filter(list => 
            list.metadata && list.metadata.imported
        );
    }

    // Versioning and History Methods
    hasSignificantChanges(oldList, newGroceryText, newPreferences, newMetadata) {
        // Check if grocery text has changed significantly (>20% difference)
        const oldItems = this.parseGroceryText(oldList.groceryText);
        const newItems = this.parseGroceryText(newGroceryText);
        
        const oldItemCount = oldItems.length;
        const newItemCount = newItems.length;
        const itemCountDiff = Math.abs(newItemCount - oldItemCount);
        
        // If item count changed by more than 20%, consider it significant
        if (oldItemCount > 0 && (itemCountDiff / oldItemCount) > 0.2) {
            return true;
        }

        // Check if preferences changed significantly
        const preferencesChanged = JSON.stringify(oldList.preferences) !== JSON.stringify(newPreferences);
        if (preferencesChanged) {
            return true;
        }

        // Check if category or tags changed
        const categoryChanged = oldList.metadata.category !== newMetadata.category;
        const tagsChanged = JSON.stringify(oldList.metadata.tags) !== JSON.stringify(newMetadata.tags);
        
        if (categoryChanged || tagsChanged) {
            return true;
        }

        // Check if grocery text content changed significantly
        const oldText = oldList.groceryText.toLowerCase();
        const newText = newGroceryText.toLowerCase();
        
        // Simple similarity check - if more than 30% of words changed
        const oldWords = oldText.split(/\s+/).filter(word => word.length > 2);
        const newWords = newText.split(/\s+/).filter(word => word.length > 2);
        
        const commonWords = oldWords.filter(word => newWords.includes(word));
        const similarity = commonWords.length / Math.max(oldWords.length, newWords.length);
        
        return similarity < 0.7; // Less than 70% similarity
    }

    archiveVersion(listId, listData) {
        const versionsKey = `listVersions_${listId}`;
        let versions = this.getVersions(listId);
        
        // Add current version to archive
        const versionData = {
            ...listData,
            archivedAt: new Date().toISOString(),
            versionNumber: listData.metadata.version || 1
        };
        
        versions.unshift(versionData);
        
        // Limit versions per list
        if (versions.length > this.maxVersionsPerList) {
            versions = versions.slice(0, this.maxVersionsPerList);
        }
        
        // Clean up old versions
        versions = this.cleanupOldVersions(versions);
        
        try {
            localStorage.setItem(versionsKey, JSON.stringify(versions));
        } catch (error) {
            console.warn('Failed to archive list version:', error);
        }
    }

    getVersions(listId) {
        const versionsKey = `listVersions_${listId}`;
        try {
            const versions = localStorage.getItem(versionsKey);
            return versions ? JSON.parse(versions) : [];
        } catch (error) {
            console.warn('Failed to load list versions:', error);
            return [];
        }
    }

    getVersionHistory(listId) {
        const versions = this.getVersions(listId);
        const currentList = this.loadList(listId);
        
        if (!currentList) {
            return versions;
        }

        // Add current version to history
        const currentVersion = {
            ...currentList,
            archivedAt: currentList.metadata.lastModified,
            versionNumber: currentList.metadata.version || 1,
            isCurrent: true
        };

        return [currentVersion, ...versions];
    }

    restoreVersion(listId, versionNumber) {
        const versions = this.getVersions(listId);
        const targetVersion = versions.find(v => v.versionNumber === versionNumber);
        
        if (!targetVersion) {
            throw new Error('Version not found');
        }

        // Create a new list based on the restored version
        const restoredList = {
            ...targetVersion,
            id: this.generateListId(),
            metadata: {
                ...targetVersion.metadata,
                created: new Date().toISOString(),
                lastModified: new Date().toISOString(),
                version: 1,
                changeCount: 1,
                lastChangeType: 'restored',
                restoredFrom: {
                    originalListId: listId,
                    versionNumber: versionNumber,
                    restoredAt: new Date().toISOString()
                }
            }
        };

        // Remove archived metadata
        delete restoredList.archivedAt;
        delete restoredList.versionNumber;
        delete restoredList.isCurrent;

        this.saveListData(restoredList);
        return restoredList.id;
    }

    compareVersions(listId, version1, version2) {
        const versions = this.getVersionHistory(listId);
        const v1 = versions.find(v => v.versionNumber === version1);
        const v2 = versions.find(v => v.versionNumber === version2);
        
        if (!v1 || !v2) {
            throw new Error('One or both versions not found');
        }

        const comparison = {
            version1: { number: version1, data: v1 },
            version2: { number: version2, data: v2 },
            changes: {
                items: this.compareGroceryItems(v1.groceryText, v2.groceryText),
                preferences: this.comparePreferences(v1.preferences, v2.preferences),
                metadata: this.compareMetadata(v1.metadata, v2.metadata)
            },
            summary: {
                totalChanges: 0,
                itemChanges: 0,
                preferenceChanges: 0,
                metadataChanges: 0
            }
        };

        // Calculate summary
        comparison.summary.itemChanges = comparison.changes.items.added.length + 
                                       comparison.changes.items.removed.length + 
                                       comparison.changes.items.modified.length;
        comparison.summary.preferenceChanges = comparison.changes.preferences.changed.length;
        comparison.summary.metadataChanges = comparison.changes.metadata.changed.length;
        comparison.summary.totalChanges = comparison.summary.itemChanges + 
                                        comparison.summary.preferenceChanges + 
                                        comparison.summary.metadataChanges;

        return comparison;
    }

    compareGroceryItems(text1, text2) {
        const items1 = this.parseGroceryText(text1);
        const items2 = this.parseGroceryText(text2);
        
        const added = items2.filter(item2 => 
            !items1.some(item1 => item1.toLowerCase() === item2.toLowerCase())
        );
        
        const removed = items1.filter(item1 => 
            !items2.some(item2 => item2.toLowerCase() === item1.toLowerCase())
        );
        
        const modified = items1.filter(item1 => {
            const item2 = items2.find(i2 => i2.toLowerCase() === item1.toLowerCase());
            return item2 && item2 !== item1;
        });

        return { added, removed, modified };
    }

    comparePreferences(prefs1, prefs2) {
        const changed = [];
        const allKeys = new Set([...Object.keys(prefs1), ...Object.keys(prefs2)]);
        
        for (const key of allKeys) {
            if (JSON.stringify(prefs1[key]) !== JSON.stringify(prefs2[key])) {
                changed.push({
                    key,
                    oldValue: prefs1[key],
                    newValue: prefs2[key]
                });
            }
        }
        
        return { changed };
    }

    compareMetadata(meta1, meta2) {
        const changed = [];
        const allKeys = new Set([...Object.keys(meta1), ...Object.keys(meta2)]);
        
        for (const key of allKeys) {
            if (JSON.stringify(meta1[key]) !== JSON.stringify(meta2[key])) {
                changed.push({
                    key,
                    oldValue: meta1[key],
                    newValue: meta2[key]
                });
            }
        }
        
        return { changed };
    }

    cleanupOldVersions(versions) {
        const cutoffDate = new Date();
        cutoffDate.setDate(cutoffDate.getDate() - this.versionRetentionDays);
        
        return versions.filter(version => {
            const archivedDate = new Date(version.archivedAt);
            return archivedDate > cutoffDate;
        });
    }

    getListChangeHistory(listId) {
        const list = this.loadList(listId);
        if (!list) {
            return [];
        }

        const changeHistory = [];
        
        // Add creation event
        if (list.metadata.created) {
            changeHistory.push({
                type: 'created',
                timestamp: list.metadata.created,
                description: 'List created',
                metadata: { version: list.metadata.version }
            });
        }

        // Add modification events
        if (list.metadata.changeCount > 1) {
            changeHistory.push({
                type: 'modified',
                timestamp: list.metadata.lastModified,
                description: `List modified (${list.metadata.changeCount} changes)`,
                metadata: { 
                    changeCount: list.metadata.changeCount,
                    changeType: list.metadata.lastChangeType
                }
            });
        }

        // Add version events
        const versions = this.getVersions(listId);
        versions.forEach(version => {
            changeHistory.push({
                type: 'versioned',
                timestamp: version.archivedAt,
                description: `Version ${version.versionNumber} created`,
                metadata: { 
                    versionNumber: version.versionNumber,
                    reason: version.metadata.lastChangeType || 'major changes'
                }
            });
        });

        // Sort by timestamp (newest first)
        return changeHistory.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
    }

    // Helper Methods
    saveListData(listData) {
        try {
            const existingLists = this.getAllLists();
            const existingIndex = existingLists.findIndex(list => list.id === listData.id);
            
            if (existingIndex !== -1) {
                // Update existing list
                existingLists[existingIndex] = listData;
            } else {
                // Add new list
                existingLists.push(listData);
            }

            // Enforce maximum list limit
            if (existingLists.length > this.maxLists) {
                // Remove oldest lists
                existingLists.sort((a, b) => new Date(a.metadata.created) - new Date(b.metadata.created));
                existingLists.splice(0, existingLists.length - this.maxLists);
            }

            // Save to localStorage
            localStorage.setItem(this.storageKey, JSON.stringify(existingLists));
            
            console.log(`List "${listData.name}" saved successfully`);
            return true;
        } catch (error) {
            console.error('Error saving list data:', error);
            return false;
        }
    }

    parseGroceryText(text) {
        if (!text || typeof text !== 'string') return [];
        
        return text
            .split('\n')
            .map(line => line.trim())
            .filter(line => line.length > 0)
            .map(line => {
                // Remove common prefixes like "- ", "* ", "• ", numbers, etc.
                return line.replace(/^[\s\-\*•\d\.\)]+/, '').trim();
            })
            .filter(item => item.length > 0);
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ListManager;
}

// Make available globally for browser use
if (typeof window !== 'undefined') {
    window.ListManager = ListManager;
}
