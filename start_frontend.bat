@echo off
echo ===================================
echo Medical Appointment Scheduling Agent
echo Starting Frontend Server
echo ===================================
echo.

REM Navigate to frontend directory
cd frontend

REM Check if node_modules exists
if not exist node_modules (
    echo Installing dependencies...
    call npm install
    echo.
)

echo.
echo Starting React development server on http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the frontend server
call npm run dev

pause
