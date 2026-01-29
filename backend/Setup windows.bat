@echo off
REM Windows Setup Script for Lead Engine Backend
REM Run this in PowerShell or CMD

echo ========================================
echo Lead Engine Backend - Windows Setup
echo ========================================
echo.

REM Check Python
echo [1/7] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo.

REM Check pip
echo [2/7] Checking pip...
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip is not installed
    pause
    exit /b 1
)
python -m pip --version
echo.

REM Create virtual environment
echo [3/7] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created!
) else (
    echo Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [4/7] Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Upgrade pip
echo [5/7] Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install dependencies
echo [6/7] Installing Python packages (this may take 5-10 minutes)...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    echo Try running: pip install -r requirements.txt manually
    pause
    exit /b 1
)
echo.

REM Install Playwright browsers
echo [7/7] Installing Playwright browsers...
playwright install chromium
if %errorlevel% neq 0 (
    echo WARNING: Playwright installation failed
    echo Try running: python -m playwright install chromium
)
echo.

REM Create .env if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit .env file with your API credentials!
)

REM Create logs directory
if not exist logs (
    mkdir logs
)

echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Edit .env file with your API credentials
echo 2. Set up Supabase database (see WINDOWS_INSTALLATION.md)
echo 3. Run: uvicorn app.main:app --reload
echo.
echo For detailed instructions, read WINDOWS_INSTALLATION.md
echo.
pause