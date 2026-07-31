@echo off
REM ============================================================
REM Data Validation UX - Master Setup Script
REM For fresh installation on clean machines
REM ============================================================

SETLOCAL EnableDelayedExpansion

echo.
echo ============================================================
echo Data Validation UX - Setup Wizard
echo ============================================================
echo.
echo This script will:
echo   1. Check system requirements
echo   2. Install Python dependencies
echo   3. Install Node.js dependencies
echo   4. Initialize database
echo   5. Run tests
echo   6. Start application
echo.
echo Total installation time: 5-10 minutes
echo.
pause

REM ============================================================
REM STEP 1: Check Python
REM ============================================================

echo.
echo [1/7] Checking Python installation...
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from installers\python-3.11.x-amd64.exe
    echo IMPORTANT: Check "Add Python to PATH" during installation
    echo.
    echo After installation, restart this script.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found

REM Check Python version (should be 3.11+)
for /f "tokens=1,2 delims=." %%a in ("%PYTHON_VERSION%") do (
    set PYTHON_MAJOR=%%a
    set PYTHON_MINOR=%%b
)

if %PYTHON_MAJOR% LSS 3 (
    echo [ERROR] Python 3.11 or higher required
    echo Current version: %PYTHON_VERSION%
    pause
    exit /b 1
)

if %PYTHON_MAJOR% EQU 3 if %PYTHON_MINOR% LSS 11 (
    echo [WARNING] Python 3.11+ recommended
    echo Current version: %PYTHON_VERSION%
    echo You may experience compatibility issues
    timeout /t 5
)

REM ============================================================
REM STEP 2: Check Node.js
REM ============================================================

echo.
echo [2/7] Checking Node.js installation...
echo.

node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo.
    echo Please install Node.js from installers\node-v20.x.x-x64.msi
    echo.
    echo After installation, restart this script.
    pause
    exit /b 1
)

for /f "tokens=1" %%i in ('node --version 2^>^&1') do set NODE_VERSION=%%i
echo [OK] Node.js %NODE_VERSION% found

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm is not installed
    echo npm should be included with Node.js
    pause
    exit /b 1
)

for /f "tokens=1" %%i in ('npm --version 2^>^&1') do set NPM_VERSION=%%i
echo [OK] npm %NPM_VERSION% found

REM ============================================================
REM STEP 3: Upgrade pip
REM ============================================================

echo.
echo [3/7] Upgrading pip...
echo.

python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    echo [WARNING] Failed to upgrade pip, continuing...
) else (
    echo [OK] pip upgraded
)

REM ============================================================
REM STEP 4: Install Python dependencies
REM ============================================================

echo.
echo [4/7] Installing Python dependencies...
echo This may take 3-5 minutes...
echo.

cd backend

REM Check if requirements-minimal.txt exists (fallback to requirements.txt)
if exist requirements-minimal.txt (
    set REQ_FILE=requirements-minimal.txt
    echo Using minimal requirements (faster installation^)
) else if exist requirements.txt (
    set REQ_FILE=requirements.txt
    echo Using full requirements
) else (
    echo [ERROR] No requirements file found in backend directory
    pause
    exit /b 1
)

REM Install Python packages
python -m pip install -r %REQ_FILE% --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install Python dependencies
    echo.
    echo Try running manually:
    echo   cd backend
    echo   pip install -r %REQ_FILE%
    pause
    exit /b 1
)

echo [OK] Python dependencies installed

REM ============================================================
REM STEP 5: Install Node.js dependencies
REM ============================================================

echo.
echo [5/7] Installing Node.js dependencies...
echo This may take 3-5 minutes...
echo.

cd ..\frontend

REM Check if package.json exists
if not exist package.json (
    echo [ERROR] package.json not found in frontend directory
    pause
    exit /b 1
)

REM Clean old installations
if exist node_modules (
    echo Cleaning old node_modules...
    rmdir /s /q node_modules
)
if exist package-lock.json (
    del /q package-lock.json
)

REM Install Node packages
call npm install --legacy-peer-deps
if errorlevel 1 (
    echo [ERROR] Failed to install Node.js dependencies
    echo.
    echo Try running manually:
    echo   cd frontend
    echo   npm install --legacy-peer-deps
    pause
    exit /b 1
)

echo [OK] Node.js dependencies installed

REM Verify vite is installed
if not exist "node_modules\.bin\vite.cmd" (
    echo [ERROR] Vite was not installed correctly
    echo.
    echo Try reinstalling:
    echo   cd frontend
    echo   rmdir /s /q node_modules
    echo   npm install --legacy-peer-deps
    pause
    exit /b 1
)

echo [OK] Vite installed successfully

REM ============================================================
REM STEP 6: Initialize Database
REM ============================================================

echo.
echo [6/7] Initializing database...
echo.

cd ..\backend

REM Test database initialization
python -c "from app.db.session import get_db_manager; db = get_db_manager(); print('[OK] Database initialized')" 2>&1
if errorlevel 1 (
    echo [ERROR] Database initialization failed
    pause
    exit /b 1
)

REM Run Alembic migrations
python -m alembic current >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Alembic not initialized, stamping database...
    python -m alembic stamp head
)

echo [OK] Database ready

REM ============================================================
REM STEP 7: Run Tests (Optional)
REM ============================================================

echo.
echo [7/7] Running system tests...
echo.

REM Test SQLAlchemy
python test_sqlalchemy.py >nul 2>&1
if errorlevel 1 (
    echo [WARNING] SQLAlchemy tests failed
) else (
    echo [OK] SQLAlchemy tests passed
)

REM Test Alembic
python test_alembic.py >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Alembic tests failed
) else (
    echo [OK] Alembic tests passed
)

cd ..

REM ============================================================
REM Installation Complete
REM ============================================================

echo.
echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo Your Data Validation UX application is ready to use.
echo.
echo To start the application:
echo   1. Double-click START.bat
echo   2. Wait for both servers to start (30-60 seconds)
echo   3. Open browser to http://localhost:3000
echo.
echo To stop the application:
echo   - Double-click STOP.bat
echo.
echo Documentation:
echo   - USER_GUIDE.md - How to use the application
echo   - TROUBLESHOOTING.md - Common issues and fixes
echo.
echo ============================================================
echo.

REM Ask if user wants to start now
echo Do you want to start the application now? (Y/N)
set /p START_NOW=
if /i "%START_NOW%"=="Y" (
    echo.
    echo Starting application...
    call START.bat
) else (
    echo.
    echo Setup complete. Run START.bat when ready.
)

pause
