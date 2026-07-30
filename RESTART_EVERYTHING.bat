@echo off
echo ========================================
echo FULL SYSTEM RESTART
echo ========================================
echo.

echo Step 1: Killing any existing processes...
taskkill /F /IM python.exe 2>nul
taskkill /F /IM node.exe 2>nul
timeout /t 2 /nobreak >nul

echo Step 2: Checking Python...
cd /d C:\MyProjects\DataValidationUX\backend
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo Step 3: Testing backend imports...
python -c "from app.services.validation_service import ValidationService; s = ValidationService(); print(f'OK: {len(s.jobs)} jobs loaded')"
if errorlevel 1 (
    echo ERROR: Backend imports failed!
    echo Try: pip install uvicorn fastapi python-multipart pandas openpyxl
    pause
    exit /b 1
)

echo.
echo Step 4: Testing stats endpoint...
python -c "import asyncio; from app.services.validation_service import ValidationService; asyncio.run(ValidationService().get_statistics()); print('Stats OK')"
if errorlevel 1 (
    echo ERROR: Stats function broken!
    pause
    exit /b 1
)

echo.
echo ========================================
echo ALL CHECKS PASSED!
echo ========================================
echo.
echo Starting backend server on http://localhost:8000
echo Keep this window OPEN!
echo.
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
