# Multi-Window MamiCare Deployment Script
# Launches: MongoDB + FastAPI Backend + Frontend

$projectRoot = "C:\Users\ADMIN\Downloads\Project"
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

# Function to find MongoDB executable
function Get-MongoPath {
    $paths = @(
        "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\8.0\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\5.0\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\4.4\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\4.2\bin\mongod.exe"
    )
    
    foreach ($path in $paths) {
        if (Test-Path $path) {
            return $path
        }
    }
    return $null
}

# Ensure data directory exists
Ensure-DataDirectory

# Window 1: Start MongoDB
Write-Host "[MONGO] Searching for MongoDB..." -ForegroundColor Yellow
$mongoPath = Get-MongoPath

if ($mongoPath) {
    Write-Host "[MONGO] Found MongoDB at: $mongoPath" -ForegroundColor Green
    Write-Host "[MONGO] Starting MongoDB in dedicated window..." -ForegroundColor Green
    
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
    Write-Host "[ERROR] MongoDB not found in common locations." -ForegroundColor Red
    Write-Host "[ERROR] Please install MongoDB or update this script with the correct path." -ForegroundColor Red
    # We don't exit here, we let the other windows try to open, but warn heavily
    Read-Host "Press Enter to continue anyway (Backend will fail without DB)"
}

# Window 2: Start FastAPI Backend
Write-Host "[BACKEND] Starting FastAPI Backend in dedicated window..." -ForegroundColor Green
$backendScript = @"
Write-Host '[BACKEND] FastAPI Server Window' -ForegroundColor Cyan
Write-Host 'Port: 8000' -ForegroundColor Yellow
Write-Host 'Docs: http://localhost:8000/docs' -ForegroundColor Yellow
Write-Host ''
Set-Location '$projectRoot\backend'

# Check Python
try {
    python --version
    Write-Host '[PYTHON] Found and ready' -ForegroundColor Green
} catch {
    Write-Host '[ERROR] Python not found' -ForegroundColor Red
    Read-Host 'Install Python and press Enter'
    exit 1
}

# Install dependencies
Write-Host '[DEPS] Checking dependencies...' -ForegroundColor Yellow
try {
    python -c "import uvicorn, fastapi, motor, pymongo" 2>`$null
    Write-Host '[DEPS] Core dependencies found' -ForegroundColor Green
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

# Window 3: Start Frontend
Write-Host "[FRONTEND] Searching for Frontend..." -ForegroundColor Yellow

# Check for Project/client first (React/Vite)
if (Test-Path "$projectRoot\Project\client\package.json") {
    Write-Host "[FRONTEND] Found React/Vite project in Project\client" -ForegroundColor Green
    Write-Host "[FRONTEND] Starting Frontend in dedicated window..." -ForegroundColor Green
    
    $frontendScript = @"
Write-Host '[FRONTEND] Development Server Window' -ForegroundColor Cyan
Write-Host 'Framework: React + Vite' -ForegroundColor Yellow
Write-Host 'Port: 5173' -ForegroundColor Yellow
Write-Host ''
Set-Location '$projectRoot\Project\client'

Write-Host '[NPM] Checking dependencies...' -ForegroundColor Yellow
if (-not (Test-Path 'node_modules')) {
    Write-Host '[NPM] Installing dependencies (this may take a moment)...' -ForegroundColor Yellow
    npm install
}

Write-Host '[NPM] Starting development server...' -ForegroundColor Cyan
npm run dev
"@
    
    Start-Process -FilePath "powershell" -ArgumentList @(
        "-NoExit", 
        "-Command", 
        $frontendScript
    ) -WindowStyle Normal
    
    Write-Host "[FRONTEND] Frontend window launched" -ForegroundColor Green

} elseif (Test-Path "$projectRoot\src") {
    # Fallback to src/ (Static/Legacy)
    Write-Host "[FRONTEND] Found src/ directory (Legacy/Static)" -ForegroundColor Yellow
    Write-Host "[FRONTEND] Starting Frontend in dedicated window..." -ForegroundColor Green
    
    $frontendScript = @"
Write-Host '[FRONTEND] Static Server Window' -ForegroundColor Cyan
Write-Host 'Port: 3000' -ForegroundColor Yellow
Write-Host ''
Set-Location '$projectRoot\src'

Write-Host '[STATIC] Serving with Python HTTP server on port 3000' -ForegroundColor Cyan
python -m http.server 3000
"@
    
    Start-Process -FilePath "powershell" -ArgumentList @(
        "-NoExit", 
        "-Command", 
        $frontendScript
    ) -WindowStyle Normal
    
    Write-Host "[FRONTEND] Frontend window launched" -ForegroundColor Green
} else {
    Write-Host "[WARN] No frontend project found (checked Project\client and src)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "[SUCCESS] All services launched in separate windows!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "[STATUS] Service URLs:" -ForegroundColor White
Write-Host "   [MONGO] MongoDB:   http://localhost:27017" -ForegroundColor Yellow
Write-Host "   [API] Backend:    http://localhost:8000" -ForegroundColor Yellow
Write-Host "   [DOCS] API Docs:   http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "   [WEB] Frontend:   http://localhost:5173 (or 3000)" -ForegroundColor Yellow
Write-Host ""
Write-Host "[INFO] Each service runs in its own window" -ForegroundColor Cyan
Write-Host "[INFO] Close individual windows to stop services" -ForegroundColor Cyan
Write-Host ""
Read-Host "Press Enter to close this launcher window"