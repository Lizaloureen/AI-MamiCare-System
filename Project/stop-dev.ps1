# Stop all MamiCare development services

Write-Host "🛑 Stopping MamiCare Development Services..." -ForegroundColor Yellow
Write-Host ""

# Function to stop processes by window title
function Stop-ProcessByWindowTitle {
    param([string]$TitlePattern)
    
    $processes = Get-Process | Where-Object { $_.MainWindowTitle -like "*$TitlePattern*" }
    
    if ($processes) {
        foreach ($proc in $processes) {
            Write-Host "   Stopping: $($proc.MainWindowTitle)" -ForegroundColor Gray
            Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
        }
        return $true
    }
    return $false
}

# Stop MongoDB
Write-Host "🍃 Stopping MongoDB..." -ForegroundColor Cyan
$mongoStopped = Stop-ProcessByWindowTitle "mongod"
if (-not $mongoStopped) {
    # Try to stop by process name
    $mongoProcs = Get-Process -Name "mongod" -ErrorAction SilentlyContinue
    if ($mongoProcs) {
        Stop-Process -Name "mongod" -Force -ErrorAction SilentlyContinue
        Write-Host "   ✓ MongoDB stopped" -ForegroundColor Green
    } else {
        Write-Host "   No MongoDB process found" -ForegroundColor Gray
    }
} else {
    Write-Host "   ✓ MongoDB stopped" -ForegroundColor Green
}

# Stop Backend (Python/Uvicorn)
Write-Host "🐍 Stopping Backend..." -ForegroundColor Cyan
$backendStopped = Stop-ProcessByWindowTitle "MamiCare - MongoDB + Backend"
if (-not $backendStopped) {
    # Try to stop Python processes on port 8000
    $pythonProcs = Get-Process -Name "python" -ErrorAction SilentlyContinue
    if ($pythonProcs) {
        foreach ($proc in $pythonProcs) {
            $connections = netstat -ano | Select-String ":8000" | Select-String "LISTENING"
            if ($connections -match $proc.Id) {
                Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
                Write-Host "   ✓ Backend stopped" -ForegroundColor Green
            }
        }
    } else {
        Write-Host "   No Backend process found" -ForegroundColor Gray
    }
} else {
    Write-Host "   ✓ Backend stopped" -ForegroundColor Green
}

# Stop Frontend (Node/Vite)
Write-Host "⚛️  Stopping Frontend..." -ForegroundColor Cyan
$frontendStopped = Stop-ProcessByWindowTitle "MamiCare - React Frontend"
if (-not $frontendStopped) {
    # Try to stop Node processes on port 5173
    $nodeProcs = Get-Process -Name "node" -ErrorAction SilentlyContinue
    if ($nodeProcs) {
        foreach ($proc in $nodeProcs) {
            $connections = netstat -ano | Select-String ":5173" | Select-String "LISTENING"
            if ($connections -match $proc.Id) {
                Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
                Write-Host "   ✓ Frontend stopped" -ForegroundColor Green
            }
        }
    } else {
        Write-Host "   No Frontend process found" -ForegroundColor Gray
    }
} else {
    Write-Host "   ✓ Frontend stopped" -ForegroundColor Green
}

Write-Host ""
Write-Host "✅ All services stopped!" -ForegroundColor Green
Write-Host ""
Write-Host "Press any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
