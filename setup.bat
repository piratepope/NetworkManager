@echo off
REM Network Monitoring Setup Script for Windows

echo Setting up Network and Endpoint Monitoring System...

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate.bat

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
