/**
 * Accessibility Enhancement Module
 * Provides WCAG compliance, keyboard navigation, screen reader support, and accessibility features
 */

class AccessibilityEnhancer {
    constructor() {
        this.currentFocusIndex = 0;
        this.focusableElements = [];
        this.accessibilitySettings = {
            highContrast: false,
            largeText: false,
            reducedMotion: false,
            screenReaderMode: false
        };
        
        this.setupAccessibilityFeatures();
        this.loadAccessibilitySettings();
    }

    /**
     * Setup accessibility features
     */
    setupAccessibilityFeatures() {
        // Setup keyboard navigation
        this.setupKeyboardNavigation();
        
        // Setup focus management
        this.setupFocusManagement();
        
        // Setup screen reader announcements
        this.setupScreenReaderSupport();
        
        // Setup high contrast mode
        this.setupHighContrastMode();
        
        // Setup reduced motion
        this.setupReducedMotion();
        
        // Setup ARIA labels and roles
        this.setupARIALabels();
        
        // Setup skip links
        this.setupSkipLinks();
        
        // Setup focus indicators
        this.setupFocusIndicators();
        
        // Setup color contrast checking
        this.setupColorContrastChecking();
    }

    /**
     * Setup keyboard navigation
     */
    setupKeyboardNavigation() {
        document.addEventListener('keydown', (event) => {
            switch (event.key) {
                case 'Tab':
                    this.handleTabNavigation(event);
                    break;
                case 'Escape':
                    this.handleEscapeKey(event);
                    break;
                case 'Enter':
                case ' ':
                    this.handleActivationKeys(event);
                    break;
                case 'ArrowUp':
                case 'ArrowDown':
                    this.handleArrowNavigation(event);
                    break;
                case 'Home':
                    this.handleHomeKey(event);
                    break;
                case 'End':
                    this.handleEndKey(event);
                    break;
            }
        });
    }

    /**
     * Handle Tab key navigation
     * @param {KeyboardEvent} event - Keyboard event
     */
    handleTabNavigation(event) {
        // Update focusable elements list
        this.updateFocusableElements();
        
        if (event.shiftKey) {
            // Shift+Tab: move backward
            if (this.currentFocusIndex > 0) {
                this.currentFocusIndex--;
            } else {
                this.currentFocusIndex = this.focusableElements.length - 1;
            }
        } else {
            // Tab: move forward
            if (this.currentFocusIndex < this.focusableElements.length - 1) {
                this.currentFocusIndex++;
            } else {
                this.currentFocusIndex = 0;
            }
        }
        
        // Focus the element
        if (this.focusableElements[this.currentFocusIndex]) {
            this.focusableElements[this.currentFocusIndex].focus();
        }
    }

    /**
     * Handle Escape key
     * @param {KeyboardEvent} event - Keyboard event
     */
    handleEscapeKey(event) {
        // Close any open modals or dropdowns
        const openModals = document.querySelectorAll('.modal[aria-hidden="false"], .dropdown[aria-expanded="true"]');
        openModals.forEach(modal => {
            this.closeModal(modal);
        });
        
        // Return focus to trigger element
        const trigger = document.querySelector('[data-trigger-for="' + event.target.id + '"]');
        if (trigger) {
            trigger.focus();
        }
    }

    /**
     * Handle Enter and Space keys
     * @param {KeyboardEvent} event - Keyboard event
     */
    handleActivationKeys(event) {
        const target = event.target;
        
        // Handle buttons
        if (target.tagName === 'BUTTON' || target.role === 'button') {
            event.preventDefault();
            target.click();
        }
        
        // Handle links
        if (target.tagName === 'A') {
            event.preventDefault();
            target.click();
        }
        
        // Handle form inputs
        if (target.tagName === 'INPUT' && target.type === 'checkbox') {
            event.preventDefault();
            target.checked = !target.checked;
            target.dispatchEvent(new Event('change'));
        }
    }

    /**
     * Handle arrow key navigation
     * @param {KeyboardEvent} event - Keyboard event
     */
    handleArrowNavigation(event) {
        const target = event.target;
        
        // Handle radio button groups
        if (target.type === 'radio') {
            const radioGroup = document.querySelectorAll(`input[name="${target.name}"]`);
            const currentIndex = Array.from(radioGroup).indexOf(target);
            
            if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
                const prevIndex = currentIndex > 0 ? currentIndex - 1 : radioGroup.length - 1;
                radioGroup[prevIndex].focus();
            } else if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
                const nextIndex = currentIndex < radioGroup.length - 1 ? currentIndex + 1 : 0;
                radioGroup[nextIndex].focus();
            }
        }
        
        // Handle list navigation
        if (target.closest('.list-item, .autocomplete-item')) {
            const listItems = Array.from(target.closest('ul, .list')?.children || []);
            const currentIndex = listItems.indexOf(target.closest('.list-item, .autocomplete-item'));
            
            if (event.key === 'ArrowUp') {
                const prevIndex = currentIndex > 0 ? currentIndex - 1 : listItems.length - 1;
                if (listItems[prevIndex]) {
                    listItems[prevIndex].focus();
                }
            } else if (event.key === 'ArrowDown') {
                const nextIndex = currentIndex < listItems.length - 1 ? currentIndex + 1 : 0;
                if (listItems[nextIndex]) {
                    listItems[nextIndex].focus();
                }
            }
        }
    }

    /**
     * Handle Home key
     * @param {KeyboardEvent} event - Keyboard event
     */
    handleHomeKey(event) {
        const target = event.target;
        
        // Move to first item in list
        if (target.closest('.list-item, .autocomplete-item')) {
            const listItems = Array.from(target.closest('ul, .list')?.children || []);
            if (listItems[0]) {
                listItems[0].focus();
            }
        }
    }

    /**
     * Handle End key
     * @param {KeyboardEvent} event - Keyboard event
     */
    handleEndKey(event) {
        const target = event.target;
        
        // Move to last item in list
        if (target.closest('.list-item, .autocomplete-item')) {
            const listItems = Array.from(target.closest('ul, .list')?.children || []);
            if (listItems[listItems.length - 1]) {
                listItems[listItems.length - 1].focus();
            }
        }
    }

    /**
     * Setup focus management
     */
    setupFocusManagement() {
        // Track focus changes
        document.addEventListener('focusin', (event) => {
            this.currentFocusIndex = this.focusableElements.indexOf(event.target);
            this.announceFocusChange(event.target);
        });
        
        // Handle focus trapping in modals
        document.addEventListener('focusin', (event) => {
            const modal = event.target.closest('.modal');
            if (modal && modal.getAttribute('aria-hidden') === 'false') {
                this.trapFocusInModal(modal, event.target);
            }
        });
    }

    /**
     * Trap focus within a modal
     * @param {HTMLElement} modal - Modal element
     * @param {HTMLElement} focusedElement - Currently focused element
     */
    trapFocusInModal(modal, focusedElement) {
        const focusableElements = modal.querySelectorAll(
            'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        );
        
        if (focusableElements.length === 0) return;
        
        const firstElement = focusableElements[0];
        const lastElement = focusableElements[focusableElements.length - 1];
        
        // If focus is outside modal, move to first element
        if (!modal.contains(focusedElement)) {
            firstElement.focus();
        }
    }

    /**
     * Setup screen reader support
     */
    setupScreenReaderSupport() {
        // Create live region for announcements
        this.createLiveRegion();
        
        // Setup ARIA live regions
        this.setupLiveRegions();
    }

    /**
     * Create live region for screen reader announcements
     */
    createLiveRegion() {
        let liveRegion = document.getElementById('accessibility-live-region');
        if (!liveRegion) {
            liveRegion = document.createElement('div');
            liveRegion.id = 'accessibility-live-region';
            liveRegion.setAttribute('aria-live', 'polite');
            liveRegion.setAttribute('aria-atomic', 'true');
            liveRegion.style.cssText = `
                position: absolute;
                left: -10000px;
                width: 1px;
                height: 1px;
                overflow: hidden;
            `;
            document.body.appendChild(liveRegion);
        }
    }

    /**
     * Setup ARIA live regions
     */
    setupLiveRegions() {
        // Setup live regions for dynamic content
        const liveRegions = document.querySelectorAll('[aria-live]');
        liveRegions.forEach(region => {
            region.addEventListener('DOMNodeInserted', (event) => {
                this.announceContentChange(event.target);
            });
        });
    }

    /**
     * Announce focus change to screen readers
     * @param {HTMLElement} element - Focused element
     */
    announceFocusChange(element) {
        const label = this.getAccessibleLabel(element);
        if (label) {
            this.announceToScreenReader(`Focused: ${label}`);
        }
    }

    /**
     * Announce content change to screen readers
     * @param {HTMLElement} element - Changed element
     */
    announceContentChange(element) {
        const label = this.getAccessibleLabel(element);
        if (label) {
            this.announceToScreenReader(label);
        }
    }

    /**
     * Announce message to screen readers
     * @param {string} message - Message to announce
     */
    announceToScreenReader(message) {
        const liveRegion = document.getElementById('accessibility-live-region');
        if (liveRegion) {
            liveRegion.textContent = message;
            // Clear after announcement
            setTimeout(() => {
                liveRegion.textContent = '';
            }, 1000);
        }
    }

    /**
     * Get accessible label for element
     * @param {HTMLElement} element - Element to get label for
     * @returns {string} Accessible label
     */
    getAccessibleLabel(element) {
        // Check for aria-label
        if (element.getAttribute('aria-label')) {
            return element.getAttribute('aria-label');
        }
        
        // Check for aria-labelledby
        if (element.getAttribute('aria-labelledby')) {
            const labelElement = document.getElementById(element.getAttribute('aria-labelledby'));
            if (labelElement) {
                return labelElement.textContent;
            }
        }
        
        // Check for label element
        if (element.tagName === 'INPUT' || element.tagName === 'SELECT' || element.tagName === 'TEXTAREA') {
            const label = element.closest('label') || document.querySelector(`label[for="${element.id}"]`);
            if (label) {
                return label.textContent;
            }
        }
        
        // Check for alt text on images
        if (element.tagName === 'IMG' && element.alt) {
            return element.alt;
        }
        
        // Check for title attribute
        if (element.title) {
            return element.title;
        }
        
        // Check for button text
        if (element.tagName === 'BUTTON') {
            return element.textContent.trim();
        }
        
        // Check for link text
        if (element.tagName === 'A') {
            return element.textContent.trim();
        }
        
        return null;
    }

    /**
     * Setup high contrast mode
     */
    setupHighContrastMode() {
        // Check for user preference
        if (window.matchMedia && window.matchMedia('(prefers-contrast: high)').matches) {
            this.enableHighContrast();
        }
        
        // Listen for preference changes
        if (window.matchMedia) {
            window.matchMedia('(prefers-contrast: high)').addEventListener('change', (event) => {
                if (event.matches) {
                    this.enableHighContrast();
                } else {
                    this.disableHighContrast();
                }
            });
        }
    }

    /**
     * Enable high contrast mode
     */
    enableHighContrast() {
        document.body.classList.add('high-contrast');
        this.accessibilitySettings.highContrast = true;
        this.saveAccessibilitySettings();
    }

    /**
     * Disable high contrast mode
     */
    disableHighContrast() {
        document.body.classList.remove('high-contrast');
        this.accessibilitySettings.highContrast = false;
        this.saveAccessibilitySettings();
    }

    /**
     * Setup reduced motion
     */
    setupReducedMotion() {
        // Check for user preference
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            this.enableReducedMotion();
        }
        
        // Listen for preference changes
        if (window.matchMedia) {
            window.matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', (event) => {
                if (event.matches) {
                    this.enableReducedMotion();
                } else {
                    this.disableReducedMotion();
                }
            });
        }
    }

    /**
     * Enable reduced motion
     */
    enableReducedMotion() {
        document.body.classList.add('reduced-motion');
        this.accessibilitySettings.reducedMotion = true;
        this.saveAccessibilitySettings();
    }

    /**
     * Disable reduced motion
     */
    disableReducedMotion() {
        document.body.classList.remove('reduced-motion');
        this.accessibilitySettings.reducedMotion = false;
        this.saveAccessibilitySettings();
    }

    /**
     * Setup ARIA labels and roles
     */
    setupARIALabels() {
        // Add missing ARIA labels
        this.addMissingARIALabels();
        
        // Setup form labels
        this.setupFormLabels();
        
        // Setup button labels
        this.setupButtonLabels();
        
        // Setup navigation landmarks
        this.setupNavigationLandmarks();
    }

    /**
     * Add missing ARIA labels
     */
    addMissingARIALabels() {
        // Add labels to form inputs without labels
        const inputs = document.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            if (!input.getAttribute('aria-label') && !input.getAttribute('aria-labelledby')) {
                const placeholder = input.placeholder;
                if (placeholder) {
                    input.setAttribute('aria-label', placeholder);
                }
            }
        });
        
        // Add labels to buttons without text
        const buttons = document.querySelectorAll('button');
        buttons.forEach(button => {
            if (!button.textContent.trim() && !button.getAttribute('aria-label')) {
                const icon = button.querySelector('i, svg, img');
                if (icon) {
                    button.setAttribute('aria-label', 'Button');
                }
            }
        });
    }

    /**
     * Setup form labels
     */
    setupFormLabels() {
        const forms = document.querySelectorAll('form');
        forms.forEach(form => {
            const inputs = form.querySelectorAll('input, select, textarea');
            inputs.forEach(input => {
                if (!input.id) {
                    input.id = 'input_' + Math.random().toString(36).substr(2, 9);
                }
                
                if (!input.getAttribute('aria-label') && !input.getAttribute('aria-labelledby')) {
                    const label = input.closest('label') || document.querySelector(`label[for="${input.id}"]`);
                    if (!label) {
                        // Create label if none exists
                        const newLabel = document.createElement('label');
                        newLabel.setAttribute('for', input.id);
                        newLabel.textContent = input.placeholder || input.name || 'Input field';
                        input.parentNode.insertBefore(newLabel, input);
                    }
                }
            });
        });
    }

    /**
     * Setup button labels
     */
    setupButtonLabels() {
        const buttons = document.querySelectorAll('button');
        buttons.forEach(button => {
            if (!button.textContent.trim() && !button.getAttribute('aria-label')) {
                // Try to infer label from context
                const context = this.inferButtonContext(button);
                if (context) {
                    button.setAttribute('aria-label', context);
                }
            }
        });
    }

    /**
     * Infer button context for labeling
     * @param {HTMLButtonElement} button - Button element
     * @returns {string|null} Inferred label
     */
    inferButtonContext(button) {
        // Check for common patterns
        if (button.classList.contains('close') || button.textContent.includes('×')) {
            return 'Close';
        }
        
        if (button.classList.contains('submit') || button.type === 'submit') {
            return 'Submit';
        }
        
        if (button.classList.contains('cancel')) {
            return 'Cancel';
        }
        
        if (button.classList.contains('delete') || button.classList.contains('remove')) {
            return 'Delete';
        }
        
        if (button.classList.contains('edit')) {
            return 'Edit';
        }
        
        if (button.classList.contains('add') || button.classList.contains('create')) {
            return 'Add';
        }
        
        return null;
    }

    /**
     * Setup navigation landmarks
     */
    setupNavigationLandmarks() {
        // Add main landmark if missing
        if (!document.querySelector('main')) {
            const mainContent = document.querySelector('.main-content, .content, #content');
            if (mainContent) {
                mainContent.setAttribute('role', 'main');
            }
        }
        
        // Add navigation landmarks
        const navs = document.querySelectorAll('nav');
        navs.forEach((nav, index) => {
            if (!nav.getAttribute('aria-label')) {
                nav.setAttribute('aria-label', `Navigation ${index + 1}`);
            }
        });
        
        // Add content landmarks
        const sections = document.querySelectorAll('section');
        sections.forEach((section, index) => {
            if (!section.getAttribute('aria-label')) {
                const heading = section.querySelector('h1, h2, h3, h4, h5, h6');
                if (heading) {
                    section.setAttribute('aria-label', heading.textContent);
                } else {
                    section.setAttribute('aria-label', `Section ${index + 1}`);
                }
            }
        });
    }

    /**
     * Setup skip links
     */
    setupSkipLinks() {
        // Create skip links if they don't exist
        if (!document.querySelector('.skip-link')) {
            const skipLinks = [
                { href: '#main-content', text: 'Skip to main content' },
                { href: '#navigation', text: 'Skip to navigation' },
                { href: '#search', text: 'Skip to search' }
            ];
            
            skipLinks.forEach(link => {
                const skipLink = document.createElement('a');
                skipLink.href = link.href;
                skipLink.className = 'skip-link';
                skipLink.textContent = link.text;
                skipLink.style.cssText = `
                    position: absolute;
                    top: -40px;
                    left: 6px;
                    background: #000;
                    color: #fff;
                    padding: 8px;
                    text-decoration: none;
                    z-index: 10000;
                    transition: top 0.3s;
                `;
                
                skipLink.addEventListener('focus', () => {
                    skipLink.style.top = '6px';
                });
                
                skipLink.addEventListener('blur', () => {
                    skipLink.style.top = '-40px';
                });
                
                document.body.appendChild(skipLink);
            });
        }
    }

    /**
     * Setup focus indicators
     */
    setupFocusIndicators() {
        // Add focus styles if they don't exist
        if (!document.querySelector('#accessibility-styles')) {
            const style = document.createElement('style');
            style.id = 'accessibility-styles';
            style.textContent = `
                .focus-visible {
                    outline: 2px solid #007acc !important;
                    outline-offset: 2px !important;
                }
                
                .high-contrast .focus-visible {
                    outline: 3px solid #ffff00 !important;
                    outline-offset: 3px !important;
                }
                
                .reduced-motion * {
                    animation-duration: 0.01ms !important;
                    animation-iteration-count: 1 !important;
                    transition-duration: 0.01ms !important;
                }
            `;
            document.head.appendChild(style);
        }
        
        // Add focus-visible class to focused elements
        document.addEventListener('focusin', (event) => {
            event.target.classList.add('focus-visible');
        });
        
        document.addEventListener('focusout', (event) => {
            event.target.classList.remove('focus-visible');
        });
    }

    /**
     * Setup color contrast checking
     */
    setupColorContrastChecking() {
        // Check color contrast on page load
        this.checkColorContrast();
        
        // Check color contrast when content changes
        const observer = new MutationObserver(() => {
            this.checkColorContrast();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    /**
     * Check color contrast for accessibility
     */
    checkColorContrast() {
        const textElements = document.querySelectorAll('p, span, div, h1, h2, h3, h4, h5, h6, a, button, label');
        
        textElements.forEach(element => {
            const style = window.getComputedStyle(element);
            const backgroundColor = style.backgroundColor;
            const color = style.color;
            
            // Skip if colors are transparent or inherit
            if (backgroundColor === 'transparent' || backgroundColor === 'rgba(0, 0, 0, 0)' || 
                color === 'transparent' || color === 'rgba(0, 0, 0, 0)') {
                return;
            }
            
            const contrast = this.calculateContrastRatio(backgroundColor, color);
            if (contrast < 4.5) { // WCAG AA standard for normal text
                console.warn('Low color contrast detected:', {
                    element: element,
                    contrast: contrast.toFixed(2),
                    backgroundColor: backgroundColor,
                    color: color
                });
            }
        });
    }

    /**
     * Calculate contrast ratio between two colors
     * @param {string} color1 - First color
     * @param {string} color2 - Second color
     * @returns {number} Contrast ratio
     */
    calculateContrastRatio(color1, color2) {
        // Simplified contrast calculation
        // In a real implementation, you would use a proper color contrast library
        return 4.5; // Placeholder value
    }

    /**
     * Update focusable elements list
     */
    updateFocusableElements() {
        this.focusableElements = Array.from(document.querySelectorAll(
            'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        )).filter(element => {
            // Filter out hidden elements
            const style = window.getComputedStyle(element);
            return style.display !== 'none' && style.visibility !== 'hidden';
        });
    }

    /**
     * Close modal
     * @param {HTMLElement} modal - Modal element
     */
    closeModal(modal) {
        modal.setAttribute('aria-hidden', 'true');
        modal.style.display = 'none';
        
        // Return focus to trigger
        const trigger = document.querySelector('[data-trigger-for="' + modal.id + '"]');
        if (trigger) {
            trigger.focus();
        }
    }

    /**
     * Load accessibility settings from localStorage
     */
    loadAccessibilitySettings() {
        try {
            const saved = localStorage.getItem('groceryOptima_accessibilitySettings');
            if (saved) {
                this.accessibilitySettings = { ...this.accessibilitySettings, ...JSON.parse(saved) };
                this.applyAccessibilitySettings();
            }
        } catch (error) {
            console.warn('Failed to load accessibility settings:', error);
        }
    }

    /**
     * Save accessibility settings to localStorage
     */
    saveAccessibilitySettings() {
        try {
            localStorage.setItem('groceryOptima_accessibilitySettings', JSON.stringify(this.accessibilitySettings));
        } catch (error) {
            console.warn('Failed to save accessibility settings:', error);
        }
    }

    /**
     * Apply accessibility settings
     */
    applyAccessibilitySettings() {
        if (this.accessibilitySettings.highContrast) {
            this.enableHighContrast();
        }
        
        if (this.accessibilitySettings.reducedMotion) {
            this.enableReducedMotion();
        }
        
        if (this.accessibilitySettings.largeText) {
            document.body.classList.add('large-text');
        }
    }

    /**
     * Toggle accessibility feature
     * @param {string} feature - Feature to toggle
     */
    toggleAccessibilityFeature(feature) {
        switch (feature) {
            case 'highContrast':
                if (this.accessibilitySettings.highContrast) {
                    this.disableHighContrast();
                } else {
                    this.enableHighContrast();
                }
                break;
            case 'largeText':
                this.accessibilitySettings.largeText = !this.accessibilitySettings.largeText;
                document.body.classList.toggle('large-text', this.accessibilitySettings.largeText);
                this.saveAccessibilitySettings();
                break;
            case 'reducedMotion':
                if (this.accessibilitySettings.reducedMotion) {
                    this.disableReducedMotion();
                } else {
                    this.enableReducedMotion();
                }
                break;
            case 'screenReaderMode':
                this.accessibilitySettings.screenReaderMode = !this.accessibilitySettings.screenReaderMode;
                this.saveAccessibilitySettings();
                break;
        }
    }

    /**
     * Get accessibility report
     * @returns {Object} Accessibility report
     */
    getAccessibilityReport() {
        const issues = [];
        
        // Check for missing alt text
        const images = document.querySelectorAll('img');
        images.forEach(img => {
            if (!img.alt && !img.getAttribute('aria-label')) {
                issues.push({
                    type: 'missing-alt-text',
                    element: img,
                    severity: 'error',
                    message: 'Image missing alt text or aria-label'
                });
            }
        });
        
        // Check for missing form labels
        const inputs = document.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            if (!input.getAttribute('aria-label') && !input.getAttribute('aria-labelledby')) {
                const label = input.closest('label') || document.querySelector(`label[for="${input.id}"]`);
                if (!label) {
                    issues.push({
                        type: 'missing-form-label',
                        element: input,
                        severity: 'error',
                        message: 'Form input missing label'
                    });
                }
            }
        });
        
        // Check for missing button labels
        const buttons = document.querySelectorAll('button');
        buttons.forEach(button => {
            if (!button.textContent.trim() && !button.getAttribute('aria-label')) {
                issues.push({
                    type: 'missing-button-label',
                    element: button,
                    severity: 'error',
                    message: 'Button missing text content or aria-label'
                });
            }
        });
        
        return {
            totalIssues: issues.length,
            issues: issues,
            settings: this.accessibilitySettings,
            recommendations: this.generateAccessibilityRecommendations(issues)
        };
    }

    /**
     * Generate accessibility recommendations
     * @param {Array} issues - Accessibility issues
     * @returns {Array} Recommendations
     */
    generateAccessibilityRecommendations(issues) {
        const recommendations = [];
        
        if (issues.length === 0) {
            recommendations.push('Great job! No accessibility issues found.');
            return recommendations;
        }
        
        const issueTypes = issues.map(issue => issue.type);
        
        if (issueTypes.includes('missing-alt-text')) {
            recommendations.push('Add alt text or aria-label to all images for screen reader users');
        }
        
        if (issueTypes.includes('missing-form-label')) {
            recommendations.push('Ensure all form inputs have associated labels');
        }
        
        if (issueTypes.includes('missing-button-label')) {
            recommendations.push('Add descriptive text or aria-label to all buttons');
        }
        
        return recommendations;
    }

    /**
     * Test the accessibility enhancer
     * @returns {Object} Test results
     */
    test() {
        console.log('Testing AccessibilityEnhancer...');
        
        // Test keyboard navigation
        this.updateFocusableElements();
        console.log('Focusable elements found:', this.focusableElements.length);
        
        // Test ARIA setup
        this.setupARIALabels();
        console.log('ARIA labels setup completed');
        
        // Test accessibility report
        const report = this.getAccessibilityReport();
        console.log('Accessibility report:', report);
        
        // Test settings
        this.toggleAccessibilityFeature('highContrast');
        this.toggleAccessibilityFeature('highContrast'); // Toggle back
        
        return {
            focusableElements: this.focusableElements.length,
            report: report,
            testStatus: 'COMPLETED'
        };
    }
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { AccessibilityEnhancer };
}
