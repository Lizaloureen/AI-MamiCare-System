@echo off
REM MamiCare Development Environment Startup
REM Double-click this file to start all services

echo.
echo ========================================
echo   MamiCare Development Environment
echo ========================================
echo.

REM Start MongoDB + Backend in one window
echo Starting MongoDB + Backend...
start "MamiCare - MongoDB + Backend" cmd /k "cd /d %~dp0 && powershell -ExecutionPolicy Bypass -File start-backend-simple.ps1"

REM Wait a bit for backend to initialize
timeout /t 5 /nobreak >nul

REM Start Frontend in separate window
echo Starting React Frontend...
start "MamiCare - React Frontend" cmd /k "cd /d %~dp0Project\client && npm run dev"

echo.
echo ========================================
echo   All services are starting!
echo ========================================
echo.
echo Service URLs:
echo   MongoDB:  mongodb://localhost:27017
echo   Backend:  http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo   Frontend: http://localhost:5173
echo.
echo Press any key to close this launcher...
pause >nul
