# Multi-Window MamiCare Deployment Script
# Launches: MongoDB + FastAPI Backend + Frontend

$projectRoot = "C:\Users\ADMIN\Downloads\Project"
$mongoPath = "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe"

Write-Host "[MAMICARE] Starting Multi-Window Deployment..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Function to create data directory if it doesn't exist
function Ensure-DataDirectory {
    $dataPath = "C:\data\db"
    if (-not (Test-Path $dataPath)) {
        Write-Host "[DATA] Creating MongoDB data directory..." -ForegroundColor Yellow
        New-Item -ItemType Directory -Path $dataPath -Force | Out-Null
        Write-Host "[DATA] Directory created: $dataPath" -ForegroundColor Green
    }
}

# Function to check if port is available
function Test-Port {
    param([int]$Port)
    try {
        $connection = New-Object System.Net.Sockets.TcpClient
        $connection.Connect("localhost", $Port)
        $connection.Close()
        return $true
    } catch {
        return $false
    }
}

# Ensure data directory exists
Ensure-DataDirectory

# Window 1: Start MongoDB in separate window
Write-Host "[MONGO] Starting MongoDB in dedicated window..." -ForegroundColor Green
if (Test-Path $mongoPath) {
    $mongoCommand = "Write-Host '[MONGODB] Server Window' -ForegroundColor Cyan; Write-Host 'Port: 27017' -ForegroundColor Yellow; Write-Host 'Data: C:\data\db' -ForegroundColor Yellow; Write-Host ''; & '$mongoPath' --dbpath C:\data\db --port 27017 --bind_ip 127.0.0.1"
    
    Start-Process -FilePath "powershell" -ArgumentList @(
        "-NoExit", 
        "-Command", 
        $mongoCommand
    ) -WindowStyle Normal
    
    Write-Host "[MONGO] MongoDB window launched" -ForegroundColor Green
    Write-Host "[MONGO] Waiting for MongoDB to initialize..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
} else {
    Write-Host "[ERROR] MongoDB not found at: $mongoPath" -ForegroundColor Red
    Write-Host "[ERROR] Please install MongoDB 8.2 first" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Window 2: Start FastAPI Backend in separate window
Write-Host "[BACKEND] Starting FastAPI Backend in dedicated window..." -ForegroundColor Green
$backendScript = @"
Write-Host '[BACKEND] FastAPI Server Window' -ForegroundColor Cyan
Write-Host 'Port: 8000' -ForegroundColor Yellow
Write-Host 'Docs: http://localhost:8000/docs' -ForegroundColor Yellow
Write-Host ''
Set-Location '$projectRoot\backend'

# Check Python and dependencies
try {
    python --version
    Write-Host '[PYTHON] Found and ready' -ForegroundColor Green
} catch {
    Write-Host '[ERROR] Python not found' -ForegroundColor Red
    Read-Host 'Install Python and press Enter'
    exit 1
}

# Install dependencies if needed
Write-Host '[DEPS] Checking dependencies...' -ForegroundColor Yellow
try {
    python -c "import uvicorn, fastapi" 2>`$null
    Write-Host '[DEPS] Dependencies found' -ForegroundColor Green
} catch {
    Write-Host '[DEPS] Installing dependencies...' -ForegroundColor Yellow
    pip install fastapi uvicorn motor pymongo sentence-transformers faiss-cpu
}

# Start the backend
Write-Host '[BACKEND] Starting FastAPI server...' -ForegroundColor Cyan
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@

Start-Process -FilePath "powershell" -ArgumentList @(
    "-NoExit", 
    "-Command", 
    $backendScript
) -WindowStyle Normal

Write-Host "[BACKEND] Backend window launched" -ForegroundColor Green
Start-Sleep -Seconds 2

# Window 3: Start Frontend in separate window (if it exists)
if (Test-Path "$projectRoot\src") {
    Write-Host "[FRONTEND] Starting Frontend in dedicated window..." -ForegroundColor Green
    
    $frontendScript = @"
Write-Host '[FRONTEND] Development Server Window' -ForegroundColor Cyan
Write-Host 'Framework: React + Vite' -ForegroundColor Yellow
Write-Host 'Port: 3000' -ForegroundColor Yellow
Write-Host ''
Set-Location '$projectRoot'

# Check if package.json exists
if (Test-Path 'package.json') {
    Write-Host '[NPM] Installing frontend dependencies...' -ForegroundColor Yellow
    npm install
    Write-Host '[NPM] Starting development server...' -ForegroundColor Cyan
    npm run dev
} else {
    Write-Host '[STATIC] No package.json found - using static server' -ForegroundColor Yellow
    Write-Host '[STATIC] Frontend files are in src/ directory' -ForegroundColor Cyan
    Write-Host '[STATIC] Serving with Python HTTP server on port 3000' -ForegroundColor Cyan
    Set-Location src
    python -m http.server 3000
}
"@
    
    Start-Process -FilePath "powershell" -ArgumentList @(
        "-NoExit", 
        "-Command", 
        $frontendScript
    ) -WindowStyle Normal
    
    Write-Host "[FRONTEND] Frontend window launched" -ForegroundColor Green
} else {
    Write-Host "[WARN] Frontend directory not found, skipping..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[SUCCESS] All services launched in separate windows!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "[STATUS] Service URLs:" -ForegroundColor White
Write-Host "   [MONGO] MongoDB:   http://localhost:27017" -ForegroundColor Yellow
Write-Host "   [API] Backend:    http://localhost:8000" -ForegroundColor Yellow
Write-Host "   [DOCS] API Docs:   http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "   [WEB] Frontend:   http://localhost:3000" -ForegroundColor Yellow
Write-Host ""
Write-Host "[INFO] Each service runs in its own window" -ForegroundColor Cyan
Write-Host "[INFO] Close individual windows to stop services" -ForegroundColor Cyan
Write-Host ""
Read-Host "Press Enter to close this launcher window"