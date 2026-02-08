@echo off
echo ============================================
echo S&P 500 Tech News Twitter Bot
echo ============================================
echo.

cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

REM Check if venv exists, create if not
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt -q

REM Check for .env file
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and fill in your API keys.
    echo.
    pause
    exit /b 1
)

REM Run the scheduler
echo.
echo Starting bot scheduler...
echo Press Ctrl+C to stop.
echo.
python scheduler.py

pause
