# Create the README.md file separately
readme_content = '''# Network and Endpoint Event and Fault Monitoring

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

This project is available under the MIT License.

## Support

For support and questions:
- Check the troubleshooting section
- Review application logs
- Test with health check endpoint
- Verify database connectivity and permissions
'''

with open('README.md', 'w', encoding='utf-8') as f:
    f.write(readme_content)

print("Created README.md")

# Create a setup script for easy deployment
setup_script = '''#!/bin/bash
# Network Monitoring Setup Script

echo "Setting up Network and Endpoint Monitoring System..."

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "Please edit .env file with your database credentials"
fi

# Initialize database
echo "Initializing database..."
export FLASK_APP=app.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

echo "Setup complete!"
echo "1. Edit .env file with your database settings"
echo "2. Run: python app.py"
echo "3. Run in separate terminal: python monitor_scheduler.py"
echo "4. Access web interface at: http://localhost:5000"
'''

with open('setup.sh', 'w', encoding='utf-8') as f:
    f.write(setup_script)

print("Created setup.sh")

# Create a Windows batch setup script
windows_setup = '''@echo off
REM Network Monitoring Setup Script for Windows

echo Setting up Network and Endpoint Monitoring System...

REM Create virtual environment
python -m venv venv
call venv\\Scripts\\activate.bat

REM Install dependencies
echo Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create environment file if it doesn't exist
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo Please edit .env file with your database credentials
)

REM Initialize database
echo Initializing database...
set FLASK_APP=app.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

echo Setup complete!
echo 1. Edit .env file with your database settings
echo 2. Run: python app.py
echo 3. Run in separate command prompt: python monitor_scheduler.py
echo 4. Access web interface at: http://localhost:5000
pause
'''

with open('setup.bat', 'w', encoding='utf-8') as f:
    f.write(windows_setup)

print("Created setup.bat")

# Create a simple Dockerfile for containerization
dockerfile_content = '''FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    ping \\
    iputils-ping \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create non-root user
RUN useradd -m -u 1000 monitor && chown -R monitor:monitor /app
USER monitor

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=app.py
ENV FLASK_ENV=production

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:5000/health || exit 1

# Run application
CMD ["python", "app.py"]
'''

with open('Dockerfile', 'w', encoding='utf-8') as f:
    f.write(dockerfile_content)

print("Created Dockerfile")

# Create docker-compose.yml for easy deployment with MySQL
docker_compose_content = '''version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - MYSQL_HOST=db
      - MYSQL_USER=network_monitor
      - MYSQL_PASSWORD=secure_password
      - MYSQL_DATABASE=network_monitoring
      - SECRET_KEY=your-secret-key-change-in-production
    depends_on:
      - db
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped

  db:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=root_password
      - MYSQL_DATABASE=network_monitoring
      - MYSQL_USER=network_monitor
      - MYSQL_PASSWORD=secure_password
    volumes:
      - mysql_data:/var/lib/mysql
      - ./database_setup.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "3306:3306"
    restart: unless-stopped

  scheduler:
    build: .
    command: python monitor_scheduler.py
    environment:
      - MYSQL_HOST=db
      - MYSQL_USER=network_monitor
      - MYSQL_PASSWORD=secure_password
      - MYSQL_DATABASE=network_monitoring
    depends_on:
      - db
    restart: unless-stopped

volumes:
  mysql_data:
'''

with open('docker-compose.yml', 'w', encoding='utf-8') as f:
    f.write(docker_compose_content)

print("Created docker-compose.yml")

print("\\nAll project files created successfully!")
print("\\nProject structure:")
print("├── app.py (Main Flask application)")
print("├── requirements.txt (Python dependencies)")
print("├── config.py (Configuration management)")
print("├── .env.example (Environment variables template)")
print("├── monitor_scheduler.py (Background monitoring)")
print("├── database_setup.sql (Database initialization)")
print("├── templates/ (HTML templates)")
print("│   ├── base.html")
print("│   ├── dashboard.html")
print("│   ├── devices.html")
print("│   ├── add_device.html")
print("│   └── events.html")
print("├── static/")
print("│   ├── css/style.css")
print("│   └── js/app.js")
print("├── README.md (Documentation)")
print("├── setup.sh (Linux/Mac setup script)")
print("├── setup.bat (Windows setup script)")
print("├── Dockerfile (Container build)")
print("└── docker-compose.yml (Complete stack deployment)")