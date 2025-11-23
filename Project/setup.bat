@echo off
REM MamiCare Setup - Double-click to run
REM This batch file launches the PowerShell setup script

echo ========================================
echo    MamiCare Setup Launcher
echo ========================================
echo.

REM Check if PowerShell is available
powershell -Command "exit 0" >nul 2>&1
if errorlevel 1 (
    echo ERROR: PowerShell is not available on this system.
    echo Please install PowerShell or run setup.ps1 manually.
    pause
    exit /b 1
)

REM Get the directory where this batch file is located
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo Launching MamiCare setup script...
echo This will:
echo   - Create Python virtual environment
echo   - Install dependencies
echo   - Download and process datasets
echo   - Train ML models
echo   - Build RAG index
echo   - Launch MongoDB, FastAPI, and Frontend
echo.
echo Multiple PowerShell windows will open for services.
echo.
pause

REM Run the PowerShell script
powershell -ExecutionPolicy Bypass -File "%~dp0setup.ps1"

if errorlevel 1 (
    echo.
    echo ERROR: Setup script encountered an error.
    echo Please check the error messages above.
    pause
    exit /b 1
) else (
    echo.
    echo Setup completed successfully!
    echo.
    echo Services should be running:
    echo   - MongoDB: mongodb://127.0.0.1:27017/mamicare
    echo   - FastAPI: http://localhost:8000
    echo   - Frontend: http://localhost:5173
    echo.
    echo Check the PowerShell windows that opened for service status.
    echo.
    pause
)

