# FastAPI Backend Standalone Launcher
Write-Host '⚡ FastAPI Backend Launcher' -ForegroundColor Cyan
Write-Host '============================' -ForegroundColor Cyan
Write-Host ''

$projectRoot = "C:\Users\ADMIN\Downloads\Project"
$backendPath = "$projectRoot\backend"

# Check if backend directory exists
if (-not (Test-Path $backendPath)) {
    Write-Host '❌ Backend directory not found:' -ForegroundColor Red
    Write-Host "   $backendPath" -ForegroundColor Red
    Read-Host 'Press Enter to exit'
    exit 1
}

# Change to backend directory
Set-Location $backendPath
Write-Host "📍 Working Directory: $backendPath" -ForegroundColor Yellow

# Check Python
Write-Host '🐍 Checking Python...' -ForegroundColor Cyan
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host '❌ Python not found' -ForegroundColor Red
    Write-Host '💡 Please install Python 3.8 or later' -ForegroundColor Cyan
    Read-Host 'Press Enter to exit'
    exit 1
}

# Check dependencies
Write-Host '📦 Checking dependencies...' -ForegroundColor Cyan
try {
    python -c "import uvicorn, fastapi, motor, pymongo" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host '✅ All dependencies found' -ForegroundColor Green
    } else {
        throw
    }
} catch {
    Write-Host '⚠️ Installing missing dependencies...' -ForegroundColor Yellow
    pip install fastapi uvicorn motor pymongo sentence-transformers faiss-cpu python-multipart aiofiles
    Write-Host '✅ Dependencies installed' -ForegroundColor Green
}

# Start FastAPI
Write-Host ''
Write-Host '🚀 Starting FastAPI Backend Server...' -ForegroundColor Green
Write-Host "🌐 Port: 8000" -ForegroundColor Yellow
Write-Host "🔗 API URL: http://localhost:8000" -ForegroundColor Yellow  
Write-Host "📋 API Docs: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "🔄 Auto-reload: Enabled" -ForegroundColor Yellow
Write-Host ''
Write-Host '⚠️ Press Ctrl+C to stop the server' -ForegroundColor Yellow
Write-Host ''

try {
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
} catch {
    Write-Host '❌ Failed to start FastAPI server:' -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Read-Host 'Press Enter to exit'
}