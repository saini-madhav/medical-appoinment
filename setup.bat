@echo off
echo ===================================
echo Medical Appointment Scheduling Agent
echo Setup Script
echo ===================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11 or higher
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment created

echo.
echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

echo.
echo [3/5] Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo ✓ Python dependencies installed

echo.
echo [4/5] Setting up environment variables...
if not exist .env (
    copy .env.example .env
    echo ✓ Created .env file from .env.example
    echo.
    echo IMPORTANT: Please edit .env file and add your OpenAI API key!
    echo.
) else (
    echo ✓ .env file already exists
)

echo.
echo [5/5] Installing frontend dependencies...
cd frontend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install frontend dependencies
    cd ..
    pause
    exit /b 1
)
cd ..
echo ✓ Frontend dependencies installed

echo.
echo ===================================
echo Setup Complete!
echo ===================================
echo.
echo NEXT STEPS:
echo 1. Edit .env file and add your OpenAI API key
echo 2. Run 'start_backend.bat' to start the backend server
echo 3. Run 'start_frontend.bat' in a new terminal to start the frontend
echo 4. Open http://localhost:3000 in your browser
echo.
echo For more information, see README.md
echo.

pause
