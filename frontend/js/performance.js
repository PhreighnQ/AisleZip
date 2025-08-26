/**
 * Performance Optimization Module
 * Provides intelligent caching, lazy loading, and performance monitoring
 */

class PerformanceOptimizer {
    constructor() {
        this.cache = new Map();
        this.lazyLoadQueue = [];
        this.performanceMetrics = {
            cacheHits: 0,
            cacheMisses: 0,
            lazyLoadCount: 0,
            memoryUsage: 0,
            loadTimes: []
        };
        
        this.cacheConfig = {
            maxSize: 100, // Maximum number of cached items
            maxAge: 300000, // 5 minutes in milliseconds
            cleanupInterval: 60000 // Cleanup every minute
        };
        
        this.setupPerformanceMonitoring();
        this.startCacheCleanup();
    }

    /**
     * Setup performance monitoring
     */
    setupPerformanceMonitoring() {
        // Monitor page load performance
        if ('performance' in window) {
            window.addEventListener('load', () => {
                setTimeout(() => {
                    this.recordPageLoadPerformance();
                }, 0);
            });
        }

        // Monitor memory usage
        if ('memory' in performance) {
            setInterval(() => {
                this.recordMemoryUsage();
            }, 30000); // Every 30 seconds
        }

        // Monitor frame rate
        this.setupFrameRateMonitoring();

        // Monitor network performance
        this.setupNetworkMonitoring();
    }

    /**
     * Record page load performance metrics
     */
    recordPageLoadPerformance() {
        try {
            const perfData = performance.getEntriesByType('navigation')[0];
            if (perfData) {
                const loadTime = perfData.loadEventEnd - perfData.fetchStart;
                this.performanceMetrics.loadTimes.push(loadTime);
                
                // Keep only last 10 load times
                if (this.performanceMetrics.loadTimes.length > 10) {
                    this.performanceMetrics.loadTimes.shift();
                }
                
                console.log('Page Load Performance:', {
                    'DOM Content Loaded': perfData.domContentLoadedEventEnd - perfData.domContentLoadedEventStart + 'ms',
                    'Load Complete': perfData.loadEventEnd - perfData.loadEventStart + 'ms',
                    'Total Load Time': loadTime + 'ms'
                });
                
                // Log performance warnings
                if (loadTime > 3000) {
                    console.warn('Page load time is slow:', loadTime + 'ms');
                }
            }
        } catch (error) {
            console.warn('Failed to record page load performance:', error);
        }
    }

    /**
     * Record memory usage
     */
    recordMemoryUsage() {
        try {
            const memoryInfo = performance.memory;
            this.performanceMetrics.memoryUsage = memoryInfo.usedJSHeapSize;
            
            if (memoryInfo.usedJSHeapSize > 50 * 1024 * 1024) { // 50MB threshold
                console.warn('High memory usage detected:', Math.round(memoryInfo.usedJSHeapSize / 1024 / 1024) + 'MB');
                this.cleanupCache(); // Aggressive cleanup
            }
        } catch (error) {
            console.warn('Failed to record memory usage:', error);
        }
    }

    /**
     * Setup frame rate monitoring
     */
    setupFrameRateMonitoring() {
        let frameCount = 0;
        let lastTime = performance.now();
        
        const countFrames = () => {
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
        };
        
        requestAnimationFrame(countFrames);
    }

    /**
     * Setup network performance monitoring
     */
    setupNetworkMonitoring() {
        if ('connection' in navigator) {
            const connection = navigator.connection;
            
            connection.addEventListener('change', () => {
                console.log('Network connection changed:', {
                    effectiveType: connection.effectiveType,
                    downlink: connection.downlink + ' Mbps',
                    rtt: connection.rtt + ' ms'
                });
            });
        }
    }

    /**
     * Cache data with intelligent key generation
     * @param {string} key - Cache key
     * @param {*} data - Data to cache
     * @param {Object} options - Caching options
     */
    cacheData(key, data, options = {}) {
        const cacheItem = {
            data: data,
            timestamp: Date.now(),
            accessCount: 0,
            size: this.estimateDataSize(data),
            maxAge: options.maxAge || this.cacheConfig.maxAge
        };
        
        // Check if cache is full
        if (this.cache.size >= this.cacheConfig.maxSize) {
            this.evictLeastUsed();
        }
        
        this.cache.set(key, cacheItem);
    }

    /**
     * Retrieve cached data
     * @param {string} key - Cache key
     * @returns {*} Cached data or null if not found/expired
     */
    getCachedData(key) {
        const cacheItem = this.cache.get(key);
        
        if (!cacheItem) {
            this.performanceMetrics.cacheMisses++;
            return null;
        }
        
        // Check if expired
        if (Date.now() - cacheItem.timestamp > cacheItem.maxAge) {
            this.cache.delete(key);
            this.performanceMetrics.cacheMisses++;
            return null;
        }
        
        // Update access count and timestamp
        cacheItem.accessCount++;
        cacheItem.lastAccess = Date.now();
        
        this.performanceMetrics.cacheHits++;
        return cacheItem.data;
    }

    /**
     * Estimate data size for memory management
     * @param {*} data - Data to estimate size of
     * @returns {number} Estimated size in bytes
     */
    estimateDataSize(data) {
        try {
            const jsonString = JSON.stringify(data);
            return new Blob([jsonString]).size;
        } catch (error) {
            // Fallback estimation
            return String(data).length * 2; // Rough estimate: 2 bytes per character
        }
    }

    /**
     * Evict least used cache items
     */
    evictLeastUsed() {
        const items = Array.from(this.cache.entries());
        
        // Sort by access count and last access time
        items.sort((a, b) => {
            if (a[1].accessCount !== b[1].accessCount) {
                return a[1].accessCount - b[1].accessCount;
            }
            return (a[1].lastAccess || a[1].timestamp) - (b[1].lastAccess || b[1].timestamp);
        });
        
        // Remove bottom 20% of items
        const itemsToRemove = Math.ceil(items.length * 0.2);
        for (let i = 0; i < itemsToRemove; i++) {
            this.cache.delete(items[i][0]);
        }
        
        console.log(`Evicted ${itemsToRemove} cache items to free memory`);
    }

    /**
     * Cleanup expired cache items
     */
    cleanupCache() {
        const now = Date.now();
        let removedCount = 0;
        
        for (const [key, item] of this.cache.entries()) {
            if (now - item.timestamp > item.maxAge) {
                this.cache.delete(key);
                removedCount++;
            }
        }
        
        if (removedCount > 0) {
            console.log(`Cleaned up ${removedCount} expired cache items`);
        }
    }

    /**
     * Start automatic cache cleanup
     */
    startCacheCleanup() {
        setInterval(() => {
            this.cleanupCache();
        }, this.cacheConfig.cleanupInterval);
    }

    /**
     * Setup lazy loading for elements
     * @param {string} selector - CSS selector for elements to lazy load
     * @param {Function} loadCallback - Callback function to load content
     * @param {Object} options - Lazy loading options
     */
    setupLazyLoading(selector, loadCallback, options = {}) {
        const defaultOptions = {
            rootMargin: '50px',
            threshold: 0.1,
            delay: 100
        };
        
        const config = { ...defaultOptions, ...options };
        
        if ('IntersectionObserver' in window) {
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const element = entry.target;
                        
                        // Add delay if specified
                        setTimeout(() => {
                            loadCallback(element);
                            observer.unobserve(element);
                            this.performanceMetrics.lazyLoadCount++;
                        }, config.delay);
                    }
                });
            }, config);
            
            // Observe all matching elements
            const elements = document.querySelectorAll(selector);
            elements.forEach(element => observer.observe(element));
            
            console.log(`Lazy loading setup for ${elements.length} elements`);
        } else {
            // Fallback: load all elements immediately
            console.warn('IntersectionObserver not supported, loading all elements immediately');
            const elements = document.querySelectorAll(selector);
            elements.forEach(element => loadCallback(element));
        }
    }

    /**
     * Debounce function calls for performance
     * @param {Function} func - Function to debounce
     * @param {number} wait - Wait time in milliseconds
     * @returns {Function} Debounced function
     */
    debounce(func, wait) {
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

    /**
     * Throttle function calls for performance
     * @param {Function} func - Function to throttle
     * @param {number} limit - Time limit in milliseconds
     * @returns {Function} Throttled function
     */
    throttle(func, limit) {
        let inThrottle;
        return function executedFunction(...args) {
            if (!inThrottle) {
                func.apply(this, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    /**
     * Optimize images for better performance
     * @param {string} selector - CSS selector for images
     */
    optimizeImages(selector = 'img') {
        const images = document.querySelectorAll(selector);
        
        images.forEach(img => {
            // Add loading="lazy" for native lazy loading
            if (!img.hasAttribute('loading')) {
                img.setAttribute('loading', 'lazy');
            }
            
            // Add decoding="async" for better performance
            if (!img.hasAttribute('decoding')) {
                img.setAttribute('decoding', 'async');
            }
            
            // Add error handling
            img.addEventListener('error', () => {
                console.warn('Image failed to load:', img.src);
                // Could add fallback image here
            });
        });
        
        console.log(`Optimized ${images.length} images for performance`);
    }

    /**
     * Preload critical resources
     * @param {Array} resources - Array of resource URLs to preload
     */
    preloadResources(resources) {
        resources.forEach(resource => {
            const link = document.createElement('link');
            link.rel = 'preload';
            link.href = resource.url;
            link.as = resource.type || 'fetch';
            
            if (resource.crossOrigin) {
                link.crossOrigin = resource.crossOrigin;
            }
            
            document.head.appendChild(link);
        });
        
        console.log(`Preloaded ${resources.length} critical resources`);
    }

    /**
     * Get performance metrics
     * @returns {Object} Current performance metrics
     */
    getPerformanceMetrics() {
        return { ...this.performanceMetrics };
    }

    /**
     * Reset performance metrics
     */
    resetPerformanceMetrics() {
        this.performanceMetrics = {
            cacheHits: 0,
            cacheMisses: 0,
            lazyLoadCount: 0,
            memoryUsage: 0,
            loadTimes: []
        };
    }

    /**
     * Generate performance report
     * @returns {Object} Performance report
     */
    generatePerformanceReport() {
        const metrics = this.getPerformanceMetrics();
        const cacheSize = this.cache.size;
        const cacheEfficiency = metrics.cacheHits / (metrics.cacheHits + metrics.cacheMisses) || 0;
        
        const avgLoadTime = metrics.loadTimes.length > 0 
            ? metrics.loadTimes.reduce((a, b) => a + b, 0) / metrics.loadTimes.length 
            : 0;
        
        return {
            cache: {
                size: cacheSize,
                hits: metrics.cacheHits,
                misses: metrics.cacheMisses,
                efficiency: Math.round(cacheEfficiency * 100) + '%'
            },
            performance: {
                lazyLoadCount: metrics.lazyLoadCount,
                memoryUsage: Math.round(metrics.memoryUsage / 1024 / 1024) + 'MB',
                averageLoadTime: Math.round(avgLoadTime) + 'ms'
            },
            recommendations: this.generateRecommendations(metrics, cacheEfficiency, avgLoadTime)
        };
    }

    /**
     * Generate performance recommendations
     * @param {Object} metrics - Performance metrics
     * @param {number} cacheEfficiency - Cache hit rate
     * @param {number} avgLoadTime - Average load time
     * @returns {Array} Array of recommendations
     */
    generateRecommendations(metrics, cacheEfficiency, avgLoadTime) {
        const recommendations = [];
        
        if (cacheEfficiency < 0.5) {
            recommendations.push('Consider increasing cache size or improving cache key strategy');
        }
        
        if (avgLoadTime > 3000) {
            recommendations.push('Page load time is slow, consider optimizing critical resources');
        }
        
        if (metrics.memoryUsage > 50 * 1024 * 1024) {
            recommendations.push('High memory usage detected, consider implementing memory cleanup');
        }
        
        if (recommendations.length === 0) {
            recommendations.push('Performance is within acceptable ranges');
        }
        
        return recommendations;
    }

    /**
     * Test the performance optimizer
     * @returns {Object} Test results
     */
    test() {
        console.log('Testing PerformanceOptimizer...');
        
        // Test caching
        this.cacheData('test-key', { test: 'data' });
        const cachedData = this.getCachedData('test-key');
        console.log('Cache test:', cachedData ? 'PASSED' : 'FAILED');
        
        // Test debouncing
        let callCount = 0;
        const debouncedFunc = this.debounce(() => callCount++, 100);
        debouncedFunc();
        debouncedFunc();
        debouncedFunc();
        
        setTimeout(() => {
            console.log('Debounce test:', callCount === 1 ? 'PASSED' : 'FAILED');
        }, 150);
        
        // Test throttling
        let throttleCount = 0;
        const throttledFunc = this.throttle(() => throttleCount++, 100);
        throttledFunc();
        throttledFunc();
        throttledFunc();
        
        setTimeout(() => {
            console.log('Throttle test:', throttleCount === 1 ? 'PASSED' : 'FAILED');
        }, 50);
        
        // Generate report
        const report = this.generatePerformanceReport();
        console.log('Performance report:', report);
        
        return {
            cacheTest: cachedData ? 'PASSED' : 'FAILED',
            debounceTest: 'PENDING',
            throttleTest: 'PENDING',
            report: report
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { PerformanceOptimizer };
}
