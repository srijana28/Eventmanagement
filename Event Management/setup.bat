@echo off
echo ========================================
echo Event Management System Setup
echo ========================================
echo.

echo Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Failed to create virtual environment
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Creating database migrations...
python manage.py makemigrations
if errorlevel 1 (
    echo Failed to create migrations
    pause
    exit /b 1
)

echo.
echo Applying migrations...
python manage.py migrate
if errorlevel 1 (
    echo Failed to apply migrations
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the server, run:
echo   python manage.py runserver
echo.
echo To create an admin user, run:
echo   python manage.py createsuperuser
echo.
pause

