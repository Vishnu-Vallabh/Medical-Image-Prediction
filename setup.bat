@echo off
echo ========================================
echo Medical Image Prediction Website Setup
echo ========================================
echo.

echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo.
echo Installing Python dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo Error: Failed to install dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To start the application:
echo 1. Run: python app.py
echo 2. Open your browser to: http://localhost:5000
echo.
echo Note: The first run will download the AI model (~1GB)
echo This may take a few minutes depending on your internet speed.
echo.
pause