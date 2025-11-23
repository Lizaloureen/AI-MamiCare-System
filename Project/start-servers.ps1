# Quick server launcher - no installs, just starts MongoDB + FastAPI + Vite
# Use this after running setup.ps1 at least once

[CmdletBinding()]
param(
    [string]$MongoExe = "",
    [string]$MongoDbPath = "$env:USERPROFILE\data\mongodb",
    [switch]$SkipFrontend
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Write-Info {
    param([string]$Message)
    Write-Host "[info] $Message"
}

function Resolve-MongoPath {
    param([string]$Provided)

    if ($Provided -and $Provided.Trim() -ne "") {
        if (-not (Test-Path $Provided)) {
            throw "MongoDB executable '$Provided' not found."
        }
        return $Provided
    }

    $cmd = Get-Command mongod -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }

    $candidates = @(
        "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe",
        "C:\Program Files\MongoDB\Server\5.0\bin\mongod.exe"
    )

    foreach ($c in $candidates) {
        if (Test-Path $c) {
            return $c
        }
    }

    return ""
}

try {
    $ScriptDir   = Split-Path -Parent $MyInvocation.MyCommand.Path
    $ProjectRoot = $ScriptDir
    $ClientDir   = Join-Path $ProjectRoot "Project\client"
    $LogDir      = Join-Path $ProjectRoot ".logs"
    $VenvPython  = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

    if (-not (Test-Path $LogDir)) {
        New-Item -ItemType Directory -Path $LogDir | Out-Null
    }

    # Check if venv exists
    if (-not (Test-Path $VenvPython)) {
        throw "Virtual environment not found. Run .\setup.ps1 first."
    }

    # Start MongoDB
    $MongoPath = Resolve-MongoPath -Provided $MongoExe
    if ($MongoPath) {
        if (Get-Process mongod -ErrorAction SilentlyContinue) {
            Write-Info "MongoDB already running."
        }
        else {
            Write-Step "Starting MongoDB"
            $logFile = Join-Path $LogDir "mongod.log"
            $mongoArgs = @(
                "--dbpath", "`"$MongoDbPath`"",
                "--port", "27017",
                "--logpath", "`"$logFile`""
            )
            Start-Process -FilePath $MongoPath -ArgumentList $mongoArgs -WindowStyle Hidden
            Write-Info "MongoDB started (log: $logFile)"
        }
    }
    else {
        Write-Warning "MongoDB not found. Start it manually."
    }

    # Start FastAPI
    Write-Step "Starting FastAPI (uvicorn)"
    $uvicornLog = Join-Path $LogDir "uvicorn.log"
    $arguments = "-m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload"
    
    Start-Process -FilePath $VenvPython `
                  -ArgumentList $arguments `
                  -WorkingDirectory $ProjectRoot `
                  -RedirectStandardOutput $uvicornLog `
                  -RedirectStandardError $uvicornLog `
                  -WindowStyle Hidden | Out-Null
    
    Write-Info "FastAPI started (log: $uvicornLog)"

    # Start Frontend
    if (-not $SkipFrontend.IsPresent) {
        if (Test-Path $ClientDir) {
            Write-Step "Starting Vite frontend"
            $viteLog = Join-Path $LogDir "vite.log"
            
            Start-Process -FilePath "npm" `
                          -ArgumentList "run dev" `
                          -WorkingDirectory $ClientDir `
                          -RedirectStandardOutput $viteLog `
                          -RedirectStandardError $viteLog `
                          -WindowStyle Hidden | Out-Null
            
            Write-Info "Vite started (log: $viteLog)"
        }
        else {
            Write-Warning "Frontend directory not found at $ClientDir"
        }
    }

    Write-Host ""
    Write-Host "✅ All servers started!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Services:"
    Write-Host "  MongoDB : mongodb://127.0.0.1:27017/mamicare"
    Write-Host "  FastAPI : http://localhost:8000"
    Write-Host "  API Docs: http://localhost:8000/docs"
    Write-Host "  Frontend: http://localhost:5173"
    Write-Host ""
    Write-Host "Logs are in: $LogDir"
    Write-Host ""
    Write-Host "To stop servers, run: .\stop-dev.ps1"
}
catch {
    Write-Host ""
    Write-Host "[error] Failed to start servers: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
