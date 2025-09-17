-- Network Monitoring Database Setup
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
