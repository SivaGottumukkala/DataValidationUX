@echo off
echo ========================================
echo   Stopping Data Validation UX
echo ========================================
echo.
echo Stopping backend server...
taskkill /FI "WindowTitle eq Backend Server*" /T /F >nul 2>&1

echo Stopping frontend server...
taskkill /FI "WindowTitle eq Frontend Server*" /T /F >nul 2>&1

echo.
echo All servers stopped.
echo.
pause
