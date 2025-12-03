@echo off
echo ===================================
echo Medical Appointment Scheduling Agent
echo Starting Backend Server
echo ===================================
echo.

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then run: .\venv\Scripts\activate
    echo Then run: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Please create .env from .env.example and add your API keys
    pause
)

echo.
echo Starting FastAPI server on http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the backend server
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

pause
