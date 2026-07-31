@echo off
REM ============================================================
REM Create Deployment Package
REM Builds a distributable package for clean machine installation
REM ============================================================

SETLOCAL EnableDelayedExpansion

echo.
echo ============================================================
echo Data Validation UX - Package Creator
echo ============================================================
echo.

REM Set package directory
set PACKAGE_DIR=DataValidationUX-Package
set TIMESTAMP=%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set TIMESTAMP=%TIMESTAMP: =0%
set PACKAGE_NAME=DataValidationUX-Package-%TIMESTAMP%

echo Creating package: %PACKAGE_NAME%
echo.

REM ============================================================
REM Clean old package
REM ============================================================

if exist "%PACKAGE_DIR%" (
    echo Cleaning old package directory...
    rmdir /s /q "%PACKAGE_DIR%"
)

REM ============================================================
REM Create directory structure
REM ============================================================

echo Creating directory structure...

mkdir "%PACKAGE_DIR%"
mkdir "%PACKAGE_DIR%\installers"
mkdir "%PACKAGE_DIR%\application"
mkdir "%PACKAGE_DIR%\application\backend"
mkdir "%PACKAGE_DIR%\application\frontend"
mkdir "%PACKAGE_DIR%\docs"

echo [OK] Directory structure created

REM ============================================================
REM Copy application files
REM ============================================================

echo.
echo Copying application files...

REM Backend files
echo   - Backend source code...
xcopy /E /I /Q backend "%PACKAGE_DIR%\application\backend" >nul
if errorlevel 1 (
    echo [ERROR] Failed to copy backend files
    pause
    exit /b 1
)

REM Exclude unnecessary backend files
if exist "%PACKAGE_DIR%\application\backend\__pycache__" rmdir /s /q "%PACKAGE_DIR%\application\backend\__pycache__"
if exist "%PACKAGE_DIR%\application\backend\*.db" del /q "%PACKAGE_DIR%\application\backend\*.db"
if exist "%PACKAGE_DIR%\application\backend\temp_uploads" rmdir /s /q "%PACKAGE_DIR%\application\backend\temp_uploads"
mkdir "%PACKAGE_DIR%\application\backend\temp_uploads"
echo . > "%PACKAGE_DIR%\application\backend\temp_uploads\.gitkeep"

REM Frontend files
echo   - Frontend source code...
xcopy /E /I /Q frontend "%PACKAGE_DIR%\application\frontend" >nul
if errorlevel 1 (
    echo [ERROR] Failed to copy frontend files
    pause
    exit /b 1
)

REM Exclude node_modules and build artifacts
if exist "%PACKAGE_DIR%\application\frontend\node_modules" rmdir /s /q "%PACKAGE_DIR%\application\frontend\node_modules"
if exist "%PACKAGE_DIR%\application\frontend\dist" rmdir /s /q "%PACKAGE_DIR%\application\frontend\dist"
if exist "%PACKAGE_DIR%\application\frontend\package-lock.json" del /q "%PACKAGE_DIR%\application\frontend\package-lock.json"

echo [OK] Application files copied

REM ============================================================
REM Copy scripts and documentation
REM ============================================================

echo.
echo Copying scripts and documentation...

REM Root scripts
copy /Y SETUP.bat "%PACKAGE_DIR%\" >nul
copy /Y START.bat "%PACKAGE_DIR%\" >nul
copy /Y STOP.bat "%PACKAGE_DIR%\" >nul
if exist REINSTALL.bat copy /Y REINSTALL.bat "%PACKAGE_DIR%\" >nul

REM Documentation
copy /Y INSTALL_GUIDE.md "%PACKAGE_DIR%\docs\" >nul
copy /Y USER_GUIDE.md "%PACKAGE_DIR%\docs\" >nul 2>nul
copy /Y TROUBLESHOOTING.md "%PACKAGE_DIR%\docs\" >nul
copy /Y README.md "%PACKAGE_DIR%\" >nul 2>nul

REM Database documentation
copy /Y SQLITE_IMPLEMENTED.md "%PACKAGE_DIR%\docs\" >nul 2>nul
copy /Y SQLALCHEMY_COMPLETE.md "%PACKAGE_DIR%\docs\" >nul 2>nul
copy /Y ALEMBIC_GUIDE.md "%PACKAGE_DIR%\docs\" >nul 2>nul

echo [OK] Scripts and documentation copied

REM ============================================================
REM Create README.txt
REM ============================================================

echo.
echo Creating README.txt...

(
echo ============================================================
echo Data Validation UX - Deployment Package
echo ============================================================
echo.
echo QUICK START
echo -----------
echo.
echo 1. Install Python 3.11+ from installers\python-3.11.x-amd64.exe
echo    IMPORTANT: Check "Add Python to PATH" during installation
echo.
echo 2. Install Node.js 20.x+ from installers\node-v20.x.x-x64.msi
echo.
echo 3. Extract this package to C:\DataValidationUX\
echo    (Avoid paths with spaces^)
echo.
echo 4. Double-click SETUP.bat
echo    (This will install all dependencies - takes 5-10 minutes^)
echo.
echo 5. Double-click START.bat
echo    (Wait for servers to start, then open http://localhost:3000^)
echo.
echo.
echo DOCUMENTATION
echo -------------
echo.
echo - docs\INSTALL_GUIDE.md - Complete installation guide
echo - docs\USER_GUIDE.md - How to use the application
echo - docs\TROUBLESHOOTING.md - Common issues and solutions
echo.
echo.
echo SYSTEM REQUIREMENTS
echo -------------------
echo.
echo - Windows 10/11 (64-bit^)
echo - 4 GB RAM (8 GB recommended^)
echo - 2 GB free disk space
echo - Internet connection (for initial setup^)
echo.
echo.
echo PACKAGE CONTENTS
echo ----------------
echo.
echo installers\         - Python and Node.js installers
echo application\        - Application source code
echo   backend\          - Python backend
echo   frontend\         - React frontend
echo docs\               - Documentation
echo SETUP.bat           - Installation script
echo START.bat           - Start application
echo STOP.bat            - Stop application
echo.
echo.
echo INSTALLATION TIME
echo -----------------
echo.
echo - Python installation: 2 minutes
echo - Node.js installation: 2 minutes
echo - Dependency installation: 5-10 minutes
echo - Total: 10-15 minutes
echo.
echo.
echo SUPPORT
echo -------
echo.
echo If you encounter issues:
echo 1. Check docs\TROUBLESHOOTING.md
echo 2. Verify Python and Node.js are installed correctly:
echo    - Open Command Prompt
echo    - Type: python --version
echo    - Type: node --version
echo 3. Review error messages in the Command Prompt window
echo.
echo.
echo ============================================================
echo For detailed instructions, see docs\INSTALL_GUIDE.md
echo ============================================================
) > "%PACKAGE_DIR%\README.txt"

echo [OK] README.txt created

REM ============================================================
REM Create installer download instructions
REM ============================================================

echo.
echo Creating installer download instructions...

(
echo ============================================================
echo Required Installers
echo ============================================================
echo.
echo Please download the following installers and place them
echo in the installers\ folder:
echo.
echo 1. Python 3.11 or higher (64-bit^)
echo    Download: https://www.python.org/downloads/
echo    File: python-3.11.x-amd64.exe
echo    Size: ~30 MB
echo.
echo 2. Node.js 20.x LTS or higher (64-bit^)
echo    Download: https://nodejs.org/
echo    File: node-v20.x.x-x64.msi
echo    Size: ~35 MB
echo.
echo.
echo DIRECT DOWNLOAD LINKS (as of 2024^)
echo -------------------------------------
echo.
echo Python 3.11:
echo https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe
echo.
echo Node.js 20.x LTS:
echo https://nodejs.org/dist/v20.11.0/node-v20.11.0-x64.msi
echo.
echo.
echo OPTIONAL: Git for Windows (if version control needed^)
echo https://git-scm.com/download/win
echo File: Git-2.x.x-64-bit.exe
echo Size: ~50 MB
echo.
echo.
echo After downloading:
echo 1. Place installers in the installers\ folder
echo 2. Your package is ready to distribute
echo.
echo ============================================================
) > "%PACKAGE_DIR%\installers\DOWNLOAD_INSTRUCTIONS.txt"

echo [OK] Download instructions created

REM ============================================================
REM Create batch file to start from package directory
REM ============================================================

echo.
echo Adjusting batch files for package structure...

REM Create wrapper scripts that work from package root
(
echo @echo off
echo cd application
echo call ..\SETUP.bat
echo cd ..
) > "%PACKAGE_DIR%\SETUP-wrapper.bat"

(
echo @echo off
echo cd application
echo call ..\START.bat
echo cd ..
) > "%PACKAGE_DIR%\START-wrapper.bat"

(
echo @echo off
echo cd application
echo call ..\STOP.bat
echo cd ..
) > "%PACKAGE_DIR%\STOP-wrapper.bat"

echo [OK] Wrapper scripts created

REM ============================================================
REM Create .gitignore for package
REM ============================================================

(
echo # Package-specific ignores
echo application/backend/__pycache__/
echo application/backend/*.db
echo application/backend/*.db-*
echo application/backend/temp_uploads/*
echo !application/backend/temp_uploads/.gitkeep
echo application/backend/jobs_data/*.json
echo application/backend/jobs_data/*.json.migrated
echo application/frontend/node_modules/
echo application/frontend/dist/
echo application/frontend/package-lock.json
echo *.log
) > "%PACKAGE_DIR%\.gitignore"

REM ============================================================
REM Create package metadata
REM ============================================================

echo.
echo Creating package metadata...

(
echo Package: Data Validation UX
echo Version: 1.0.0
echo Created: %date% %time%
echo.
echo Contents:
echo - Backend: Python 3.11+ / FastAPI / SQLAlchemy
echo - Frontend: Node.js 20.x+ / React / Vite
echo - Database: SQLite with Alembic migrations
echo.
echo Package Size:
) > "%PACKAGE_DIR%\PACKAGE_INFO.txt"

REM Calculate package size
for /f "tokens=3" %%a in ('dir /s "%PACKAGE_DIR%" ^| find "bytes"') do set SIZE=%%a
echo - Application: %SIZE% bytes >> "%PACKAGE_DIR%\PACKAGE_INFO.txt"
echo.
echo Ready for distribution! >> "%PACKAGE_DIR%\PACKAGE_INFO.txt"

echo [OK] Package metadata created

REM ============================================================
REM Create ZIP archive (requires 7-Zip or similar)
REM ============================================================

echo.
echo Creating ZIP archive...

REM Check if 7-Zip is available
where 7z >nul 2>&1
if errorlevel 1 (
    echo.
    echo [INFO] 7-Zip not found - skipping ZIP creation
    echo.
    echo To create ZIP manually:
    echo   1. Right-click "%PACKAGE_DIR%" folder
    echo   2. Select "Send to" ^> "Compressed (zipped^) folder"
    echo   3. Rename to "%PACKAGE_NAME%.zip"
    echo.
) else (
    7z a -tzip "%PACKAGE_NAME%.zip" "%PACKAGE_DIR%\*" -mx9 >nul
    if errorlevel 1 (
        echo [ERROR] Failed to create ZIP archive
    ) else (
        echo [OK] ZIP archive created: %PACKAGE_NAME%.zip
    )
)

REM ============================================================
REM Summary
REM ============================================================

echo.
echo ============================================================
echo Package Creation Complete!
echo ============================================================
echo.
echo Package Directory: %PACKAGE_DIR%\
echo.
echo NEXT STEPS:
echo.
echo 1. Download required installers:
echo    - See %PACKAGE_DIR%\installers\DOWNLOAD_INSTRUCTIONS.txt
echo    - Place installers in %PACKAGE_DIR%\installers\
echo.
echo 2. Test package locally:
echo    - Run %PACKAGE_DIR%\SETUP.bat
echo    - Verify installation works
echo.
echo 3. Create ZIP archive (if not auto-created^):
echo    - Right-click %PACKAGE_DIR% folder
echo    - Send to ^> Compressed (zipped^) folder
echo.
echo 4. Distribute package:
echo    - Share ZIP file via email, cloud, or USB
echo    - Include installers in package
echo    - Total size with installers: ~150-200 MB
echo.
echo.
echo PACKAGE CONTENTS:
echo   - Application source code
echo   - Setup and startup scripts
echo   - Documentation
echo   - Installation guide
echo.
echo NOT INCLUDED (must download separately^):
echo   - Python installer (~30 MB^)
echo   - Node.js installer (~35 MB^)
echo.
echo ============================================================
echo.

pause
