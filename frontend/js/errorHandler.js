/**
 * Enhanced Error Handling Module
 * Provides comprehensive error handling, logging, and user-friendly error messages
 */

class ErrorHandler {
    constructor() {
        this.errorLog = [];
        this.maxErrorLogSize = 100;
        this.errorCounts = new Map();
        this.recoveryStrategies = new Map();
        
        this.setupGlobalErrorHandling();
        this.initializeRecoveryStrategies();
    }

    /**
     * Setup global error handling
     */
    setupGlobalErrorHandling() {
        // Handle unhandled promise rejections
        window.addEventListener('unhandledrejection', (event) => {
            this.handleError('Unhandled Promise Rejection', event.reason, {
                type: 'promise',
                stack: event.reason?.stack,
                context: 'global'
            });
        });

        // Handle JavaScript errors
        window.addEventListener('error', (event) => {
            this.handleError('JavaScript Error', event.error || event.message, {
                type: 'javascript',
                filename: event.filename,
                lineno: event.lineno,
                colno: event.colno,
                stack: event.error?.stack,
                context: 'global'
            });
        });

        // Handle resource loading errors
        window.addEventListener('error', (event) => {
            if (event.target !== window) {
                this.handleError('Resource Loading Error', `Failed to load ${event.target.tagName}`, {
                    type: 'resource',
                    resource: event.target.src || event.target.href,
                    context: 'resource'
                });
            }
        }, true);

        // Handle console errors
        this.interceptConsoleErrors();
    }

    /**
     * Intercept console errors for better tracking
     */
    interceptConsoleErrors() {
        const originalError = console.error;
        const originalWarn = console.warn;
        
        console.error = (...args) => {
            this.handleError('Console Error', args.join(' '), {
                type: 'console',
                context: 'console',
                timestamp: new Date().toISOString()
            });
            originalError.apply(console, args);
        };
        
        console.warn = (...args) => {
            this.handleError('Console Warning', args.join(' '), {
                type: 'console',
                severity: 'warning',
                context: 'console',
                timestamp: new Date().toISOString()
            });
            originalWarn.apply(console, args);
        };
    }

    /**
     * Initialize recovery strategies for common errors
     */
    initializeRecoveryStrategies() {
        // Network error recovery
        this.recoveryStrategies.set('network', {
            retryCount: 3,
            retryDelay: 1000,
            backoffMultiplier: 2,
            maxRetryDelay: 10000
        });

        // Storage error recovery
        this.recoveryStrategies.set('storage', {
            retryCount: 2,
            retryDelay: 500,
            fallbackStrategy: 'memory'
        });

        // API error recovery
        this.recoveryStrategies.set('api', {
            retryCount: 3,
            retryDelay: 2000,
            backoffMultiplier: 1.5,
            maxRetryDelay: 15000
        });
    }

    /**
     * Handle errors with comprehensive logging and recovery
     * @param {string} errorType - Type of error
     * @param {Error|string} error - Error object or message
     * @param {Object} context - Additional context information
     */
    handleError(errorType, error, context = {}) {
        const errorInfo = {
            id: this.generateErrorId(),
            type: errorType,
            message: error instanceof Error ? error.message : String(error),
            stack: error instanceof Error ? error.stack : undefined,
            timestamp: new Date().toISOString(),
            userAgent: navigator.userAgent,
            url: window.location.href,
            context: context,
            severity: this.determineSeverity(errorType, context)
        };

        // Log the error
        this.logError(errorInfo);

        // Update error counts
        this.updateErrorCounts(errorType);

        // Attempt recovery if possible
        this.attemptRecovery(errorInfo);

        // Show user-friendly error message
        this.showUserFriendlyError(errorInfo);

        // Send to analytics/monitoring if configured
        this.sendToMonitoring(errorInfo);
    }

    /**
     * Generate unique error ID
     * @returns {string} Unique error ID
     */
    generateErrorId() {
        return 'err_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    /**
     * Determine error severity
     * @param {string} errorType - Type of error
     * @param {Object} context - Error context
     * @returns {string} Error severity level
     */
    determineSeverity(errorType, context) {
        const criticalErrors = ['unhandledrejection', 'javascript', 'resource'];
        const warningErrors = ['console', 'api'];
        
        if (criticalErrors.includes(errorType)) {
            return 'critical';
        } else if (warningErrors.includes(errorType)) {
            return 'warning';
        } else if (context.severity) {
            return context.severity;
        }
        
        return 'error';
    }

    /**
     * Log error to internal log
     * @param {Object} errorInfo - Error information
     */
    logError(errorInfo) {
        this.errorLog.push(errorInfo);
        
        // Maintain log size
        if (this.errorLog.length > this.maxErrorLogSize) {
            this.errorLog.shift();
        }
        
        // Log to console for debugging
        console.group(`🚨 ${errorInfo.type} (${errorInfo.severity})`);
        console.error('Message:', errorInfo.message);
        console.error('Context:', errorInfo.context);
        console.error('Timestamp:', errorInfo.timestamp);
        console.error('Error ID:', errorInfo.id);
        if (errorInfo.stack) {
            console.error('Stack:', errorInfo.stack);
        }
        console.groupEnd();
    }

    /**
     * Update error count statistics
     * @param {string} errorType - Type of error
     */
    updateErrorCounts(errorType) {
        const currentCount = this.errorCounts.get(errorType) || 0;
        this.errorCounts.set(errorType, currentCount + 1);
    }

    /**
     * Attempt to recover from error
     * @param {Object} errorInfo - Error information
     */
    attemptRecovery(errorInfo) {
        const strategy = this.getRecoveryStrategy(errorInfo);
        
        if (strategy && strategy.retryCount > 0) {
            console.log(`Attempting recovery for ${errorInfo.type} error...`);
            
            // Implement retry logic based on error type
            switch (errorInfo.type) {
                case 'network':
                    this.retryNetworkOperation(errorInfo, strategy);
                    break;
                case 'storage':
                    this.retryStorageOperation(errorInfo, strategy);
                    break;
                case 'api':
                    this.retryApiOperation(errorInfo, strategy);
                    break;
                default:
                    console.log('No recovery strategy available for this error type');
            }
        }
    }

    /**
     * Get recovery strategy for error type
     * @param {Object} errorInfo - Error information
     * @returns {Object|null} Recovery strategy or null
     */
    getRecoveryStrategy(errorInfo) {
        // Map error types to recovery strategies
        if (errorInfo.message.includes('network') || errorInfo.message.includes('fetch')) {
            return this.recoveryStrategies.get('network');
        } else if (errorInfo.message.includes('storage') || errorInfo.message.includes('localStorage')) {
            return this.recoveryStrategies.get('storage');
        } else if (errorInfo.message.includes('api') || errorInfo.message.includes('http')) {
            return this.recoveryStrategies.get('api');
        }
        
        return null;
    }

    /**
     * Retry network operation with exponential backoff
     * @param {Object} errorInfo - Error information
     * @param {Object} strategy - Recovery strategy
     */
    retryNetworkOperation(errorInfo, strategy) {
        let retryCount = 0;
        let delay = strategy.retryDelay;
        
        const retry = () => {
            if (retryCount < strategy.retryCount) {
                retryCount++;
                console.log(`Retrying network operation (attempt ${retryCount}/${strategy.retryCount})...`);
                
                setTimeout(() => {
                    // Here you would retry the actual network operation
                    // For now, just log the retry attempt
                    console.log(`Network retry attempt ${retryCount} completed`);
                    
                    // Increase delay for next retry
                    delay = Math.min(delay * strategy.backoffMultiplier, strategy.maxRetryDelay);
                }, delay);
            } else {
                console.error('Network operation failed after all retry attempts');
            }
        };
        
        retry();
    }

    /**
     * Retry storage operation
     * @param {Object} errorInfo - Error information
     * @param {Object} strategy - Recovery strategy
     */
    retryStorageOperation(errorInfo, strategy) {
        console.log('Attempting storage operation recovery...');
        
        // Try to clear localStorage and retry
        try {
            localStorage.clear();
            console.log('Storage cleared, retrying operation...');
        } catch (error) {
            console.error('Failed to clear storage:', error);
        }
    }

    /**
     * Retry API operation
     * @param {Object} errorInfo - Error information
     * @param {Object} strategy - Recovery strategy
     */
    retryApiOperation(errorInfo, strategy) {
        let retryCount = 0;
        let delay = strategy.retryDelay;
        
        const retry = () => {
            if (retryCount < strategy.retryCount) {
                retryCount++;
                console.log(`Retrying API operation (attempt ${retryCount}/${strategy.retryCount})...`);
                
                setTimeout(() => {
                    // Here you would retry the actual API operation
                    console.log(`API retry attempt ${retryCount} completed`);
                    
                    // Increase delay for next retry
                    delay = Math.min(delay * strategy.backoffMultiplier, strategy.maxRetryDelay);
                }, delay);
            } else {
                console.error('API operation failed after all retry attempts');
            }
        };
        
        retry();
    }

    /**
     * Show user-friendly error message
     * @param {Object} errorInfo - Error information
     */
    showUserFriendlyError(errorInfo) {
        const message = this.getUserFriendlyMessage(errorInfo);
        const severity = errorInfo.severity;
        
        // Create error notification
        this.showErrorNotification(message, severity, errorInfo.id);
        
        // Log to results section if available
        if (window.resultsSection) {
            const errorClass = severity === 'critical' ? 'critical-error' : 
                             severity === 'warning' ? 'warning-message' : 'error-message';
            
            const errorHTML = `
                <div class="${errorClass}" data-error-id="${errorInfo.id}">
                    <div class="error-header">
                        <span class="error-icon">⚠️</span>
                        <span class="error-title">${this.getErrorTitle(errorInfo)}</span>
                        <button class="error-dismiss" onclick="this.parentElement.parentElement.remove()">×</button>
                    </div>
                    <div class="error-message">${message}</div>
                    <div class="error-actions">
                        <button class="error-action-btn" onclick="errorHandler.showErrorDetails('${errorInfo.id}')">
                            Show Details
                        </button>
                        <button class="error-action-btn" onclick="errorHandler.retryOperation('${errorInfo.id}')">
                            Retry
                        </button>
                    </div>
                </div>
            `;
            
            window.resultsSection.insertAdjacentHTML('afterbegin', errorHTML);
        }
    }

    /**
     * Get user-friendly error message
     * @param {Object} errorInfo - Error information
     * @returns {string} User-friendly message
     */
    getUserFriendlyMessage(errorInfo) {
        const messages = {
            'network': 'We\'re having trouble connecting to our servers. Please check your internet connection and try again.',
            'storage': 'There was an issue saving your data. Your information may not be saved.',
            'api': 'We\'re experiencing technical difficulties. Please try again in a few moments.',
            'resource': 'Some resources failed to load. The app may not work as expected.',
            'javascript': 'Something went wrong with the application. Please refresh the page and try again.',
            'promise': 'An operation failed unexpectedly. Please try again.',
            'console': 'A warning occurred. This may affect app functionality.',
            'default': 'An unexpected error occurred. Please try again or contact support if the problem persists.'
        };
        
        // Try to match error type to message
        for (const [key, message] of Object.entries(messages)) {
            if (errorInfo.type.toLowerCase().includes(key) || 
                errorInfo.message.toLowerCase().includes(key)) {
                return message;
            }
        }
        
        return messages.default;
    }

    /**
     * Get error title for display
     * @param {Object} errorInfo - Error information
     * @returns {string} Error title
     */
    getErrorTitle(errorInfo) {
        const titles = {
            'critical': 'Critical Error',
            'error': 'Error',
            'warning': 'Warning'
        };
        
        return titles[errorInfo.severity] || 'Error';
    }

    /**
     * Show error notification
     * @param {string} message - Error message
     * @param {string} severity - Error severity
     * @param {string} errorId - Error ID
     */
    showErrorNotification(message, severity, errorId) {
        const notification = document.createElement('div');
        notification.className = `error-notification error-notification-${severity}`;
        notification.setAttribute('data-error-id', errorId);
        
        const colors = {
            critical: '#dc2626',
            error: '#ef4444',
            warning: '#f59e0b'
        };
        
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${colors[severity] || colors.error};
            color: white;
            padding: 16px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            z-index: 10000;
            max-width: 400px;
            font-size: 14px;
            line-height: 1.4;
            opacity: 0;
            transform: translateX(100%);
            transition: all 0.3s ease;
        `;
        
        notification.innerHTML = `
            <div class="notification-header">
                <span class="notification-icon">⚠️</span>
                <span class="notification-title">${this.getErrorTitle({ severity })}</span>
                <button class="notification-dismiss" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
            <div class="notification-message">${message}</div>
        `;
        
        document.body.appendChild(notification);
        
        // Animate in
        setTimeout(() => {
            notification.style.opacity = '1';
            notification.style.transform = 'translateX(0)';
        }, 100);
        
        // Auto-hide after 8 seconds
        setTimeout(() => {
            notification.style.opacity = '0';
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 8000);
    }

    /**
     * Show detailed error information
     * @param {string} errorId - Error ID
     */
    showErrorDetails(errorId) {
        const errorInfo = this.errorLog.find(error => error.id === errorId);
        
        if (errorInfo) {
            const details = `
Error Details:
- Type: ${errorInfo.type}
- Message: ${errorInfo.message}
- Severity: ${errorInfo.severity}
- Timestamp: ${errorInfo.timestamp}
- URL: ${errorInfo.url}
- User Agent: ${errorInfo.userAgent}
${errorInfo.stack ? `- Stack: ${errorInfo.stack}` : ''}
            `;
            
            console.log(details);
            alert(details);
        }
    }

    /**
     * Retry operation for specific error
     * @param {string} errorId - Error ID
     */
    retryOperation(errorId) {
        const errorInfo = this.errorLog.find(error => error.id === errorId);
        
        if (errorInfo) {
            console.log(`Retrying operation for error: ${errorId}`);
            // Here you would implement the actual retry logic
            // For now, just log the retry attempt
        }
    }

    /**
     * Send error to monitoring/analytics
     * @param {Object} errorInfo - Error information
     */
    sendToMonitoring(errorInfo) {
        // In a real application, you would send this to your error monitoring service
        // For now, just log that we would send it
        console.log('Would send error to monitoring service:', {
            id: errorInfo.id,
            type: errorInfo.type,
            severity: errorInfo.severity,
            message: errorInfo.message
        });
    }

    /**
     * Get error statistics
     * @returns {Object} Error statistics
     */
    getErrorStatistics() {
        const totalErrors = this.errorLog.length;
        const errorTypes = {};
        const severityCounts = { critical: 0, error: 0, warning: 0 };
        
        this.errorLog.forEach(error => {
            errorTypes[error.type] = (errorTypes[error.type] || 0) + 1;
            severityCounts[error.severity] = (severityCounts[error.severity] || 0) + 1;
        });
        
        return {
            totalErrors,
            errorTypes,
            severityCounts,
            recentErrors: this.errorLog.slice(-10) // Last 10 errors
        };
    }

    /**
     * Clear error log
     */
    clearErrorLog() {
        this.errorLog = [];
        this.errorCounts.clear();
        console.log('Error log cleared');
    }

    /**
     * Test the error handler
     * @returns {Object} Test results
     */
    test() {
        console.log('Testing ErrorHandler...');
        
        // Test different error types
        this.handleError('Test Error', 'This is a test error message', {
            type: 'test',
            context: 'testing'
        });
        
        this.handleError('Network Error', 'Failed to fetch data', {
            type: 'network',
            context: 'api-call'
        });
        
        this.handleError('Storage Error', 'localStorage quota exceeded', {
            type: 'storage',
            context: 'save-operation'
        });
        
        // Generate statistics
        const stats = this.getErrorStatistics();
        console.log('Error statistics:', stats);
        
        return {
            errorLogSize: this.errorLog.length,
            statistics: stats,
            testStatus: 'COMPLETED'
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ErrorHandler };
}
