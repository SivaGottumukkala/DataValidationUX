@echo off
echo ========================================
echo   Starting Data Validation UX
echo ========================================
echo.
echo Starting backend server...
start "Backend Server" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 5 /nobreak >nul

echo Starting frontend server...
start "Frontend Server" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo   Both servers are starting!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Press any key to open the application in your browser...
pause >nul
start http://localhost:5173

echo.
echo Keep the server windows open while using the application.
echo To stop, close both server windows or run STOP.bat
echo.
pause
