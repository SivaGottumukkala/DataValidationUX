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
echo.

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
cd /d "%PROJECT_DIR%backend"

:: Upgrade pip first
echo Upgrading pip...
python -m pip install --upgrade pip

:: Install requirements
echo Installing packages from requirements.txt...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install Python dependencies
    echo.
    echo Troubleshooting:
    echo   1. Check your internet connection
    echo   2. Try running as Administrator
    echo   3. Check if antivirus is blocking pip
    echo.
    pause
    exit /b 1
)
echo [OK] Python dependencies installed
echo.

cd /d "%PROJECT_DIR%"

echo [3/6] Installing Node.js Dependencies...
echo.
cd /d "%PROJECT_DIR%frontend"

:: Clean install
echo Cleaning old installations...
if exist node_modules rmdir /s /q node_modules
if exist package-lock.json del /f package-lock.json

echo Installing npm packages (this may take 2-5 minutes)...
call npm install --legacy-peer-deps
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install Node.js dependencies
    echo.
    echo Trying alternative method...
    call npm install --force
    if errorlevel 1 (
        echo [ERROR] Still failed. Please check your internet connection.
        pause
        exit /b 1
    )
)
echo [OK] Node.js dependencies installed
echo.

:: Verify vite is installed
if exist "node_modules\.bin\vite.cmd" (
    echo [OK] Vite is properly installed
) else (
    echo [WARNING] Vite binary not found, installing separately...
    call npm install vite --save-dev
)
echo.

cd /d "%PROJECT_DIR%"

echo [4/6] Creating Required Directories...
echo.
if not exist "backend\jobs_data" mkdir backend\jobs_data
if not exist "backend\temp_uploads" mkdir backend\temp_uploads
echo [OK] Directories created
echo.

echo [5/6] Creating Startup Scripts...
echo.

:: Create START.bat with better error handling
(
echo @echo off
echo SETLOCAL
echo.
echo echo ========================================
echo echo   Starting Data Validation UX
echo echo ========================================
echo echo.
echo.
echo set "PROJECT_DIR=%%~dp0"
echo cd /d "%%PROJECT_DIR%%"
echo.
echo echo Starting backend server...
echo start "Backend Server" cmd /k "cd /d %%PROJECT_DIR%%backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo.
echo echo Waiting 5 seconds for backend to start...
echo timeout /t 5 /nobreak ^>nul
echo.
echo echo Starting frontend server...
echo start "Frontend Server" cmd /k "cd /d %%PROJECT_DIR%%frontend && npm run dev"
echo.
echo timeout /t 3 /nobreak ^>nul
echo.
echo echo ========================================
echo echo   Servers Started!
echo echo ========================================
echo echo.
echo echo Backend:  http://localhost:8000
echo echo Frontend: http://localhost:3000 or http://localhost:5173
echo echo.
echo echo Opening browser in 5 seconds...
echo timeout /t 5 /nobreak ^>nul
echo.
echo :: Try both possible ports
echo start http://localhost:3000 ^>nul 2^>^&1
echo timeout /t 2 /nobreak ^>nul
echo start http://localhost:5173 ^>nul 2^>^&1
echo.
echo echo ========================================
echo echo   Application is running!
echo echo ========================================
echo echo.
echo echo Keep the server windows open while using the application.
echo echo To stop servers, run STOP.bat
echo echo.
echo pause
) > START.bat

echo [OK] START.bat created
echo.

:: Create STOP.bat
(
echo @echo off
echo echo ========================================
echo echo   Stopping Data Validation UX
echo echo ========================================
echo echo.
echo echo Stopping backend server...
echo taskkill /FI "WindowTitle eq Backend Server*" /T /F ^>nul 2^>^&1
echo.
echo echo Stopping frontend server...
echo taskkill /FI "WindowTitle eq Frontend Server*" /T /F ^>nul 2^>^&1
echo.
echo echo Killing any remaining Python/Node processes...
echo taskkill /IM python.exe /F ^>nul 2^>^&1
echo taskkill /IM node.exe /F ^>nul 2^>^&1
echo.
echo echo All servers stopped.
echo echo.
echo pause
) > STOP.bat

echo [OK] STOP.bat created
echo.

:: Create REINSTALL.bat for troubleshooting
(
echo @echo off
echo echo ========================================
echo echo   Reinstalling Dependencies
echo echo ========================================
echo echo.
echo echo This will clean and reinstall all packages.
echo echo.
echo pause
echo.
echo echo Cleaning Python cache...
echo cd backend
echo for /d /r . %%%%d in ^(__pycache__^) do @if exist "%%%%d" rd /s /q "%%%%d"
echo.
echo echo Reinstalling Python packages...
echo python -m pip install --upgrade pip
echo python -m pip install -r requirements.txt --force-reinstall
echo.
echo cd ..\frontend
echo echo Cleaning Node modules...
echo if exist node_modules rmdir /s /q node_modules
echo if exist package-lock.json del /f package-lock.json
echo.
echo echo Reinstalling Node packages...
echo call npm install --legacy-peer-deps
echo.
echo cd ..
echo.
echo echo ========================================
echo echo   Reinstall Complete!
echo echo ========================================
echo pause
) > REINSTALL.bat

echo [OK] REINSTALL.bat created
echo.

echo [6/6] Installation Complete!
echo.
echo ========================================
echo   Installation Successful!
echo ========================================
echo.
echo Next Steps:
echo   1. Double-click START.bat to run the application
echo   2. Browser will open automatically
echo   3. To stop, run STOP.bat
echo.
echo Troubleshooting:
echo   - If installation issues occur, run REINSTALL.bat
echo   - See TROUBLESHOOTING.md for common issues
echo.
echo ========================================
echo.
pause
