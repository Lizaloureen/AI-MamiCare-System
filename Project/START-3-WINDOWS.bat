@echo off
echo ===============================================================
echo.
echo  MamiCare v3 - Multi-Window Deployment
echo  MongoDB + FastAPI Backend + React Frontend
echo.
echo ===============================================================
echo.
echo [DEPLOY] Launching services in separate windows...
echo.
echo [INFO] This will open 3 windows:
echo    [WINDOW 1] MongoDB Database Server
echo    [WINDOW 2] FastAPI Backend Server
echo    [WINDOW 3] Frontend Development Server
echo.
echo [START] Starting deployment...

REM Start the multi-window PowerShell script
powershell.exe -ExecutionPolicy Bypass -File "%~dp0start-3-windows.ps1"

echo.
echo [SUCCESS] Deployment complete! Check the opened windows.
echo.
pause