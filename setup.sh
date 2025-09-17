#!/bin/bash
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
