@echo off
echo ============================================================
echo  ERP Implementation Software Specialist App
echo ============================================================
echo.

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo WARNING: Virtual environment not found. Run setup.bat first.
    echo Trying to run with system Python...
)

REM Check for .env
if not exist .env (
    echo ERROR: .env file not found. Run setup.bat first.
    pause
    exit /b 1
)

REM Check API key
findstr /C:"your_api_key_here" .env >nul 2>&1
if not errorlevel 1 (
    echo.
    echo WARNING: You haven't set your ANTHROPIC_API_KEY in .env
    echo Please edit .env and replace 'your_api_key_here' with your actual key.
    echo Get it from: https://console.anthropic.com/
    echo.
    pause
)

echo Starting ERP Specialist App...
echo Open your browser to: http://localhost:5000
echo Press Ctrl+C to stop the server.
echo.

python app.py

pause
