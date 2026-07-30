@echo off
echo ========================================
echo Starting DataValidationUX Backend
echo ========================================
echo.

cd /d C:\MyProjects\DataValidationUX\backend

echo Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python from python.org
    pause
    exit /b 1
)

echo.
echo Starting backend server on http://localhost:8000
echo.
echo IMPORTANT: Keep this window OPEN while using the application!
echo Press Ctrl+C to stop the server
echo.
echo ========================================
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
