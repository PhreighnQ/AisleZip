/**
 * Unit Tests for Enhanced ListManager Class
 * Tests the new naming conventions, categorization, and organization features
 */

function testEnhancedListManager() {
    console.log('🧪 Testing Enhanced ListManager Features...\n');
    
    // Mock localStorage
    const mockStorage = {};
    const originalLocalStorage = window.localStorage;
    
    Object.defineProperty(window, 'localStorage', {
        value: {
            getItem: (key) => mockStorage[key] || null,
            setItem: (key, value) => { mockStorage[key] = value; },
            removeItem: (key) => { delete mockStorage[key]; },
            clear: () => { Object.keys(mockStorage).forEach(key => delete mockStorage[key]); }
        },
        writable: true
    });
    
    let testResults = [];
    
    try {
        // Test 1: Enhanced naming conventions
        console.log('📝 Test 1: Enhanced Naming Conventions');
        const listManager = new ListManager();
        
        // Test auto-categorization
        const weeklyList = listManager.autoCategorizeList('weekly shopping');
        const partyList = listManager.autoCategorizeList('party supplies');
        const workList = listManager.autoCategorizeList('work lunch');
        
        testResults.push({
            test: 'Auto-categorization',
            passed: weeklyList === 'weekly' && partyList === 'party' && workList === 'work',
            expected: 'weekly, party, work',
            actual: `${weeklyList}, ${partyList}, ${workList}`
        });
        
        // Test name formatting
        const formattedName = listManager.formatListName('  weekly   shopping  ');
        testResults.push({
            test: 'Name formatting',
            passed: formattedName === 'Weekly Shopping',
            expected: 'Weekly Shopping',
            actual: formattedName
        });
        
        // Test 2: Enhanced validation
        console.log('✅ Test 2: Enhanced Validation');
        
        const validation1 = listManager.validateListInputs('', 'some text');
        const validation2 = listManager.validateListInputs('valid name', '');
        const validation3 = listManager.validateListInputs('a', 'some text');
        const validation4 = listManager.validateListInputs('valid name', 'some text');
        
        testResults.push({
            test: 'Empty name validation',
            passed: !validation1.valid && validation1.errors.includes('List name is required'),
            expected: 'Should fail with "List name is required" error',
            actual: validation1.valid ? 'Passed' : validation1.errors.join(', ')
        });
        
        testResults.push({
            test: 'Empty text validation',
            passed: !validation2.valid && validation2.errors.includes('Grocery list text is required'),
            expected: 'Should fail with "Grocery list text is required" error',
            actual: validation2.valid ? 'Passed' : validation2.errors.join(', ')
        });
        
        testResults.push({
            test: 'Short name validation',
            passed: !validation3.valid && validation3.errors.includes('List name too short'),
            expected: 'Should fail with "List name too short" error',
            actual: validation3.valid ? 'Passed' : validation3.errors.join(', ')
        });
        
        testResults.push({
            test: 'Valid input validation',
            passed: validation4.valid,
            expected: 'Should pass validation',
            actual: validation4.valid ? 'Passed' : validation4.errors.join(', ')
        });
        
        // Test 3: Auto-tag generation
        console.log('🏷️ Test 3: Auto-tag Generation');
        
        const tags1 = listManager.autoGenerateTags('budget shopping', 'cheap items, sale products');
        const tags2 = listManager.autoGenerateTags('premium groceries', 'organic vegetables, quality meat');
        const tags3 = listManager.autoGenerateTags('quick trip', 'fast food, express items');
        
        testResults.push({
            test: 'Budget tag generation',
            passed: tags1.includes('budget'),
            expected: 'Should include "budget" tag',
            actual: tags1.join(', ')
        });
        
        testResults.push({
            test: 'Premium tag generation',
            passed: tags2.includes('premium'),
            expected: 'Should include "premium" tag',
            actual: tags2.join(', ')
        });
        
        testResults.push({
            test: 'Quick tag generation',
            passed: tags3.includes('quick'),
            expected: 'Should include "quick" tag',
            actual: tags3.join(', ')
        });
        
        // Test 4: Enhanced save with metadata
        console.log('💾 Test 4: Enhanced Save with Metadata');
        
        const success1 = listManager.saveList('Test List', 'milk, bread', [], {}, {
            category: 'weekly',
            tags: ['test', 'demo']
        });
        
        const success2 = listManager.saveList('Another List', 'eggs, cheese', [], {}, {
            category: 'monthly'
        });
        
        testResults.push({
            test: 'Save with custom category and tags',
            passed: success1,
            expected: 'Should save successfully',
            actual: success1 ? 'Saved' : 'Failed'
        });
        
        testResults.push({
            test: 'Save with auto-categorization',
            passed: success2,
            expected: 'Should save successfully',
            actual: success2 ? 'Saved' : 'Failed'
        });
        
        // Test 5: List organization features
        console.log('🗂️ Test 5: List Organization Features');
        
        const lists = listManager.getAllLists();
        const weeklyLists = listManager.getListsByCategory('weekly');
        const sortedLists = listManager.getSortedLists('name', 'asc');
        const stats = listManager.getListStatistics();
        
        testResults.push({
            test: 'Category filtering',
            passed: weeklyLists.length > 0 && weeklyLists.every(list => 
                list.metadata && list.metadata.category === 'weekly'
            ),
            expected: 'Should return only weekly lists',
            actual: `${weeklyLists.length} weekly lists found`
        });
        
        testResults.push({
            test: 'List sorting',
            passed: sortedLists.length > 1 && 
                sortedLists[0].name.toLowerCase() < sortedLists[1].name.toLowerCase(),
            expected: 'Should return sorted lists',
            actual: `Sorted ${sortedLists.length} lists`
        });
        
        testResults.push({
            test: 'Statistics generation',
            passed: stats.totalLists > 0 && typeof stats.categories === 'object',
            expected: 'Should generate valid statistics',
            actual: `${stats.totalLists} lists, ${Object.keys(stats.categories).length} categories`
        });
        
        // Test 6: Search functionality
        console.log('🔍 Test 6: Search Functionality');
        
        const searchResults = listManager.searchLists('test');
        const tagSearchResults = listManager.searchLists('demo');
        
        testResults.push({
            test: 'Name search',
            passed: searchResults.length > 0 && searchResults.some(list => 
                list.name.toLowerCase().includes('test')
            ),
            expected: 'Should find lists with "test" in name',
            actual: `${searchResults.length} results found`
        });
        
        testResults.push({
            test: 'Tag search',
            passed: tagSearchResults.length > 0 && tagSearchResults.some(list => 
                list.metadata && list.metadata.tags && list.metadata.tags.includes('demo')
            ),
            expected: 'Should find lists with "demo" tag',
            actual: `${tagSearchResults.length} results found`
        });
        
        // Test 7: Suggested names
        console.log('\n🧪 Test 7: Suggested names');
        const suggestions = listManager.getSuggestedListNames();
        if (suggestions.length > 0 && suggestions.every(s => typeof s === 'string')) {
            console.log('✅ Suggested names generated successfully');
            testResults.push({
                test: 'Suggested names generation',
                passed: true,
                expected: 'Array of string suggestions',
                actual: `${suggestions.length} suggestions generated`
            });
        } else {
            console.log('❌ Suggested names generation failed');
            testResults.push({
                test: 'Suggested names generation',
                passed: false,
                expected: 'Array of string suggestions',
                actual: `Got: ${JSON.stringify(suggestions)}`
            });
        }

        // Test 8: List sharing functionality
        console.log('\n🧪 Test 8: List sharing functionality');
        
        // Test URL encoding/decoding
        const testList = {
            name: 'Test Share List',
            groceryText: 'milk, bread, eggs',
            preferences: { maxStores: 3 },
            metadata: { category: 'test', tags: ['shared'] }
        };
        
        try {
            const encodedData = btoa(JSON.stringify(testList));
            const decodedData = listManager.decodeSharedList(encodedData);
            
            if (decodedData.name === testList.name && 
                decodedData.groceryText === testList.groceryText) {
                console.log('✅ URL encoding/decoding works correctly');
                testResults.push({
                    test: 'URL encoding/decoding',
                    passed: true,
                    expected: 'Decoded data matches original',
                    actual: 'Data encoded and decoded successfully'
                });
            } else {
                console.log('❌ URL encoding/decoding failed');
                testResults.push({
                    test: 'URL encoding/decoding',
                    passed: false,
                    expected: 'Decoded data matches original',
                    actual: `Decoded: ${JSON.stringify(decodedData)}`
                });
            }
        } catch (error) {
            console.log('❌ URL encoding/decoding failed with error:', error.message);
            testResults.push({
                test: 'URL encoding/decoding',
                passed: false,
                expected: 'No errors during encoding/decoding',
                actual: `Error: ${error.message}`
            });
        }

        // Test 9: Import shared list
        console.log('\n🧪 Test 9: Import shared list');
        try {
            const importedName = listManager.importSharedList(encodedData, 'Custom Import Name');
            
            if (importedName && importedName.includes('Custom Import Name')) {
                console.log('✅ Shared list import works correctly');
                testResults.push({
                    test: 'Shared list import',
                    passed: true,
                    expected: 'List imported with custom name',
                    actual: `Imported as: ${importedName}`
                });
                
                // Verify the imported list exists
                const importedList = listManager.loadListByName(importedName);
                if (importedList && importedList.metadata.imported) {
                    console.log('✅ Imported list metadata is correct');
                    testResults.push({
                        test: 'Imported list metadata',
                        passed: true,
                        expected: 'List has imported metadata',
                        actual: 'Metadata includes imported flag and original name'
                    });
                } else {
                    console.log('❌ Imported list metadata is incorrect');
                    testResults.push({
                        test: 'Imported list metadata',
                        passed: false,
                        expected: 'List has imported metadata',
                        actual: `Metadata: ${JSON.stringify(importedList?.metadata)}`
                    });
                }
            } else {
                console.log('❌ Shared list import failed');
                testResults.push({
                    test: 'Shared list import',
                    passed: false,
                    expected: 'List imported with custom name',
                    actual: `Import result: ${importedName}`
                });
            }
        } catch (error) {
            console.log('❌ Shared list import failed with error:', error.message);
            testResults.push({
                test: 'Shared list import',
                passed: false,
                expected: 'No errors during import',
                actual: `Error: ${error.message}`
            });
        }

        // Test 10: Unique name generation
        console.log('\n🧪 Test 10: Unique name generation');
        const baseName = 'Test List';
        const uniqueName1 = listManager.generateUniqueName(baseName);
        const uniqueName2 = listManager.generateUniqueName(baseName);
        
        if (uniqueName1 === baseName && uniqueName2 === `${baseName} (1)`) {
            console.log('✅ Unique name generation works correctly');
            testResults.push({
                test: 'Unique name generation',
                passed: true,
                expected: 'Unique names generated for duplicates',
                actual: `Generated: ${uniqueName1}, ${uniqueName2}`
            });
        } else {
            console.log('❌ Unique name generation failed');
            testResults.push({
                test: 'Unique name generation',
                passed: false,
                expected: 'Unique names generated for duplicates',
                actual: `Generated: ${uniqueName1}, ${uniqueName2}`
            });
        }

        // Test 11: Shareable lists retrieval
        console.log('Test 11: Shareable lists retrieval');
        const shareableLists = listManager.getShareableLists();
        console.assert(shareableLists.length === 1, 'Should return 1 shareable list');
        console.assert(shareableLists[0].metadata.imported === true, 'Should have imported flag');

        // Test 12: Version creation and history tracking
        console.log('Test 12: Version creation and history tracking');
        const originalList = listManager.loadListByName('Test List');
        const originalVersion = originalList.metadata.version;
        
        // Make significant changes to trigger versioning
        const newGroceryText = 'Milk\nBread\nEggs\nButter\nCheese\nYogurt\nApples';
        const newMetadata = { category: 'Weekly', tags: ['fresh', 'dairy'] };
        listManager.saveList('Test List', newGroceryText, {}, newMetadata);
        
        const updatedList = listManager.loadListByName('Test List');
        console.assert(updatedList.metadata.version > originalVersion, 'Version should be incremented');
        console.assert(updatedList.metadata.changeCount > 1, 'Change count should be incremented');
        
        // Check version history
        const versions = listManager.getVersions(updatedList.id);
        console.assert(versions.length > 0, 'Should have archived versions');
        console.assert(versions[0].versionNumber === originalVersion, 'First version should match original');

        // Test 13: Version comparison
        console.log('Test 13: Version comparison');
        const comparison = listManager.compareVersions(updatedList.id, originalVersion, updatedList.metadata.version);
        console.assert(comparison.summary.totalChanges > 0, 'Should detect changes between versions');
        console.assert(comparison.changes.items.added.length > 0, 'Should detect added items');
        console.assert(comparison.changes.metadata.changed.length > 0, 'Should detect metadata changes');

        // Test 14: Version restoration
        console.log('Test 14: Version restoration');
        const restoredListId = listManager.restoreVersion(updatedList.id, originalVersion);
        const restoredList = listManager.loadList(restoredListId);
        console.assert(restoredList.metadata.version === 1, 'Restored list should start at version 1');
        console.assert(restoredList.metadata.lastChangeType === 'restored', 'Should mark as restored');
        console.assert(restoredList.metadata.restoredFrom, 'Should have restoration metadata');

        // Test 15: Change history tracking
        console.log('Test 15: Change history tracking');
        const changeHistory = listManager.getListChangeHistory(updatedList.id);
        console.assert(changeHistory.length > 0, 'Should have change history');
        console.assert(changeHistory.some(change => change.type === 'created'), 'Should have creation event');
        console.assert(changeHistory.some(change => change.type === 'versioned'), 'Should have versioning events');

        // Test 16: Version cleanup
        console.log('Test 16: Version cleanup');
        const allVersions = listManager.getVersionHistory(updatedList.id);
        const originalCount = allVersions.length;
        
        // Simulate old versions by modifying dates
        const oldVersions = listManager.getVersions(updatedList.id);
        oldVersions.forEach(version => {
            version.archivedAt = new Date(Date.now() - 100 * 24 * 60 * 60 * 1000).toISOString(); // 100 days ago
        });
        localStorage.setItem(`listVersions_${updatedList.id}`, JSON.stringify(oldVersions));
        
        const cleanedVersions = listManager.cleanupOldVersions(oldVersions);
        console.assert(cleanedVersions.length < oldVersions.length, 'Should remove old versions');

        console.log('✅ All enhanced ListManager tests passed!');
    } catch (error) {
        console.error('❌ Test suite failed with error:', error);
        testResults.push({
            test: 'Test suite execution',
            passed: false,
            expected: 'All tests should run without errors',
            actual: `Error: ${error.message}`
        });
    }
    
    // Restore original localStorage
    Object.defineProperty(window, 'localStorage', {
        value: originalLocalStorage,
        writable: true
    });
    
    // Report results
    console.log('\n📊 Test Results Summary:');
    console.log('========================');
    
    const passedTests = testResults.filter(result => result.passed).length;
    const totalTests = testResults.length;
    
    testResults.forEach((result, index) => {
        const status = result.passed ? '✅ PASS' : '❌ FAIL';
        console.log(`${index + 1}. ${status} - ${result.test}`);
        if (!result.passed) {
            console.log(`   Expected: ${result.expected}`);
            console.log(`   Actual: ${result.actual}`);
        }
    });
    
    console.log(`\n🎯 Overall Result: ${passedTests}/${totalTests} tests passed`);
    
    if (passedTests === totalTests) {
        console.log('🎉 All enhanced ListManager tests passed!');
    } else {
        console.log('⚠️ Some tests failed. Please review the implementation.');
    }
    
    return testResults;
}

// Run tests if this file is loaded directly
if (typeof window !== 'undefined' && window.location.pathname.includes('listManager.test.js')) {
    // Wait for ListManager to be available
    setTimeout(() => {
        if (typeof ListManager !== 'undefined') {
            testEnhancedListManager();
        } else {
            console.error('ListManager class not found. Make sure to load listManager.js first.');
        }
    }, 100);
}
