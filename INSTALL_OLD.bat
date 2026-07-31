@echo off
SETLOCAL EnableDelayedExpansion

echo ========================================
echo   Data Validation UX - Installation
echo ========================================
echo.

:: Get the directory where this script is located
set "PROJECT_DIR=%~dp0"
cd /d "%PROJECT_DIR%"

echo [1/6] Checking Prerequisites...
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [OK] Python found:
python --version

:: Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js 14+ from https://nodejs.org/
    pause
    exit /b 1
)

echo [OK] Node.js found:
node --version
echo.

:: Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm is not installed
    echo npm should come with Node.js. Please reinstall Node.js
    pause
    exit /b 1
)

echo [OK] npm found:
npm --version
echo.

echo [2/6] Installing Python Dependencies...
echo.
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install Python dependencies
    pause
    exit /b 1
)
echo [OK] Python dependencies installed
echo.

cd ..

echo [3/6] Installing Node.js Dependencies...
echo.
cd frontend
call npm install
if errorlevel 1 (
    echo [ERROR] Failed to install Node.js dependencies
    pause
    exit /b 1
)
echo [OK] Node.js dependencies installed
echo.

cd ..

echo [4/6] Creating Required Directories...
echo.
if not exist "backend\jobs_data" mkdir backend\jobs_data
if not exist "backend\temp_uploads" mkdir backend\temp_uploads
echo [OK] Directories created
echo.

echo [5/6] Creating Startup Scripts...
echo.

:: Create START.bat
(
echo @echo off
echo echo ========================================
echo echo   Starting Data Validation UX
echo echo ========================================
echo echo.
echo echo Starting backend server...
echo start "Backend Server" cmd /k "cd /d %PROJECT_DIR%backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo timeout /t 5 /nobreak ^>nul
echo.
echo echo Starting frontend server...
echo start "Frontend Server" cmd /k "cd /d %PROJECT_DIR%frontend && npm run dev"
echo.
echo echo ========================================
echo echo   Both servers are starting!
echo echo ========================================
echo echo.
echo echo Backend:  http://localhost:8000
echo echo Frontend: http://localhost:5173
echo echo.
echo echo Press any key to open the application in your browser...
echo pause ^>nul
echo start http://localhost:5173
echo.
echo echo Keep the server windows open while using the application.
echo echo To stop, close both server windows.
echo echo.
echo pause
) > START.bat

echo [OK] START.bat created
echo.

:: Create STOP.bat
(
echo @echo off
echo echo Stopping all servers...
echo taskkill /FI "WindowTitle eq Backend Server*" /T /F ^>nul 2^>^&1
echo taskkill /FI "WindowTitle eq Frontend Server*" /T /F ^>nul 2^>^&1
echo echo.
echo echo All servers stopped.
echo pause
) > STOP.bat

echo [OK] STOP.bat created
echo.

echo [6/6] Installation Complete!
echo.
echo ========================================
echo   Installation Successful!
echo ========================================
echo.
echo Next Steps:
echo   1. Double-click START.bat to run the application
echo   2. Your browser will open to http://localhost:5173
echo   3. To stop the application, double-click STOP.bat
echo.
echo For more information, see README.md
echo.
echo ========================================
pause
