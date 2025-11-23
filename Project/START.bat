@echo off
REM MamiCare Windows Startup - Simple Version

setlocal enabledelayedexpansion
set "PROJECT_ROOT=%~dp0"
set "VENV_DIR=.venv"
set "LOG_DIR=.logs"
set "VENV_PYTHON=%PROJECT_ROOT%%VENV_DIR%\Scripts\python.exe"

mkdir %LOG_DIR% 2>nul

cls
echo.
echo ====================================================================
echo                 MamiCare - Windows Startup
echo ====================================================================
echo.

if not exist "%VENV_PYTHON%" (
    echo [ERROR] Virtual environment not found!
    echo Run setup.bat or setup.ps1 first
    pause
    exit /b 1
)

echo [OK] Virtual environment found
echo.

REM Check MongoDB
echo [1/3] Checking MongoDB...
tasklist /FI "IMAGENAME eq mongod.exe" 2>NUL | find /I "mongod.exe" >NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] MongoDB is running
) else (
    echo [INFO] MongoDB not running
    set "MONGO_PATH="
    
    REM Check common MongoDB installation paths
    if exist "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe" (
        set "MONGO_PATH=C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe"
    ) else if exist "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" (
        set "MONGO_PATH=C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe"
    ) else if exist "C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe" (
        set "MONGO_PATH=C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe"
    ) else if exist "C:\Program Files\MongoDB\Server\5.0\bin\mongod.exe" (
        set "MONGO_PATH=C:\Program Files\MongoDB\Server\5.0\bin\mongod.exe"
    ) else (
        for /f "delims=" %%i in ('where mongod 2^>nul') do set "MONGO_PATH=%%i"
    )
    
    if "!MONGO_PATH!"=="" (
        echo [INFO] MongoDB not found. Install: choco install mongodb-community
    ) else (
        set "MONGO_DB_PATH=%PROJECT_ROOT%data\db"
        if not exist "!MONGO_DB_PATH!" mkdir "!MONGO_DB_PATH!"
        start /B "MongoDB" "!MONGO_PATH!" --dbpath "!MONGO_DB_PATH!" --port 27017
        timeout /t 2 /nobreak >nul
        echo [OK] MongoDB started
    )
)
echo.

REM Start Backend
echo [2/3] Starting FastAPI Backend (port 8000)...
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I "uvicorn" >NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] Backend already running
) else (
    cd /d "%PROJECT_ROOT%backend"
    start /B "Backend" "%VENV_PYTHON%" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    cd /d "%PROJECT_ROOT%"
    timeout /t 3 /nobreak >nul
    echo [OK] Backend started
)
echo.

REM Start Frontend
echo [3/3] Starting React Frontend (port 5173)...
set "CLIENT_DIR=%PROJECT_ROOT%Project\client"

if not exist "%CLIENT_DIR%" (
    echo [ERROR] Frontend directory not found
) else (
    if not exist "%CLIENT_DIR%\node_modules" (
        echo [INFO] Installing npm packages - wait about 1 minute...
        cd /d "%CLIENT_DIR%"
        call npm install
        cd /d "%PROJECT_ROOT%"
        echo [OK] npm packages installed
    )
    
    REM Always open frontend in a new visible window
    echo [INFO] Opening React frontend in new window...
    start "MamiCare Frontend" cmd /k "cd /d %CLIENT_DIR% && npm run dev"
    timeout /t 4 /nobreak >nul
    echo [OK] Frontend window opened
)
echo.

echo ====================================================================
echo                    STARTUP COMPLETE
echo ====================================================================
echo.
echo Services started:
echo   [1] MongoDB     - Background process
echo   [2] Backend     - Background process (port 8000)
echo   [3] Frontend    - VISIBLE window should have opened (port 5173)
echo.
echo If frontend window didn't open or you see errors:
echo   Option 1: Open Task Manager and kill any node.exe processes
echo   Option 2: Run this in Command Prompt:
echo     cd "%CLIENT_DIR%" && npm run dev
echo   Option 3: Check if Node.js is installed: node --version
echo.
echo OPEN BROWSER: http://localhost:5173/companion
echo API DOCS:     http://localhost:8000/docs
echo STOP ALL:     taskkill /F /IM python.exe /IM node.exe /IM mongod.exe
echo.
pause
