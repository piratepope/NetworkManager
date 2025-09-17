# Create templates directory and HTML files
import os

# Create templates directory
os.makedirs('templates', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

templates = {
    'templates/base.html': '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Network Monitoring{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <link href="{{ url_for('static', filename='css/style.css') }}" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('dashboard') }}">
                <i class="fas fa-network-wired"></i> Network Monitor
            </a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link" href="{{ url_for('dashboard') }}">
                            <i class="fas fa-tachometer-alt"></i> Dashboard
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="{{ url_for('devices') }}">
                            <i class="fas fa-server"></i> Devices
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="{{ url_for('events') }}">
                            <i class="fas fa-exclamation-triangle"></i> Events
                        </a>
                    </li>
                </ul>
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="{{ url_for('health_check') }}" target="_blank">
                            <i class="fas fa-heartbeat"></i> Health
                        </a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <main class="container mt-4">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ 'danger' if category == 'error' else 'success' }} alert-dismissible fade show" role="alert">
                        {{ message }}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        {% block content %}{% endblock %}
    </main>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="{{ url_for('static', filename='js/app.js') }}"></script>
    {% block scripts %}{% endblock %}
</body>
</html>
''',

    'templates/dashboard.html': '''{% extends "base.html" %}

{% block title %}Dashboard - Network Monitoring{% endblock %}

{% block content %}
<div class="row mb-4">
    <div class="col-12">
        <h1><i class="fas fa-tachometer-alt"></i> Network Monitoring Dashboard</h1>
    </div>
</div>

<!-- Statistics Cards -->
<div class="row mb-4">
    <div class="col-md-3">
        <div class="card bg-primary text-white">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h5 class="card-title">Total Devices</h5>
                        <h2>{{ total_devices }}</h2>
                    </div>
                    <div class="align-self-center">
                        <i class="fas fa-server fa-2x"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card bg-success text-white">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h5 class="card-title">Online</h5>
                        <h2>{{ online_devices }}</h2>
                    </div>
                    <div class="align-self-center">
                        <i class="fas fa-check-circle fa-2x"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card bg-danger text-white">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h5 class="card-title">Offline</h5>
                        <h2>{{ offline_devices }}</h2>
                    </div>
                    <div class="align-self-center">
                        <i class="fas fa-times-circle fa-2x"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card bg-warning text-white">
            <div class="card-body">
                <div class="d-flex justify-content-between">
                    <div>
                        <h5 class="card-title">Critical Alerts</h5>
                        <h2>{{ critical_alerts }}</h2>
                    </div>
                    <div class="align-self-center">
                        <i class="fas fa-exclamation-triangle fa-2x"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- Actions -->
<div class="row mb-4">
    <div class="col-12">
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">Quick Actions</h5>
                <button class="btn btn-primary" onclick="monitorAll()">
                    <i class="fas fa-sync"></i> Monitor All Devices
                </button>
                <a href="{{ url_for('add_device') }}" class="btn btn-success">
                    <i class="fas fa-plus"></i> Add Device
                </a>
                <a href="{{ url_for('events') }}" class="btn btn-info">
                    <i class="fas fa-list"></i> View All Events
                </a>
            </div>
        </div>
    </div>
</div>

<!-- Recent Events -->
<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-header d-flex justify-content-between align-items-center">
                <h5 class="mb-0">Recent Events</h5>
                <a href="{{ url_for('events') }}" class="btn btn-sm btn-outline-primary">View All</a>
            </div>
            <div class="card-body">
                {% if recent_events %}
                    <div class="table-responsive">
                        <table class="table table-striped">
                            <thead>
                                <tr>
                                    <th>Time</th>
                                    <th>Device</th>
                                    <th>Severity</th>
                                    <th>Message</th>
                                    <th>Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for event in recent_events %}
                                <tr>
                                    <td>{{ event.timestamp.strftime('%Y-%m-%d %H:%M') }}</td>
                                    <td>{{ event.device.name }}</td>
                                    <td>
                                        <span class="badge bg-{{ 'danger' if event.severity == 'critical' else 'warning' if event.severity == 'warning' else 'info' }}">
                                            {{ event.severity.title() }}
                                        </span>
                                    </td>
                                    <td>{{ event.message }}</td>
                                    <td>
                                        {% if event.resolved %}
                                            <span class="badge bg-success">Resolved</span>
                                        {% elif event.acknowledged %}
                                            <span class="badge bg-info">Acknowledged</span>
                                        {% else %}
                                            <span class="badge bg-secondary">Open</span>
                                        {% endif %}
                                    </td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                {% else %}
                    <p class="text-muted">No recent events found.</p>
                {% endif %}
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
async function monitorAll() {
    const button = event.target;
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Monitoring...';
    button.disabled = true;
    
    try {
        const response = await fetch('/api/monitor/all', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            alert('Monitoring completed successfully!');
            location.reload();
        } else {
            alert('Error during monitoring: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        alert('Error during monitoring: ' + error.message);
    } finally {
        button.innerHTML = originalText;
        button.disabled = false;
    }
}
</script>
{% endblock %}
''',

    'templates/devices.html': '''{% extends "base.html" %}

{% block title %}Devices - Network Monitoring{% endblock %}

{% block content %}
<div class="row mb-4">
    <div class="col-12 d-flex justify-content-between align-items-center">
        <h1><i class="fas fa-server"></i> Network Devices</h1>
        <a href="{{ url_for('add_device') }}" class="btn btn-success">
            <i class="fas fa-plus"></i> Add Device
        </a>
    </div>
</div>

<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-body">
                {% if devices %}
                    <div class="table-responsive">
                        <table class="table table-striped">
                            <thead>
                                <tr>
                                    <th>Name</th>
                                    <th>IP Address</th>
                                    <th>Type</th>
                                    <th>Location</th>
                                    <th>Status</th>
                                    <th>Last Seen</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for device in devices %}
                                <tr>
                                    <td>
                                        <strong>{{ device.name }}</strong>
                                    </td>
                                    <td>
                                        <code>{{ device.ip_address }}</code>
                                    </td>
                                    <td>
                                        <span class="badge bg-secondary">{{ device.device_type.title() }}</span>
                                    </td>
                                    <td>{{ device.location or '-' }}</td>
                                    <td>
                                        {% if device.status == 'online' %}
                                            <span class="badge bg-success">
                                                <i class="fas fa-check-circle"></i> Online
                                            </span>
                                        {% elif device.status == 'offline' %}
                                            <span class="badge bg-danger">
                                                <i class="fas fa-times-circle"></i> Offline
                                            </span>
                                        {% else %}
                                            <span class="badge bg-warning">
                                                <i class="fas fa-question-circle"></i> Unknown
                                            </span>
                                        {% endif %}
                                    </td>
                                    <td>
                                        {% if device.last_seen %}
                                            {{ device.last_seen.strftime('%Y-%m-%d %H:%M') }}
                                        {% else %}
                                            Never
                                        {% endif %}
                                    </td>
                                    <td>
                                        <button class="btn btn-sm btn-primary" onclick="monitorDevice({{ device.id }})">
                                            <i class="fas fa-sync"></i> Monitor
                                        </button>
                                        <button class="btn btn-sm btn-info" onclick="showDeviceInfo({{ device.id }})">
                                            <i class="fas fa-info-circle"></i> Info
                                        </button>
                                    </td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                {% else %}
                    <div class="text-center py-5">
                        <i class="fas fa-server fa-3x text-muted mb-3"></i>
                        <h4 class="text-muted">No devices found</h4>
                        <p class="text-muted">Add your first network device to start monitoring.</p>
                        <a href="{{ url_for('add_device') }}" class="btn btn-success">
                            <i class="fas fa-plus"></i> Add Device
                        </a>
                    </div>
                {% endif %}
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
async function monitorDevice(deviceId) {
    const button = event.target;
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    button.disabled = true;
    
    try {
        const response = await fetch(`/api/monitor/${deviceId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            location.reload();
        } else {
            alert('Error monitoring device');
        }
    } catch (error) {
        alert('Error monitoring device: ' + error.message);
    } finally {
        button.innerHTML = originalText;
        button.disabled = false;
    }
}

function showDeviceInfo(deviceId) {
    // Placeholder for device info modal
    alert('Device info functionality - to be implemented');
}
</script>
{% endblock %}
''',

    'templates/add_device.html': '''{% extends "base.html" %}

{% block title %}Add Device - Network Monitoring{% endblock %}

{% block content %}
<div class="row mb-4">
    <div class="col-12">
        <h1><i class="fas fa-plus"></i> Add Network Device</h1>
    </div>
</div>

<div class="row">
    <div class="col-md-8">
        <div class="card">
            <div class="card-body">
                <form method="POST">
                    <div class="mb-3">
                        <label for="name" class="form-label">Device Name *</label>
                        <input type="text" class="form-control" id="name" name="name" required>
                        <div class="form-text">Enter a descriptive name for the device</div>
                    </div>
                    
                    <div class="mb-3">
                        <label for="ip_address" class="form-label">IP Address *</label>
                        <input type="text" class="form-control" id="ip_address" name="ip_address" 
                               pattern="^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$" 
                               required>
                        <div class="form-text">Enter the IP address (e.g., 192.168.1.1)</div>
                    </div>
                    
                    <div class="mb-3">
                        <label for="device_type" class="form-label">Device Type *</label>
                        <select class="form-select" id="device_type" name="device_type" required>
                            <option value="">Select device type...</option>
                            <option value="router">Router</option>
                            <option value="switch">Switch</option>
                            <option value="firewall">Firewall</option>
                            <option value="server">Server</option>
                            <option value="endpoint">Endpoint</option>
                            <option value="printer">Printer</option>
                            <option value="access_point">Access Point</option>
                            <option value="other">Other</option>
                        </select>
                    </div>
                    
                    <div class="mb-3">
                        <label for="location" class="form-label">Location</label>
                        <input type="text" class="form-control" id="location" name="location">
                        <div class="form-text">Physical location of the device (optional)</div>
                    </div>
                    
                    <div class="mb-3">
                        <label for="snmp_community" class="form-label">SNMP Community</label>
                        <input type="text" class="form-control" id="snmp_community" name="snmp_community" value="public">
                        <div class="form-text">SNMP community string for advanced monitoring (optional)</div>
                    </div>
                    
                    <div class="d-flex justify-content-between">
                        <a href="{{ url_for('devices') }}" class="btn btn-secondary">
                            <i class="fas fa-times"></i> Cancel
                        </a>
                        <button type="submit" class="btn btn-success">
                            <i class="fas fa-save"></i> Add Device
                        </button>
                    </div>
                </form>
            </div>
        </div>
    </div>
    
    <div class="col-md-4">
        <div class="card">
            <div class="card-header">
                <h5><i class="fas fa-info-circle"></i> Device Types</h5>
            </div>
            <div class="card-body">
                <ul class="list-unstyled">
                    <li><strong>Router:</strong> Network routing devices</li>
                    <li><strong>Switch:</strong> Network switching devices</li>
                    <li><strong>Firewall:</strong> Security appliances</li>
                    <li><strong>Server:</strong> Server systems</li>
                    <li><strong>Endpoint:</strong> End-user devices</li>
                    <li><strong>Printer:</strong> Network printers</li>
                    <li><strong>Access Point:</strong> WiFi access points</li>
                    <li><strong>Other:</strong> Other network devices</li>
                </ul>
            </div>
        </div>
        
        <div class="card mt-3">
            <div class="card-header">
                <h5><i class="fas fa-lightbulb"></i> Tips</h5>
            </div>
            <div class="card-body">
                <ul class="small">
                    <li>Use descriptive names to easily identify devices</li>
                    <li>Ensure the IP address is reachable from this server</li>
                    <li>SNMP community is used for advanced metrics collection</li>
                    <li>Location helps with physical troubleshooting</li>
                </ul>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'templates/events.html': '''{% extends "base.html" %}

{% block title %}Events - Network Monitoring{% endblock %}

{% block content %}
<div class="row mb-4">
    <div class="col-12">
        <h1><i class="fas fa-exclamation-triangle"></i> Network Events</h1>
    </div>
</div>

<!-- Filters -->
<div class="row mb-4">
    <div class="col-12">
        <div class="card">
            <div class="card-body">
                <form method="GET" class="row g-3">
                    <div class="col-md-4">
                        <label for="severity" class="form-label">Severity</label>
                        <select class="form-select" id="severity" name="severity">
                            <option value="">All Severities</option>
                            <option value="critical" {{ 'selected' if request.args.get('severity') == 'critical' }}>Critical</option>
                            <option value="major" {{ 'selected' if request.args.get('severity') == 'major' }}>Major</option>
                            <option value="minor" {{ 'selected' if request.args.get('severity') == 'minor' }}>Minor</option>
                            <option value="warning" {{ 'selected' if request.args.get('severity') == 'warning' }}>Warning</option>
                            <option value="info" {{ 'selected' if request.args.get('severity') == 'info' }}>Info</option>
                        </select>
                    </div>
                    <div class="col-md-4">
                        <label for="resolved" class="form-label">Status</label>
                        <select class="form-select" id="resolved" name="resolved">
                            <option value="">All Events</option>
                            <option value="false" {{ 'selected' if request.args.get('resolved') == 'false' }}>Open</option>
                            <option value="true" {{ 'selected' if request.args.get('resolved') == 'true' }}>Resolved</option>
                        </select>
                    </div>
                    <div class="col-md-4 d-flex align-items-end">
                        <button type="submit" class="btn btn-primary">
                            <i class="fas fa-filter"></i> Filter
                        </button>
                        <a href="{{ url_for('events') }}" class="btn btn-secondary ms-2">
                            <i class="fas fa-times"></i> Clear
                        </a>
                    </div>
                </form>
            </div>
        </div>
    </div>
</div>

<!-- Events Table -->
<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-body">
                {% if events.items %}
                    <div class="table-responsive">
                        <table class="table table-striped">
                            <thead>
                                <tr>
                                    <th>Time</th>
                                    <th>Device</th>
                                    <th>Type</th>
                                    <th>Severity</th>
                                    <th>Message</th>
                                    <th>Source</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for event in events.items %}
                                <tr class="{{ 'table-danger' if event.severity == 'critical' else 'table-warning' if event.severity == 'warning' else '' }}">
                                    <td>{{ event.timestamp.strftime('%Y-%m-%d %H:%M:%S') }}</td>
                                    <td>
                                        <strong>{{ event.device.name }}</strong><br>
                                        <small class="text-muted">{{ event.device.ip_address }}</small>
                                    </td>
                                    <td>
                                        <span class="badge bg-{{ 'danger' if event.event_type == 'fault' else 'warning' if event.event_type == 'warning' else 'info' }}">
                                            {{ event.event_type.title() }}
                                        </span>
                                    </td>
                                    <td>
                                        <span class="badge bg-{{ 'danger' if event.severity == 'critical' else 'warning' if event.severity in ['major', 'warning'] else 'info' }}">
                                            {{ event.severity.title() }}
                                        </span>
                                    </td>
                                    <td>{{ event.message }}</td>
                                    <td>
                                        <small class="text-muted">{{ event.source or '-' }}</small>
                                    </td>
                                    <td>
                                        {% if event.resolved %}
                                            <span class="badge bg-success">
                                                <i class="fas fa-check"></i> Resolved
                                            </span>
                                            {% if event.resolved_at %}
                                                <br><small class="text-muted">{{ event.resolved_at.strftime('%m/%d %H:%M') }}</small>
                                            {% endif %}
                                        {% elif event.acknowledged %}
                                            <span class="badge bg-info">
                                                <i class="fas fa-eye"></i> Acknowledged
                                            </span>
                                        {% else %}
                                            <span class="badge bg-secondary">
                                                <i class="fas fa-exclamation"></i> Open
                                            </span>
                                        {% endif %}
                                    </td>
                                    <td>
                                        {% if not event.acknowledged and not event.resolved %}
                                            <button class="btn btn-sm btn-outline-info" onclick="acknowledgeEvent({{ event.id }})">
                                                <i class="fas fa-eye"></i> Ack
                                            </button>
                                        {% endif %}
                                    </td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                    
                    <!-- Pagination -->
                    {% if events.pages > 1 %}
                        <nav aria-label="Events pagination">
                            <ul class="pagination justify-content-center">
                                {% if events.has_prev %}
                                    <li class="page-item">
                                        <a class="page-link" href="{{ url_for('events', page=events.prev_num, **request.args) }}">Previous</a>
                                    </li>
                                {% endif %}
                                
                                {% for page_num in events.iter_pages() %}
                                    {% if page_num %}
                                        {% if page_num != events.page %}
                                            <li class="page-item">
                                                <a class="page-link" href="{{ url_for('events', page=page_num, **request.args) }}">{{ page_num }}</a>
                                            </li>
                                        {% else %}
                                            <li class="page-item active">
                                                <span class="page-link">{{ page_num }}</span>
                                            </li>
                                        {% endif %}
                                    {% else %}
                                        <li class="page-item disabled">
                                            <span class="page-link">...</span>
                                        </li>
                                    {% endif %}
                                {% endfor %}
                                
                                {% if events.has_next %}
                                    <li class="page-item">
                                        <a class="page-link" href="{{ url_for('events', page=events.next_num, **request.args) }}">Next</a>
                                    </li>
                                {% endif %}
                            </ul>
                        </nav>
                    {% endif %}
                {% else %}
                    <div class="text-center py-5">
                        <i class="fas fa-exclamation-triangle fa-3x text-muted mb-3"></i>
                        <h4 class="text-muted">No events found</h4>
                        <p class="text-muted">No events match your current filters.</p>
                    </div>
                {% endif %}
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
async function acknowledgeEvent(eventId) {
    const button = event.target;
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    button.disabled = true;
    
    try {
        const response = await fetch(`/api/events/${eventId}/acknowledge`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            location.reload();
        } else {
            alert('Error acknowledging event: ' + (result.message || 'Unknown error'));
        }
    } catch (error) {
        alert('Error acknowledging event: ' + error.message);
    } finally {
        button.innerHTML = originalText;
        button.disabled = false;
    }
}
</script>
{% endblock %}
'''
}

# Create template files
for filename, content in templates.items():
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created {filename}")

print("\nTemplate files created successfully!")