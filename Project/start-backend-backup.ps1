# Backend + MongoDB Startup Script

$Host.UI.RawUI.WindowTitle = "MamiCare - MongoDB + Backend"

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
    # Try to find in PATH
    $mongoPath = (Get-Command mongod -ErrorAction SilentlyContinue).Source
}

if (-not $mongoPath) {
    Write-Host "❌ MongoDB not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install MongoDB from: https://www.mongodb.com/try/download/community" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Or if MongoDB is installed, add it to your PATH." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# Start MongoDB
Write-Host "🍃 Starting MongoDB..." -ForegroundColor Green
Write-Host "   Path: $mongoPath" -ForegroundColor Gray
Write-Host "   Data: $mongoDataPath" -ForegroundColor Gray
Write-Host "   Port: 27017" -ForegroundColor Gray

try {
    $mongoJob = Start-Job -ScriptBlock {
        param($mongoExe, $dataPath)
        & $mongoExe --dbpath $dataPath --port 27017
    } -ArgumentList $mongoPath, $mongoDataPath
    
    Write-Host "✓ MongoDB started (Job ID: $($mongoJob.Id))" -ForegroundColor Green
    Write-Host "  Connection: mongodb://localhost:27017" -ForegroundColor Cyan
    Write-Host ""
}
catch {
    Write-Host "❌ Failed to start MongoDB: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

Start-Sleep -Seconds 3

# Start Backend
Write-Host "🐍 Starting FastAPI Backend..." -ForegroundColor Green

$backendPath = Join-Path $ProjectRoot "backend"
Set-Location $backendPath

# Check for virtual environment
if (Test-Path ".venv\Scripts\Activate.ps1") {
    Write-Host "   Activating virtual environment..." -ForegroundColor Gray
    & .\.venv\Scripts\Activate.ps1
} elseif (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "   Activating virtual environment..." -ForegroundColor Gray
    & .\venv\Scripts\Activate.ps1
} else {
    Write-Host "   ⚠️  No virtual environment found" -ForegroundColor Yellow
    Write-Host "   Using system Python..." -ForegroundColor Gray
}

# Check if uvicorn is installed
$uvicornCheck = python -m uvicorn --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "   Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
    Write-Host ""
}

Write-Host "   Starting uvicorn server..." -ForegroundColor Gray
Write-Host "   Backend URL: http://localhost:8000" -ForegroundColor Cyan
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "═══════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Start uvicorn
try {
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
}
catch {
    Write-Host ""
    Write-Host "❌ Backend stopped" -ForegroundColor Red
}
finally {
    # Cleanup MongoDB job when backend stops
    if ($mongoJob) {
        Write-Host ""
        Write-Host "Stopping MongoDB..." -ForegroundColor Yellow
        Stop-Job -Job $mongoJob
        Remove-Job -Job $mongoJob
        Write-Host "✓ MongoDB stopped" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
