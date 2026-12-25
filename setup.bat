@echo off
echo ============================================================
echo  ERP Implementation Software Specialist App - Setup
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [4/4] Creating .env file from template...
if not exist .env (
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit .env and add your ANTHROPIC_API_KEY before running the app!
    echo Get your API key from: https://console.anthropic.com/
) else (
    echo .env already exists - skipping copy
)

echo.
echo ============================================================
echo  Setup complete!
echo.
echo  Next steps:
echo  1. Edit .env and add your ANTHROPIC_API_KEY
echo  2. Run: start.bat
echo  3. Open: http://localhost:5000
echo ============================================================
echo.
pause
