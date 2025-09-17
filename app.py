from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import func, text
from datetime import datetime, timedelta
import platform
import socket
import subprocess
import psutil

# Create unbound extensions (app-factory friendly)
db = SQLAlchemy()
migrate = Migrate()

# ---------------------------
# Application Factory
# ---------------------------
def create_app():
    app = Flask(__name__)

    # Single source of truth: load from config.Config (env-driven, Docker-ready)
    # Expects MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE, etc.
    app.config.from_object("config.Config")  [web:113]

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Optional: light DB probe (non-fatal if DB not up yet)
    with app.app_context():
        try:
            db.session.execute(text("SELECT 1"))
        except Exception as e:
            app.logger.warning(f"Database not ready yet: {e}")  [web:113]

    register_routes(app)
    return app

# ---------------------------
# Database Models
# ---------------------------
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

# ---------------------------
# Monitoring Functions
# ---------------------------
def ping_device(ip_address):
    """Ping a device to check if it's reachable"""
    param = '-n' if platform.system().lower() == 'windows' else '-c'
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
    except Exception:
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

# ---------------------------
# Routes
# ---------------------------
def register_routes(app: Flask):

    @app.route('/')
    def dashboard():
        """Main dashboard"""
        total_devices = NetworkDevice.query.count()
        online_devices = NetworkDevice.query.filter_by(status='online').count()
        offline_devices = NetworkDevice.query.filter_by(status='offline').count()

        recent_events = NetworkEvent.query.order_by(
            NetworkEvent.timestamp.desc()
        ).limit(10).all()

        critical_alerts = NetworkEvent.query.filter_by(
            severity='critical',
            resolved=False
        ).count()

        return render_template(
            'dashboard.html',
            total_devices=total_devices,
            online_devices=online_devices,
            offline_devices=offline_devices,
            recent_events=recent_events,
            critical_alerts=critical_alerts
        )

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
            db.session.execute(text('SELECT 1'))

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

# -------------
# Dev server
# -------------
if __name__ == '__main__':
    # Local dev only; in Docker use Gunicorn with wsgi:app
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
