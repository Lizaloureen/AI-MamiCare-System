# Frontend Startup Script

$Host.UI.RawUI.WindowTitle = "MamiCare - React Frontend"

Write-Host "═══════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  React Frontend (Vite)" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Get project root and navigate to frontend
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendPath = Join-Path $ProjectRoot "Project\client"

if (-not (Test-Path $frontendPath)) {
    Write-Host "❌ Frontend directory not found!" -ForegroundColor Red
    Write-Host "   Expected: $frontendPath" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

Set-Location $frontendPath

Write-Host "⚛️  Starting React Frontend..." -ForegroundColor Green
Write-Host "   Directory: $frontendPath" -ForegroundColor Gray
Write-Host ""

# Check if node_modules exists
if (-not (Test-Path "node_modules")) {
    Write-Host "📦 Installing dependencies..." -ForegroundColor Yellow
    Write-Host "   This may take a few minutes on first run..." -ForegroundColor Gray
    Write-Host ""
    npm install
    Write-Host ""
}

Write-Host "🚀 Starting Vite dev server..." -ForegroundColor Green
Write-Host "   Frontend URL: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "═══════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Start Vite
try {
    npm run dev
} catch {
    Write-Host ""
    Write-Host "❌ Frontend stopped" -ForegroundColor Red
}

Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
