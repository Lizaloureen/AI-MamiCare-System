# MongoDB Standalone Launcher
Write-Host '🗄️ MongoDB Server Launcher' -ForegroundColor Cyan
Write-Host '================================' -ForegroundColor Cyan
Write-Host ''

$mongoPath = "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe"
$dataPath = "C:\data\db"

# Ensure data directory exists
if (-not (Test-Path $dataPath)) {
    Write-Host '📁 Creating MongoDB data directory...' -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $dataPath -Force | Out-Null
    Write-Host '✅ Data directory created' -ForegroundColor Green
}

# Check if MongoDB executable exists
if (-not (Test-Path $mongoPath)) {
    Write-Host '❌ MongoDB not found at:' -ForegroundColor Red
    Write-Host "   $mongoPath" -ForegroundColor Red
    Write-Host ''
    Write-Host '💡 Please install MongoDB 8.2 Community Server' -ForegroundColor Cyan
    Read-Host 'Press Enter to exit'
    exit 1
}

# Start MongoDB
Write-Host '🚀 Starting MongoDB Server...' -ForegroundColor Green
Write-Host "📍 Database Path: $dataPath" -ForegroundColor Yellow
Write-Host "🌐 Port: 27017" -ForegroundColor Yellow
Write-Host "🔗 Connection: mongodb://localhost:27017" -ForegroundColor Yellow
Write-Host ''
Write-Host '⚠️ Press Ctrl+C to stop MongoDB' -ForegroundColor Yellow
Write-Host ''

try {
    & $mongoPath --dbpath $dataPath --port 27017 --bind_ip 127.0.0.1
} catch {
    Write-Host '❌ Failed to start MongoDB:' -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Read-Host 'Press Enter to exit'
}