@echo off
echo ====================================================================
echo BATCH VALIDATION - READY TO RUN
echo ====================================================================
echo.
echo This will validate your Reports folder files:
echo   - 2 source files
echo   - 2 target files
echo   - Generate 2 validation reports
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak > nul
echo.
cd /d C:\MyProjects\DataValidationUX\backend
python batch_validate_folder.py "C:\Users\Siva.Gottumukkala\Downloads\Reports"
echo.
echo ====================================================================
echo Press any key to close...
pause > nul
