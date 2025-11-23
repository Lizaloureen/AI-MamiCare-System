# Backend + MongoDB Startup Script
Write-Host "═══════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  MongoDB + FastAPI Backend" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Get project root
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

# MongoDB setup
$mongoDataPath = Join-Path $ProjectRoot "data\db"
if (-not (Test-Path $mongoDataPath)) {
    Write-Host "Creating MongoDB data directory..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $mongoDataPath -Force | Out-Null
}

# Find MongoDB executable
$mongoPath = $null
$possiblePaths = @(
    "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe",
    "C:\Program Files\MongoDB\Server\8.0\bin\mongod.exe",
    "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe",
    "C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe",
    "C:\Program Files\MongoDB\Server\5.0\bin\mongod.exe"
)

foreach ($path in $possiblePaths) {
    if (Test-Path $path) {
        $mongoPath = $path
        break
    }
}

if (-not $mongoPath) {
    $mongoPath = (Get-Command mongod -ErrorAction SilentlyContinue).Source
}

if (-not $mongoPath) {
    Write-Host "❌ MongoDB not found!" -ForegroundColor Red
    Write-Host "Please install MongoDB or add it to PATH" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Start MongoDB
Write-Host "🍃 Starting MongoDB..." -ForegroundColor Green
$mongoJob = $null

$mongoJob = Start-Job -ScriptBlock {
    param($mongoExe, $dataPath)
    & $mongoExe --dbpath $dataPath --port 27017
} -ArgumentList $mongoPath, $mongoDataPath

if ($mongoJob) {
    Write-Host "✓ MongoDB started" -ForegroundColor Green
    Start-Sleep -Seconds 3
} else {
    Write-Host "❌ Failed to start MongoDB" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Start Backend
Write-Host "🐍 Starting FastAPI Backend..." -ForegroundColor Green
$backendPath = Join-Path $ProjectRoot "backend"
Set-Location $backendPath

# Check for virtual environment
if (Test-Path ".venv\Scripts\Activate.ps1") {
    & .\.venv\Scripts\Activate.ps1
} elseif (Test-Path "venv\Scripts\Activate.ps1") {
    & .\venv\Scripts\Activate.ps1
}

# Install dependencies if needed
$uvicornCheck = python -m uvicorn --version 2>&1
if ($LASTEXITCODE -ne 0) {
    pip install -r requirements.txt
}

Write-Host "Backend URL: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""

# Start uvicorn - simplified without complex try-catch
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Cleanup when done
if ($mongoJob) {
    Write-Host "Stopping MongoDB..." -ForegroundColor Yellow
    Stop-Job -Job $mongoJob -ErrorAction SilentlyContinue
    Remove-Job -Job $mongoJob -ErrorAction SilentlyContinue
    Write-Host "✓ MongoDB stopped" -ForegroundColor Green
}

Write-Host "Script completed."