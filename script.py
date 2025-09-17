# Create the Flask MySQL Network and Endpoint Monitoring Application
import os

# Create project directory structure
project_files = {
    'app.py': '''from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime, timedelta
import json
import socket
import subprocess
import platform
from sqlalchemy import func
import requests
import psutil

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://username:password@localhost/network_monitoring'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Database Models
class NetworkDevice(db.Model):
    __tablename__ = 'network_devices'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    ip_address = db.Column(db.String(45), unique=True, nullable=False)
    device_type = db.Column(db.String(50), nullable=False)  # router, switch, server, endpoint
    location = db.Column(db.String(100))
    snmp_community = db.Column(db.String(50), default='public')
    status = db.Column(db.String(20), default='unknown')
    last_seen = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    events = db.relationship('NetworkEvent', backref='device', lazy=True)
    metrics = db.relationship('NetworkMetric', backref='device', lazy=True)

class NetworkEvent(db.Model):
    __tablename__ = 'network_events'
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('network_devices.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # fault, warning, info
    severity = db.Column(db.String(20), nullable=False)  # critical, major, minor, warning, info
    message = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(50))  # ping, snmp, custom
    acknowledged = db.Column(db.Boolean, default=False)
    resolved = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)

class NetworkMetric(db.Model):
    __tablename__ = 'network_metrics'
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey('network_devices.id'), nullable=False)
    metric_name = db.Column(db.String(50), nullable=False)  # cpu_usage, memory_usage, bandwidth_in, bandwidth_out
    metric_value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20))  # %, MB, Mbps
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class AlertRule(db.Model):
    __tablename__ = 'alert_rules'
    id = db.Column(db.Integer, primary_key=True)
    rule_name = db.Column(db.String(100), nullable=False)
    metric_name = db.Column(db.String(50), nullable=False)
    threshold_value = db.Column(db.Float, nullable=False)
    comparison_operator = db.Column(db.String(10), nullable=False)  # >, <, >=, <=, ==
    severity = db.Column(db.String(20), default='warning')
    enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Monitoring Functions
def ping_device(ip_address):
    """Ping a device to check if it's reachable"""
    param = '-n' if platform.system().lower()=='windows' else '-c'
    command = ['ping', param, '1', ip_address]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=5)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False

def check_port(ip_address, port, timeout=3):
    """Check if a specific port is open on a device"""
    try:
        socket.setdefaulttimeout(timeout)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex((ip_address, port))
        sock.close()
        return result == 0
    except:
        return False

def get_system_metrics():
    """Get local system metrics using psutil"""
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu_usage': cpu_percent,
            'memory_usage': memory.percent,
            'memory_total': memory.total / (1024**3),  # GB
            'memory_used': memory.used / (1024**3),    # GB
            'disk_usage': disk.percent,
            'disk_total': disk.total / (1024**3),      # GB
            'disk_used': disk.used / (1024**3)        # GB
        }
    except Exception as e:
        print(f"Error getting system metrics: {e}")
        return {}

def monitor_device(device_id):
    """Monitor a specific device and record events/metrics"""
    device = NetworkDevice.query.get(device_id)
    if not device:
        return False
    
    # Ping test
    is_reachable = ping_device(device.ip_address)
    
    if is_reachable:
        device.status = 'online'
        device.last_seen = datetime.utcnow()
        
        # Check if device was previously down
        last_event = NetworkEvent.query.filter_by(
            device_id=device.id,
            event_type='fault',
            resolved=False
        ).first()
        
        if last_event:
            last_event.resolved = True
            last_event.resolved_at = datetime.utcnow()
            
            # Create recovery event
            recovery_event = NetworkEvent(
                device_id=device.id,
                event_type='info',
                severity='info',
                message=f'Device {device.name} ({device.ip_address}) is back online',
                source='ping'
            )
            db.session.add(recovery_event)
        
    else:
        device.status = 'offline'
        
        # Check if we need to create a new fault event
        recent_fault = NetworkEvent.query.filter_by(
            device_id=device.id,
            event_type='fault',
            resolved=False
        ).first()
        
        if not recent_fault:
            fault_event = NetworkEvent(
                device_id=device.id,
                event_type='fault',
                severity='critical',
                message=f'Device {device.name} ({device.ip_address}) is unreachable',
                source='ping'
            )
            db.session.add(fault_event)
    
    db.session.commit()
    return True

# Routes
@app.route('/')
def dashboard():
    """Main dashboard"""
    # Get device statistics
    total_devices = NetworkDevice.query.count()
    online_devices = NetworkDevice.query.filter_by(status='online').count()
    offline_devices = NetworkDevice.query.filter_by(status='offline').count()
    
    # Get recent events
    recent_events = NetworkEvent.query.order_by(
        NetworkEvent.timestamp.desc()
    ).limit(10).all()
    
    # Get critical alerts
    critical_alerts = NetworkEvent.query.filter_by(
        severity='critical',
        resolved=False
    ).count()
    
    return render_template('dashboard.html',
                         total_devices=total_devices,
                         online_devices=online_devices,
                         offline_devices=offline_devices,
                         recent_events=recent_events,
                         critical_alerts=critical_alerts)

@app.route('/devices')
def devices():
    """Device management page"""
    devices = NetworkDevice.query.all()
    return render_template('devices.html', devices=devices)

@app.route('/devices/add', methods=['GET', 'POST'])
def add_device():
    """Add new device"""
    if request.method == 'POST':
        device = NetworkDevice(
            name=request.form['name'],
            ip_address=request.form['ip_address'],
            device_type=request.form['device_type'],
            location=request.form.get('location', ''),
            snmp_community=request.form.get('snmp_community', 'public')
        )
        
        try:
            db.session.add(device)
            db.session.commit()
            flash('Device added successfully!', 'success')
            return redirect(url_for('devices'))
        except Exception as e:
            flash(f'Error adding device: {str(e)}', 'error')
            db.session.rollback()
    
    return render_template('add_device.html')

@app.route('/events')
def events():
    """Events page"""
    page = request.args.get('page', 1, type=int)
    severity_filter = request.args.get('severity')
    resolved_filter = request.args.get('resolved')
    
    query = NetworkEvent.query
    
    if severity_filter:
        query = query.filter_by(severity=severity_filter)
    
    if resolved_filter == 'true':
        query = query.filter_by(resolved=True)
    elif resolved_filter == 'false':
        query = query.filter_by(resolved=False)
    
    events = query.order_by(NetworkEvent.timestamp.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('events.html', events=events)

@app.route('/api/monitor/<int:device_id>', methods=['POST'])
def api_monitor_device(device_id):
    """API endpoint to monitor a specific device"""
    success = monitor_device(device_id)
    return jsonify({'success': success})

@app.route('/api/monitor/all', methods=['POST'])
def api_monitor_all():
    """API endpoint to monitor all devices"""
    devices = NetworkDevice.query.all()
    results = []
    
    for device in devices:
        success = monitor_device(device.id)
        results.append({'device_id': device.id, 'success': success})
    
    return jsonify({'results': results})

@app.route('/api/events/<int:event_id>/acknowledge', methods=['POST'])
def api_acknowledge_event(event_id):
    """API endpoint to acknowledge an event"""
    event = NetworkEvent.query.get_or_404(event_id)
    event.acknowledged = True
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Event acknowledged'})

@app.route('/api/metrics/recent')
def api_recent_metrics():
    """API endpoint to get recent metrics"""
    hours = request.args.get('hours', 24, type=int)
    since = datetime.utcnow() - timedelta(hours=hours)
    
    metrics = NetworkMetric.query.filter(
        NetworkMetric.timestamp >= since
    ).order_by(NetworkMetric.timestamp.desc()).all()
    
    result = []
    for metric in metrics:
        result.append({
            'device_name': metric.device.name,
            'metric_name': metric.metric_name,
            'value': metric.metric_value,
            'unit': metric.unit,
            'timestamp': metric.timestamp.isoformat()
        })
    
    return jsonify(result)

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        db.session.execute('SELECT 1')
        
        # Get system metrics
        system_metrics = get_system_metrics()
        
        return jsonify({
            'status': 'OK',
            'database': 'Connected',
            'timestamp': datetime.utcnow().isoformat(),
            'system_metrics': system_metrics
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'Error',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
''',

    'requirements.txt': '''Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Flask-Migrate==4.0.5
PyMySQL==1.1.0
cryptography==41.0.4
psutil==5.9.5
requests==2.31.0
python-dotenv==1.0.0
''',

    'config.py': '''import os
from datetime import timedelta

class Config:
    # Basic Flask config
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database config
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'network_monitor'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or 'secure_password'
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_PORT = os.environ.get('MYSQL_PORT') or '3306'
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'network_monitoring'
    
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # Monitoring config
    MONITORING_INTERVAL = int(os.environ.get('MONITORING_INTERVAL') or 60)  # seconds
    PING_TIMEOUT = int(os.environ.get('PING_TIMEOUT') or 5)  # seconds
    
    # Alert config
    SMTP_SERVER = os.environ.get('SMTP_SERVER')
    SMTP_PORT = int(os.environ.get('SMTP_PORT') or 587)
    SMTP_USERNAME = os.environ.get('SMTP_USERNAME')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')
    ALERT_EMAIL_FROM = os.environ.get('ALERT_EMAIL_FROM')
    ALERT_EMAIL_TO = os.environ.get('ALERT_EMAIL_TO')

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
''',

    '.env.example': '''# Database Configuration
MYSQL_USER=network_monitor
MYSQL_PASSWORD=secure_password
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=network_monitoring

# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_ENV=development

# Monitoring Configuration
MONITORING_INTERVAL=60
PING_TIMEOUT=5

# Email Alert Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL_FROM=monitoring@yourcompany.com
ALERT_EMAIL_TO=admin@yourcompany.com
''',

    'monitor_scheduler.py': '''#!/usr/bin/env python3
"""
Background monitoring scheduler
Run this as a separate process for continuous monitoring
"""

import time
import threading
from datetime import datetime
from app import app, db, NetworkDevice, monitor_device, get_system_metrics, NetworkMetric

def monitor_all_devices():
    """Monitor all devices in the database"""
    with app.app_context():
        devices = NetworkDevice.query.all()
        print(f"[{datetime.now()}] Monitoring {len(devices)} devices...")
        
        for device in devices:
            try:
                monitor_device(device.id)
                print(f"  ✓ Monitored {device.name} ({device.ip_address})")
            except Exception as e:
                print(f"  ✗ Error monitoring {device.name}: {e}")

def collect_local_metrics():
    """Collect metrics from the local monitoring server"""
    with app.app_context():
        # Find or create localhost device entry
        localhost = NetworkDevice.query.filter_by(ip_address='127.0.0.1').first()
        if not localhost:
            localhost = NetworkDevice(
                name='Monitoring Server',
                ip_address='127.0.0.1',
                device_type='server',
                location='Local',
                status='online'
            )
            db.session.add(localhost)
            db.session.commit()
        
        # Get system metrics
        metrics = get_system_metrics()
        
        # Store metrics in database
        for metric_name, value in metrics.items():
            if isinstance(value, (int, float)):
                unit = '%' if 'usage' in metric_name or 'percent' in metric_name else 'GB'
                
                metric = NetworkMetric(
                    device_id=localhost.id,
                    metric_name=metric_name,
                    metric_value=value,
                    unit=unit
                )
                db.session.add(metric)
        
        db.session.commit()
        print(f"[{datetime.now()}] Collected local system metrics")

def monitoring_loop():
    """Main monitoring loop"""
    print("Starting network monitoring scheduler...")
    
    while True:
        try:
            # Monitor all devices
            monitor_all_devices()
            
            # Collect local metrics
            collect_local_metrics()
            
            # Wait for next cycle
            print(f"[{datetime.now()}] Waiting {app.config.get('MONITORING_INTERVAL', 60)} seconds...")
            time.sleep(app.config.get('MONITORING_INTERVAL', 60))
            
        except KeyboardInterrupt:
            print("\\nMonitoring stopped by user")
            break
        except Exception as e:
            print(f"[{datetime.now()}] Monitoring error: {e}")
            time.sleep(30)  # Wait 30 seconds before retrying

if __name__ == '__main__':
    monitoring_loop()
''',

    'database_setup.sql': '''-- Network Monitoring Database Setup
-- Run this SQL script to create the database and user

-- Create database
CREATE DATABASE IF NOT EXISTS network_monitoring 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Create user and grant permissions
CREATE USER IF NOT EXISTS 'network_monitor'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON network_monitoring.* TO 'network_monitor'@'localhost';

-- Create user for remote access (optional)
CREATE USER IF NOT EXISTS 'network_monitor'@'%' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON network_monitoring.* TO 'network_monitor'@'%';

FLUSH PRIVILEGES;

-- Use the database
USE network_monitoring;

-- Sample data insertion (optional)
-- These will be created automatically by SQLAlchemy, but you can pre-populate

-- Sample network devices
INSERT IGNORE INTO network_devices (name, ip_address, device_type, location, status, created_at) VALUES
('Core Router', '192.168.1.1', 'router', 'Server Room', 'unknown', NOW()),
('Main Switch', '192.168.1.2', 'switch', 'Server Room', 'unknown', NOW()),
('Firewall', '192.168.1.254', 'firewall', 'Server Room', 'unknown', NOW()),
('Web Server', '192.168.1.10', 'server', 'DMZ', 'unknown', NOW()),
('Database Server', '192.168.1.11', 'server', 'Internal Network', 'unknown', NOW()),
('Monitoring Server', '127.0.0.1', 'server', 'Local', 'online', NOW());

-- Sample alert rules
INSERT IGNORE INTO alert_rules (rule_name, metric_name, threshold_value, comparison_operator, severity, enabled, created_at) VALUES
('High CPU Usage', 'cpu_usage', 90.0, '>', 'warning', 1, NOW()),
('Critical CPU Usage', 'cpu_usage', 95.0, '>', 'critical', 1, NOW()),
('High Memory Usage', 'memory_usage', 85.0, '>', 'warning', 1, NOW()),
('Critical Memory Usage', 'memory_usage', 95.0, '>', 'critical', 1, NOW()),
('High Disk Usage', 'disk_usage', 90.0, '>', 'warning', 1, NOW()),
('Critical Disk Usage', 'disk_usage', 95.0, '>', 'critical', 1, NOW());
''',
}

# Create the files
for filename, content in project_files.items():
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created {filename}")

print("\nProject structure created successfully!")