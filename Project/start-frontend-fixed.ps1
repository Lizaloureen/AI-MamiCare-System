# Frontend Standalone Launcher
Write-Host '🎨 Frontend Development Launcher' -ForegroundColor Cyan
Write-Host '================================' -ForegroundColor Cyan
Write-Host ''

$projectRoot = "C:\Users\ADMIN\Downloads\Project"

# Check if frontend exists
if (Test-Path "$projectRoot\package.json") {
    Write-Host '📦 Node.js project detected' -ForegroundColor Green
    Set-Location $projectRoot
    
    # Check Node.js
    Write-Host '📋 Checking Node.js...' -ForegroundColor Cyan
    try {
        $nodeVersion = node --version 2>&1
        Write-Host "✅ Node.js $nodeVersion" -ForegroundColor Green
    } catch {
        Write-Host '❌ Node.js not found' -ForegroundColor Red
        Write-Host '💡 Please install Node.js from https://nodejs.org' -ForegroundColor Cyan
        Read-Host 'Press Enter to exit'
        exit 1
    }
    
    # Install dependencies
    Write-Host '📦 Installing dependencies...' -ForegroundColor Cyan
    npm install
    
    # Start development server
    Write-Host '🚀 Starting development server...' -ForegroundColor Green
    npm run dev
    
} elseif (Test-Path "$projectRoot\src") {
    Write-Host '📁 Static frontend detected' -ForegroundColor Green
    Write-Host '🐍 Using Python HTTP server...' -ForegroundColor Cyan
    
    Set-Location "$projectRoot\src"
    Write-Host "📍 Serving from: $projectRoot\src" -ForegroundColor Yellow
    Write-Host "🌐 Port: 3000" -ForegroundColor Yellow
    Write-Host "🔗 Frontend URL: http://localhost:3000" -ForegroundColor Yellow
    Write-Host ''
    Write-Host '⚠️ Press Ctrl+C to stop the server' -ForegroundColor Yellow
    Write-Host ''
    
    try {
        python -m http.server 3000
    } catch {
        Write-Host '❌ Failed to start HTTP server' -ForegroundColor Red
        Write-Host '💡 Make sure Python is installed' -ForegroundColor Cyan
        Read-Host 'Press Enter to exit'
    }
    
} else {
    Write-Host '❌ No frontend found' -ForegroundColor Red
    Write-Host '💡 Expected package.json or src/ directory' -ForegroundColor Cyan
    Write-Host "📍 Looking in: $projectRoot" -ForegroundColor Yellow
    Read-Host 'Press Enter to exit'
}