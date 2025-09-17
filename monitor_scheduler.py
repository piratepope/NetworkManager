#!/usr/bin/env python3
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
            print("\nMonitoring stopped by user")
            break
        except Exception as e:
            print(f"[{datetime.now()}] Monitoring error: {e}")
            time.sleep(30)  # Wait 30 seconds before retrying

if __name__ == '__main__':
    monitoring_loop()
