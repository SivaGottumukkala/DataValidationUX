@echo off
echo ========================================
echo Starting DataValidationUX Frontend
echo ========================================
echo.

cd /d C:\MyProjects\DataValidationUX\frontend

echo Checking Node.js...
node --version
if errorlevel 1 (
    echo ERROR: Node.js not found!
    echo Please install Node.js from nodejs.org
    pause
    exit /b 1
)

echo.
echo Starting frontend dev server...
echo.
echo The browser will open automatically when ready
echo.
echo IMPORTANT: Keep this window OPEN while using the application!
echo Press Ctrl+C to stop the server
echo.
echo ========================================
echo.

call npm run dev

pause
