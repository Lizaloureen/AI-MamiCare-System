# MamiCare Development Environment Startup Script
Write-Host "Starting MamiCare Development Environment..." -ForegroundColor Cyan
Write-Host ""

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $ProjectRoot "backend"
$frontendPath = Join-Path $ProjectRoot "Project\client"
$mongoDataPath = Join-Path $ProjectRoot "data\db"

# Create data directory if needed
if (-not (Test-Path $mongoDataPath)) {
    New-Item -ItemType Directory -Path $mongoDataPath -Force | Out-Null
}

# MongoDB path - Updated to use correct MongoDB 8.2 installation
$mongoPath = "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe"

Write-Host ""
Write-Host "Starting services..." -ForegroundColor Yellow
Write-Host ""

# Window 1: MongoDB + Backend
Write-Host "1. Starting MongoDB + Backend in new window..." -ForegroundColor Green

$mongoBackendScript = @"
`$Host.UI.RawUI.WindowTitle = 'MamiCare - MongoDB + Backend'
Write-Host "MongoDB + FastAPI Backend" -ForegroundColor Yellow
Write-Host ""

Write-Host "Starting MongoDB on port 27017..." -ForegroundColor Green
Start-Process -FilePath '$mongoPath' -ArgumentList '--dbpath', '$mongoDataPath', '--port', '27017' -WindowStyle Hidden
Start-Sleep -Seconds 2

Write-Host "MongoDB started" -ForegroundColor Green
Write-Host ""

Write-Host "Starting FastAPI Backend on port 8000..." -ForegroundColor Green
cd '$backendPath'

if (Test-Path '.venv\Scripts\Activate.ps1') {
    . .\.venv\Scripts\Activate.ps1
}

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $mongoBackendScript

Start-Sleep -Seconds 4

# Window 2: Frontend
Write-Host "2. Starting React Frontend in new window..." -ForegroundColor Green

$frontendScript = @"
`$Host.UI.RawUI.WindowTitle = 'MamiCare - React Frontend'
Write-Host "React Frontend" -ForegroundColor Yellow
Write-Host ""

cd '$frontendPath'

if (-not (Test-Path 'node_modules')) {
    Write-Host "Installing npm dependencies..." -ForegroundColor Green
    npm install
}

Write-Host "Starting Vite dev server on port 5173..." -ForegroundColor Green
Write-Host ""
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host ""
Write-Host "All services started!" -ForegroundColor Green
Write-Host ""
Write-Host "Access your app:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
