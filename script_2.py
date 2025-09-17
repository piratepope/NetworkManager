# Create static files
static_files = {
    'static/css/style.css': '''/* Network Monitoring Dashboard Styles */

:root {
    --primary-color: #007bff;
    --success-color: #28a745;
    --danger-color: #dc3545;
    --warning-color: #ffc107;
    --info-color: #17a2b8;
    --dark-color: #343a40;
}

body {
    background-color: #f8f9fa;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.navbar-brand {
    font-weight: bold;
}

/* Card styles */
.card {
    border: none;
    border-radius: 10px;
    box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
    transition: box-shadow 0.15s ease-in-out;
}

.card:hover {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
}

/* Status badges */
.badge {
    font-size: 0.8em;
}

/* Statistics cards */
.card.bg-primary,
.card.bg-success,
.card.bg-danger,
.card.bg-warning {
    border: none;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

/* Table styles */
.table-responsive {
    border-radius: 8px;
}

.table th {
    border-top: none;
    font-weight: 600;
    color: var(--dark-color);
    background-color: #f8f9fa;
}

.table-striped > tbody > tr:nth-of-type(odd) > td {
    background-color: rgba(0, 0, 0, 0.02);
}

/* Button styles */
.btn {
    border-radius: 6px;
    font-weight: 500;
}

.btn-sm {
    font-size: 0.8rem;
}

/* Alert styles */
.alert {
    border: none;
    border-radius: 8px;
}

/* Form styles */
.form-control,
.form-select {
    border-radius: 6px;
    border: 1px solid #ced4da;
}

.form-control:focus,
.form-select:focus {
    border-color: var(--primary-color);
    box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
}

/* Status indicators */
.status-online {
    color: var(--success-color);
}

.status-offline {
    color: var(--danger-color);
}

.status-unknown {
    color: var(--warning-color);
}

/* Loading animation */
.fa-spin {
    animation: fa-spin 1s infinite linear;
}

@keyframes fa-spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* Responsive adjustments */
@media (max-width: 768px) {
    .table-responsive {
        font-size: 0.9rem;
    }
    
    .btn-sm {
        font-size: 0.75rem;
        padding: 0.25rem 0.5rem;
    }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
    body {
        background-color: #121212;
        color: #ffffff;
    }
    
    .card {
        background-color: #1e1e1e;
        color: #ffffff;
    }
    
    .table {
        color: #ffffff;
    }
    
    .table th {
        background-color: #2d2d2d;
        color: #ffffff;
    }
    
    .table-striped > tbody > tr:nth-of-type(odd) > td {
        background-color: rgba(255, 255, 255, 0.05);
    }
}

/* Severity-based row highlighting */
.table-danger {
    background-color: rgba(220, 53, 69, 0.1) !important;
}

.table-warning {
    background-color: rgba(255, 193, 7, 0.1) !important;
}

/* Custom utility classes */
.text-monospace {
    font-family: 'Courier New', Courier, monospace;
}

.cursor-pointer {
    cursor: pointer;
}

/* Animation for dynamic content */
.fade-in {
    animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}
''',

    'static/js/app.js': '''// Network Monitoring Dashboard JavaScript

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
    const ipRegex = /^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$/;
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
''',

    'README.md': '''# Network and Endpoint Event and Fault Monitoring

A comprehensive Flask-based web application for monitoring network devices and endpoints, tracking events, faults, and performance metrics with MySQL database backend.

## Features

### Core Monitoring Capabilities
- **Device Management**: Add, monitor, and manage network devices (routers, switches, servers, endpoints)
- **Real-time Monitoring**: Ping-based availability monitoring with configurable intervals
- **Event Tracking**: Comprehensive event logging with severity levels (Critical, Major, Minor, Warning, Info)
- **Fault Detection**: Automatic fault detection and recovery notifications
- **Performance Metrics**: System metrics collection (CPU, Memory, Disk usage)
- **Health Monitoring**: Built-in health check endpoint for system status

### Web Interface
- **Responsive Dashboard**: Real-time overview of network status and critical alerts
- **Device Management**: Easy device addition and configuration
- **Event Viewer**: Filterable event history with pagination
- **Status Indicators**: Visual status representation with color-coded badges
- **Mobile-Friendly**: Bootstrap-based responsive design

### API Endpoints
- REST API for device monitoring operations
- Event acknowledgment and management
- Metrics collection and retrieval
- Health check endpoint for external monitoring

## Technology Stack

- **Backend**: Flask 2.3.3, SQLAlchemy 3.0.5
- **Database**: MySQL with PyMySQL connector
- **Frontend**: Bootstrap 5.1.3, Font Awesome 6.0.0
- **Monitoring**: psutil for system metrics, subprocess for network tests
- **Database Migration**: Flask-Migrate for schema management

## Installation

### Prerequisites
- Python 3.8+
- MySQL 5.7+ or MariaDB 10.3+
- pip package manager

### Database Setup
1. Install MySQL and create database:
```sql
-- Run the provided database_setup.sql script
mysql -u root -p < database_setup.sql
```

2. Create database user:
```sql
CREATE USER 'network_monitor'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON network_monitoring.* TO 'network_monitor'@'localhost';
FLUSH PRIVILEGES;
```

### Application Setup
1. Clone or download the application files
2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
# Copy and edit the environment file
cp .env.example .env
# Edit .env with your database credentials and settings
```

4. Initialize the database:
```bash
# Run database migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

5. Start the application:
```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Background Monitoring
For continuous monitoring, run the background scheduler:
```bash
python monitor_scheduler.py
```

## Configuration

### Environment Variables
- `MYSQL_USER`: Database username (default: network_monitor)
- `MYSQL_PASSWORD`: Database password
- `MYSQL_HOST`: Database host (default: localhost)
- `MYSQL_PORT`: Database port (default: 3306)
- `MYSQL_DATABASE`: Database name (default: network_monitoring)
- `SECRET_KEY`: Flask secret key for sessions
- `MONITORING_INTERVAL`: Monitoring interval in seconds (default: 60)
- `PING_TIMEOUT`: Ping timeout in seconds (default: 5)

### Email Alerts (Optional)
Configure SMTP settings for email notifications:
- `SMTP_SERVER`: SMTP server address
- `SMTP_PORT`: SMTP port (default: 587)
- `SMTP_USERNAME`: SMTP username
- `SMTP_PASSWORD`: SMTP password
- `ALERT_EMAIL_FROM`: From email address
- `ALERT_EMAIL_TO`: Alert recipient email

## Usage

### Adding Devices
1. Navigate to the "Devices" section
2. Click "Add Device"
3. Fill in device information:
   - **Name**: Descriptive device name
   - **IP Address**: Valid IPv4 address
   - **Device Type**: Select from predefined types
   - **Location**: Physical location (optional)
   - **SNMP Community**: For advanced monitoring (optional)

### Monitoring Operations
- **Dashboard**: View real-time status and recent events
- **Manual Monitoring**: Click "Monitor All Devices" for immediate check
- **Individual Device**: Monitor specific devices from the devices page
- **Event Management**: Acknowledge events to track resolution progress

### API Usage

#### Monitor All Devices
```bash
curl -X POST http://localhost:5000/api/monitor/all
```

#### Monitor Specific Device
```bash
curl -X POST http://localhost:5000/api/monitor/1
```

#### Get Recent Metrics
```bash
curl http://localhost:5000/api/metrics/recent?hours=24
```

#### Health Check
```bash
curl http://localhost:5000/health
```

## Database Schema

### Tables
- **network_devices**: Device inventory and configuration
- **network_events**: Event log with severity and status tracking
- **network_metrics**: Performance metrics storage
- **alert_rules**: Configurable alerting thresholds

### Key Relationships
- Devices have many Events and Metrics
- Events track device-specific incidents
- Metrics store time-series performance data

## Monitoring Features

### Device Status Tracking
- **Online**: Device responding to ping
- **Offline**: Device not reachable
- **Unknown**: Status not yet determined

### Event Types
- **Fault**: Critical system failures
- **Warning**: Potential issues requiring attention
- **Info**: Informational messages and recoveries

### Severity Levels
- **Critical**: Immediate attention required
- **Major**: Significant impact on operations
- **Minor**: Limited impact
- **Warning**: Potential issues
- **Info**: Informational only

## Performance Considerations

### Database Optimization
- Indexed columns for fast queries
- Connection pooling enabled
- Configurable pool settings

### Monitoring Efficiency
- Parallel device monitoring
- Configurable monitoring intervals
- Timeout controls for network tests

### Web Interface
- Pagination for large datasets
- AJAX for dynamic updates
- Responsive design for mobile access

## Security Features

- Input validation and sanitization
- SQL injection prevention via SQLAlchemy ORM
- CSRF protection with Flask-WTF
- Secure session management
- Environment-based configuration

## Troubleshooting

### Common Issues
1. **Database Connection**: Verify MySQL credentials and connectivity
2. **Permission Errors**: Ensure proper database user privileges
3. **Network Monitoring**: Check firewall rules and ICMP permissions
4. **Missing Dependencies**: Install all requirements from requirements.txt

### Logs and Debugging
- Enable Flask debug mode for development
- Check application logs for error details
- Monitor database logs for connection issues
- Use health check endpoint to verify system status

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with proper testing
4. Submit pull request with detailed description

## License

This project is available under the MIT License. See LICENSE file for details.

## Support

For support and questions:
- Check the troubleshooting section
- Review application logs
- Test with health check endpoint
- Verify database connectivity and permissions
'''
}

# Create static files
for filename, content in static_files.items():
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created {filename}")

print("\nStatic files and documentation created successfully!")