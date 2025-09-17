// Network Monitoring Dashboard JavaScript

// Global variables
let refreshInterval = null;
let lastRefresh = new Date();

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    setupEventHandlers();
    startAutoRefresh();
});

function initializeDashboard() {
    console.log('Network Monitoring Dashboard initialized');
    updateLastRefreshTime();
}

function setupEventHandlers() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Add click handlers for status badges
    const statusBadges = document.querySelectorAll('.badge');
    statusBadges.forEach(badge => {
        badge.addEventListener('click', function() {
            showTooltip(this, 'Click to filter by this status');
        });
    });
}

// Auto-refresh functionality
function startAutoRefresh() {
    // Refresh every 5 minutes by default
    const refreshInterval = 5 * 60 * 1000; // 5 minutes in milliseconds

    setInterval(() => {
        if (document.visibilityState === 'visible') {
            refreshDashboard();
        }
    }, refreshInterval);
}

function refreshDashboard() {
    console.log('Refreshing dashboard data...');
    lastRefresh = new Date();
    updateLastRefreshTime();

    // Add visual indicator for refresh
    const refreshIndicator = document.createElement('div');
    refreshIndicator.className = 'alert alert-info alert-dismissible fade show position-fixed';
    refreshIndicator.style.cssText = 'top: 20px; right: 20px; z-index: 9999; width: auto;';
    refreshIndicator.innerHTML = `
        <i class="fas fa-sync fa-spin"></i> Refreshing data...
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(refreshIndicator);

    // Auto-remove refresh indicator after 2 seconds
    setTimeout(() => {
        if (refreshIndicator.parentNode) {
            refreshIndicator.remove();
        }
    }, 2000);
}

function updateLastRefreshTime() {
    const refreshElements = document.querySelectorAll('.last-refresh');
    refreshElements.forEach(element => {
        element.textContent = `Last updated: ${lastRefresh.toLocaleTimeString()}`;
    });
}

// Utility functions
function showTooltip(element, message) {
    const tooltip = new bootstrap.Tooltip(element, {
        title: message,
        trigger: 'manual'
    });
    tooltip.show();

    setTimeout(() => {
        tooltip.dispose();
    }, 2000);
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(notification);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// API helper functions
async function makeApiCall(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        showNotification(`API Error: ${error.message}`, 'danger');
        throw error;
    }
}

// Device monitoring functions
async function monitorSingleDevice(deviceId) {
    try {
        const result = await makeApiCall(`/api/monitor/${deviceId}`, {
            method: 'POST'
        });

        if (result.success) {
            showNotification('Device monitored successfully', 'success');
            return true;
        } else {
            showNotification('Failed to monitor device', 'warning');
            return false;
        }
    } catch (error) {
        return false;
    }
}

// Event management functions
async function acknowledgeEvent(eventId) {
    try {
        const result = await makeApiCall(`/api/events/${eventId}/acknowledge`, {
            method: 'POST'
        });

        if (result.success) {
            showNotification('Event acknowledged', 'success');
            // Update the UI to reflect the change
            const eventRow = document.querySelector(`[data-event-id="${eventId}"]`);
            if (eventRow) {
                const statusCell = eventRow.querySelector('.event-status');
                if (statusCell) {
                    statusCell.innerHTML = '<span class="badge bg-info"><i class="fas fa-eye"></i> Acknowledged</span>';
                }
            }
            return true;
        } else {
            showNotification('Failed to acknowledge event', 'warning');
            return false;
        }
    } catch (error) {
        return false;
    }
}

// Form validation
function validateIpAddress(ip) {
    const ipRegex = /^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/;
    return ipRegex.test(ip);
}

function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return false;

    let isValid = true;
    const errors = [];

    // Validate IP address fields
    const ipFields = form.querySelectorAll('input[name="ip_address"]');
    ipFields.forEach(field => {
        if (field.value && !validateIpAddress(field.value)) {
            isValid = false;
            errors.push(`Invalid IP address: ${field.value}`);
            field.classList.add('is-invalid');
        } else {
            field.classList.remove('is-invalid');
        }
    });

    // Show validation errors
    if (!isValid) {
        showNotification(errors.join('<br>'), 'danger');
    }

    return isValid;
}

// Real-time updates using Server-Sent Events (if implemented)
function setupEventStream() {
    if (typeof(EventSource) !== "undefined") {
        const eventSource = new EventSource('/api/events/stream');

        eventSource.onmessage = function(event) {
            const data = JSON.parse(event.data);
            handleRealtimeUpdate(data);
        };

        eventSource.onerror = function(event) {
            console.log('EventSource failed.');
            eventSource.close();
        };
    }
}

function handleRealtimeUpdate(data) {
    switch(data.type) {
        case 'device_status_change':
            updateDeviceStatus(data.device_id, data.status);
            break;
        case 'new_event':
            addNewEventToTable(data.event);
            break;
        case 'metric_update':
            updateMetricDisplay(data.metric);
            break;
    }
}

// Performance monitoring
function trackPagePerformance() {
    window.addEventListener('load', function() {
        const perfData = performance.getEntriesByType('navigation')[0];
        console.log(`Page load time: ${perfData.loadEventEnd - perfData.loadEventStart}ms`);
    });
}

// Initialize performance tracking
trackPagePerformance();

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl+R or F5 - Refresh data
    if ((event.ctrlKey && event.key === 'r') || event.key === 'F5') {
        event.preventDefault();
        refreshDashboard();
    }

    // Escape - Close modals/alerts
    if (event.key === 'Escape') {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            const bsAlert = bootstrap.Alert.getInstance(alert);
            if (bsAlert) bsAlert.close();
        });
    }
});

// Export functions for global use
window.NetworkMonitor = {
    refreshDashboard,
    monitorSingleDevice,
    acknowledgeEvent,
    validateForm,
    showNotification
};
