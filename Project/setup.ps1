[CmdletBinding()]
param(
    [string]$Python = "python",
    [string]$VenvDir = ".venv",
    [string]$MongoExe = "",
    [string]$MongoDbPath = "$env:USERPROFILE\data\mongodb",
    [switch]$SkipFrontend,
    [switch]$SkipLaunch
)

$ErrorActionPreference = "Stop"

# ----------------------
# Helper functions
# ----------------------

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Write-Info {
    param([string]$Message)
    Write-Host "[info] $Message"
}

function Write-Warn {
    param([string]$Message)
    Write-Warning $Message
}

function Ensure-Command {
    param(
        [string]$Command,
        [string]$FriendlyName
    )
    if (-not (Get-Command $Command -ErrorAction SilentlyContinue)) {
        throw "Unable to execute '$Command'. Install $FriendlyName or provide an override."
    }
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
        "C:\Program Files\MongoDB\Server\8.2\bin\mongod.exe",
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

function Start-Mongo {
    param(
        [string]$MongoBin,
        [string]$DbPath
    )

    if (Get-Process mongod -ErrorAction SilentlyContinue) {
        Write-Info "MongoDB already running; skipping launch."
        return
    }

    Write-Step "Launching MongoDB server in new window"

    $args = @(
        "--dbpath", "`"$DbPath`"",
        "--port", "27017"
    )

    try {
        Start-Process -FilePath $MongoBin `
                      -ArgumentList $args
        Write-Info "MongoDB launched in new window (port 27017)."
    }
    catch {
        Write-Warn "Failed to launch MongoDB. Start it manually with:"
        Write-Warn "  `"$MongoBin`" --dbpath `"$DbPath`" --port 27017"
    }
}

function Start-Uvicorn {
    param(
        [string]$VenvPython,
        [string]$ProjectRoot
    )

    Write-Step "Launching FastAPI (uvicorn) in new window"

    $arguments = "-m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload"

    Start-Process -FilePath $VenvPython `
                  -ArgumentList $arguments `
                  -WorkingDirectory $ProjectRoot `
                  -NoNewWindow:$false

    Write-Info "FastAPI launched in new window (port 8000)."
}

function Start-Frontend {
    param(
        [string]$ClientDir,
        [switch]$SkipFrontendFlag
    )

    if ($SkipFrontendFlag.IsPresent) {
        Write-Warn "Frontend launch skipped (--SkipFrontend)."
        return
    }

    if (-not (Test-Path $ClientDir)) {
        Write-Warn "Frontend directory not found at $ClientDir; skipping launch."
        return
    }

    Write-Step "Launching Vite frontend dev server in new window"

    Start-Process -FilePath "cmd.exe" `
                  -ArgumentList "/k npm run dev" `
                  -WorkingDirectory $ClientDir

    Write-Info "Vite dev server launched in new window (port 5173)."
    Write-Info "Check the Vite window for startup status and errors."
}

# ----------------------
# Main script
# ----------------------

try {
    $ScriptDir   = Split-Path -Parent $MyInvocation.MyCommand.Path
    $ProjectRoot = $ScriptDir
    $ClientDir   = Join-Path $ProjectRoot "Project\client"
    $LogDir      = Join-Path $ProjectRoot ".logs"

    if (-not (Test-Path $LogDir)) {
        New-Item -ItemType Directory -Path $LogDir | Out-Null
    }

    Write-Step "Verifying Python launcher ($Python)"
    Ensure-Command -Command $Python -FriendlyName "Python"

    Write-Step "Creating or updating virtual environment ($VenvDir)"
    $VenvPath = Join-Path $ProjectRoot $VenvDir
    if (-not (Test-Path $VenvPath)) {
        & $Python -m venv $VenvPath
    }
    else {
        Write-Info "Virtual environment already exists."
    }

    $VenvPython = Join-Path $VenvPath "Scripts\python.exe"
    $VenvPip    = Join-Path $VenvPath "Scripts\pip.exe"

    if (-not (Test-Path $VenvPython)) {
        throw "Virtual environment appears corrupted (missing $VenvPython)."
    }

    Write-Step "Upgrading pip and installing backend requirements"
    & $VenvPip install --upgrade pip
    & $VenvPip install -r (Join-Path $ProjectRoot "backend\requirements.txt")

    Write-Step "Running dataset bootstrap"
    $DataScript = Join-Path $ProjectRoot "backend\app\data\download_data.py"
    if (Test-Path $DataScript) {
        & $VenvPython $DataScript
    }
    else {
        Write-Warn "Dataset bootstrap script not found; skipping."
    }

    Write-Step "Building RAG index (required for context-aware responses)"
    try {
        & $VenvPython -m backend.app.rag.build_index
        Write-Info "RAG index built successfully."
    }
    catch {
        Write-Warn "Failed to build RAG index. Ensure knowledge-base documents exist in backend/app/data/documents/"
        Write-Warn "The system will still work but may have limited contextual responses."
    }

    Write-Step "Validating backend modules"
    try {
        & $VenvPython -c "from backend.app.services.response_templates import compose_empathetic_reply, build_follow_up_question; print('OK')" | Out-Null
        Write-Info "Backend modules validated (response templates, follow-up questions)."
    }
    catch {
        Write-Warn "Backend module validation failed. There may be import issues."
    }

    Write-Step "Ensuring MongoDB data directory exists"
    if (-not (Test-Path $MongoDbPath)) {
        New-Item -ItemType Directory -Path $MongoDbPath -Force | Out-Null
    }

    $MongoPath = Resolve-MongoPath -Provided $MongoExe
    if (-not $MongoPath) {
        Write-Warn "MongoDB executable not found. Start MongoDB manually before using the API."
    }

    if (-not $SkipLaunch.IsPresent) {
        if ($MongoPath) {
            Start-Mongo -MongoBin $MongoPath -DbPath $MongoDbPath
        }

        Start-Uvicorn -VenvPython $VenvPython -ProjectRoot $ProjectRoot

        Start-Frontend -ClientDir $ClientDir -SkipFrontendFlag:$SkipFrontend
    }
    else {
        Write-Warn "Server launch skipped (--SkipLaunch). Use manual commands to start services."
    }

    Write-Host ""
    Write-Host "All setup steps completed." -ForegroundColor Green
    Write-Host ""
    Write-Host "New Features Activated:"
    Write-Host "  * Masakhane multilingual translation (en/sw/ki)"
    Write-Host "  * Context-aware follow-up questions"
    Write-Host "  * Session-aware conversation memory"
    Write-Host "  * Enhanced safety crisis detection"
    Write-Host ""
    Write-Host "Services (when started):"
    Write-Host "  MongoDB : mongodb://127.0.0.1:27017/mamicare"
    Write-Host "  FastAPI : http://localhost:8000 (REST API + Swagger UI at /docs)"
    Write-Host "  Frontend: http://localhost:5173 (React app)"
    Write-Host ""
    Write-Host "First-Time Tips:"
    Write-Host "  * API will build RAG index on first startup (~2-3 minutes)"
    Write-Host "  * Language selector available in frontend (English, Swahili, Kikuyu)"
    Write-Host "  * All responses end with context-aware follow-up questions"
    Write-Host ""
    Write-Host "Re-run .\setup.ps1 after dependency or knowledge-base changes."
    Write-Host ""
    Write-Host "Press any key to close this window..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}
catch {
    Write-Host ""
    Write-Host "[error] Setup failed: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.InvocationInfo.PositionMessage) {
        Write-Host $_.InvocationInfo.PositionMessage
    }
    Write-Host ""
    Write-Host "Press any key to exit..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}
finally {
    Write-Host ""
}
