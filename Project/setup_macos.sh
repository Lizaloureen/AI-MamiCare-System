#!/usr/bin/env bash
# MamiCare macOS bootstrap script. Mirrors setup.ps1 for Unix shells.
# Optimized for seamless macOS setup (Intel & Apple Silicon)

set -euo pipefail

PYTHON="python3"
VENV_DIR=".venv"
MONGO_EXE=""
MONGO_DB_PATH="$HOME/data/mongodb"
SKIP_FRONTEND=false
SKIP_LAUNCH=false

usage() {
    cat <<'EOF'
Usage: ./setup_macos.sh [options]

Options:
  --python PATH           Python launcher to use (default: python3)
  --venv-dir PATH         Virtual environment directory (default: .venv)
  --mongo-exe PATH        Override mongod executable path
  --mongo-db-path PATH    MongoDB data directory (default: ~/data/mongodb)
  --skip-frontend         Do not install or launch the React frontend
  --skip-launch           Skip launching MongoDB, FastAPI, and Vite
  -h, --help              Show this help message
EOF
    exit 0
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --python)
            PYTHON="$2"
            shift 2
            ;;
        --venv-dir)
            VENV_DIR="$2"
            shift 2
            ;;
        --mongo-exe)
            MONGO_EXE="$2"
            shift 2
            ;;
        --mongo-db-path)
            MONGO_DB_PATH="$2"
            shift 2
            ;;
        --skip-frontend)
            SKIP_FRONTEND=true
            shift
            ;;
        --skip-launch)
            SKIP_LAUNCH=true
            shift
            ;;
        -h|--help)
            usage
            ;;
        *)
            printf "Unknown option: %s\n\n" "$1" >&2
            usage
            ;;
    esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
CLIENT_DIR="$PROJECT_ROOT/Project/client"
LOG_DIR="$PROJECT_ROOT/.logs"

# Track service launch status
UVICORN_RUNNING=false
FRONTEND_RUNNING=false

mkdir -p "$LOG_DIR"

log_step() {
    printf '\n==> %s\n' "$1"
}

log_warn() {
    printf '[warn] %s\n' "$1"
}

log_info() {
    printf '[info] %s\n' "$1"
}

recreate_virtualenv() {
    log_step "Recreating virtual environment ($VENV_DIR)"
    rm -rf "$PROJECT_ROOT/$VENV_DIR"
    "$PYTHON" -m venv "$PROJECT_ROOT/$VENV_DIR"
}

ensure_venv_integrity() {
    local pip_path="$PROJECT_ROOT/$VENV_DIR/bin/pip"
    if [[ ! -f "$pip_path" ]]; then
        log_warn "pip script missing inside virtualenv; recreating environment."
        recreate_virtualenv
        return
    fi

    local shebang
    shebang="$(head -n 1 "$pip_path" 2>/dev/null || true)"
    if [[ "$shebang" == \#!* ]]; then
        shebang="${shebang#\#!}"
        if [[ ! -x "$shebang" ]]; then
            log_warn "Virtualenv references missing interpreter ($shebang); recreating environment."
            recreate_virtualenv
        fi
    fi
}

wait_for_http_service() {
    local url="$1"
    local name="$2"
    local attempts=0
    local max_attempts=30

    while true; do
        if curl -fsS "$url" >/dev/null 2>&1; then
            log_info "$name is responding at $url."
            return 0
        fi

        attempts=$((attempts + 1))
        if (( attempts >= max_attempts )); then
            log_warn "$name did not become ready after ${max_attempts}s."
            return 1
        fi
        sleep 1
    done
}

tail_log_if_exists() {
    local log_path="$1"
    if [[ -f "$log_path" ]]; then
        tail -n 40 "$log_path" || true
    else
        log_warn "Log file not found at $log_path."
    fi
}

ensure_seed_assets() {
    local missing=false
    local seeds=(
        "$PROJECT_ROOT/backend/app/data/raw/manual_intent_samples.json"
        "$PROJECT_ROOT/backend/app/data/raw/manual_intent_expanded.json"
        "$PROJECT_ROOT/backend/app/rag/knowledge_base/maternal_physical_discomfort_en.txt"
        "$PROJECT_ROOT/backend/app/rag/knowledge_base/maternal_physical_discomfort_sw.txt"
        "$PROJECT_ROOT/backend/app/rag/knowledge_base/maternal_physical_discomfort_ki.txt"
    )

    for seed in "${seeds[@]}"; do
        if [[ ! -f "$seed" ]]; then
            local rel_path
            rel_path="${seed#$PROJECT_ROOT/}"
            if [[ "$rel_path" == "$seed" ]]; then
                rel_path="$seed"
            fi
            log_warn "Seed content missing: $rel_path"
            missing=true
        fi
    done

    if [[ $missing == true ]]; then
        log_warn "Some curated datasets or knowledge-base files are missing. Restore them before training for full coverage."
    fi
}

run_python_step() {
    local label="$1"
    shift
    log_step "$label"
    if ! "$venv_python" "$@"; then
        printf "error: Step '%s' failed. See the details above.\n" "$label" >&2
        exit 1
    fi
}

ensure_command() {
    local cmd="$1"
    local friendly="$2"
    if ! command -v "$cmd" >/dev/null 2>&1; then
        printf "error: Unable to execute '%s'. Install %s or provide an override.\n" "$cmd" "$friendly" >&2
        exit 1
    fi
}

resolve_mongo_path() {
    local provided="$1"
    if [[ -n "$provided" ]]; then
        if [[ ! -x "$provided" ]]; then
            printf "error: MongoDB executable '%s' not found or not executable.\n" "$provided" >&2
            exit 1
        fi
        echo "$provided"
        return
    fi

    if command -v mongod >/dev/null 2>&1; then
        command -v mongod
        return
    fi

    local candidates=(
        "/usr/local/opt/mongodb-community/bin/mongod"
        "/usr/local/opt/mongodb-community@7.0/bin/mongod"
        "/opt/homebrew/opt/mongodb-community/bin/mongod"
        "/opt/homebrew/opt/mongodb-community@7.0/bin/mongod"
        "/opt/homebrew/opt/mongodb-community@8.2/bin/mongod"
    )

    for candidate in "${candidates[@]}"; do
        if [[ -x "$candidate" ]]; then
            echo "$candidate"
            return
        fi
    done

    echo ""
}

launch_mongo() {
    local mongo_bin="$1"
    if pgrep -x mongod >/dev/null 2>&1; then
        log_info "MongoDB already running; skipping launch."
        return
    fi

    log_step "Starting MongoDB server (in background)"
    # Start MongoDB in background so we can run FastAPI in same window
    nohup "$mongo_bin" --dbpath "$MONGO_DB_PATH" --port 27017 >"$LOG_DIR/mongod.log" 2>&1 &
    local mongo_pid=$!
    echo "$mongo_pid" >"$LOG_DIR/mongod.pid"
    
    # Wait for MongoDB to be ready
    sleep 2
    if pgrep -x mongod >/dev/null 2>&1; then
        log_info "MongoDB started (PID $mongo_pid, log: $LOG_DIR/mongod.log)."
    else
        log_warn "MongoDB may not have started. Check $LOG_DIR/mongod.log"
    fi
}

launch_uvicorn() {
    if pgrep -f "uvicorn backend.app.main:app" >/dev/null 2>&1; then
        if wait_for_http_service "http://127.0.0.1:8000/health" "FastAPI"; then
            log_info "FastAPI already running; skipping launch."
            UVICORN_RUNNING=true
            return
        fi
        log_warn "FastAPI process detected but health check failed; restarting."
        pkill -f "uvicorn backend.app.main:app" || true
        sleep 1
    fi

    log_step "Preparing to launch FastAPI (uvicorn)"
    log_info "FastAPI will run in THIS terminal window after setup completes."
    UVICORN_RUNNING=false
}

launch_frontend() {
    if $SKIP_FRONTEND; then
        log_warn "Frontend launch skipped (--skip-frontend)."
        return
    fi

    if ! [[ -d "$CLIENT_DIR" ]]; then
        log_warn "Frontend directory not found at $CLIENT_DIR; skipping launch."
        return
    fi

    if pgrep -f "npm run dev" >/dev/null 2>&1; then
        log_info "Vite dev server already running; skipping launch."
        FRONTEND_RUNNING=true
        return
    fi

    log_step "Opening Vite frontend in NEW terminal window"
    
    # Create a script to run in the new terminal
    local launch_script="$LOG_DIR/launch_frontend.sh"
    cat > "$launch_script" <<'FRONTEND_SCRIPT'
#!/bin/bash
CLIENT_DIR="$1"
LOG_DIR="$2"

cd "$CLIENT_DIR"

echo "========================================="
echo "  🎀 MamiCare Frontend (Vite Dev Server)"
echo "========================================="
echo ""
echo "🌐 Frontend URL: http://localhost:5173"
echo "🎯 Companion App: http://localhost:5173/companion"
echo ""
echo "Ctrl+C to stop the development server"
echo ""

npm run dev 2>&1 | tee "$LOG_DIR/vite.log"
FRONTEND_SCRIPT
    
    chmod +x "$launch_script"
    
    # Open new Terminal window and run the script
    # Use open with -a to ensure it works on Apple Silicon and Intel Macs
    osascript <<OSASCRIPT
tell application "Terminal"
    do script "bash '$launch_script' '$CLIENT_DIR' '$LOG_DIR'"
    activate
end tell
OSASCRIPT
    
    log_info "Frontend opened in new Terminal window."
    sleep 2  # Give terminal time to start
    FRONTEND_RUNNING=true
}

log_step "🔍 Running preflight checks..."
ensure_command "git" "Git (https://git-scm.com/)"

# Check for Node.js and npm for frontend
if ! $SKIP_FRONTEND; then
    ensure_command "node" "Node.js (https://nodejs.org/)"
    ensure_command "npm" "npm"
    
    local node_version
    node_version=$(node -v 2>/dev/null | cut -d'v' -f2)
    local npm_version
    npm_version=$(npm -v 2>/dev/null)
    log_info "✓ Node.js $node_version detected"
    log_info "✓ npm $npm_version detected"
fi

log_info "✓ All prerequisites found"
echo ""

log_step "Verifying Python launcher ($PYTHON)"
ensure_command "$PYTHON" "Python"

log_step "Creating or updating virtual environment ($VENV_DIR)"
if [[ ! -d "$PROJECT_ROOT/$VENV_DIR" ]]; then
    "$PYTHON" -m venv "$PROJECT_ROOT/$VENV_DIR"
else
    log_info "Virtual environment already exists."
    ensure_venv_integrity
fi

venv_python="$PROJECT_ROOT/$VENV_DIR/bin/python"
venv_pip="$PROJECT_ROOT/$VENV_DIR/bin/pip"

if [[ ! -x "$venv_python" ]]; then
    printf "error: Virtual environment appears corrupted (missing %s).\n" "$venv_python" >&2
    exit 1
fi

log_step "Ensuring environment configuration (.env)"
if [[ ! -f "$PROJECT_ROOT/.env" ]]; then
    if [[ -f "$PROJECT_ROOT/.env.example" ]]; then
        cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/.env"
        log_info "Created .env from .env.example."
    else
        log_warn "No .env or .env.example found. Configure environment variables manually."
    fi
else
    log_info ".env already present."
fi

ensure_seed_assets

log_step "Upgrading pip and installing backend requirements"
"$venv_pip" install --upgrade pip
"$venv_pip" install -r "$PROJECT_ROOT/backend/requirements.txt"

run_python_step "Downloading datasets" "$PROJECT_ROOT/backend/app/data/download_data.py"
run_python_step "Processing datasets for model training" "$PROJECT_ROOT/backend/app/data/process_datasets.py"
run_python_step "Training ML models (Intent, Sentiment, Risk Classification)" -m backend.app.ml.train_models
log_info "ML models trained successfully!"

run_python_step "Building RAG index (Step 6)" -m backend.app.rag.build_index
log_info "Knowledge base index refreshed."

if ! $SKIP_FRONTEND; then
    if ! [[ -d "$CLIENT_DIR" ]]; then
        log_warn "Frontend directory not found at $CLIENT_DIR; skipping npm install."
    else
        log_step "Checking Node.js toolchain"
        ensure_command "node" "Node.js"
        ensure_command "npm" "npm"

        log_step "Ensuring frontend environment configuration (.env.local)"
        if [[ ! -f "$CLIENT_DIR/.env.local" ]] && [[ ! -f "$CLIENT_DIR/.env" ]]; then
            if [[ -f "$CLIENT_DIR/.env.example" ]]; then
                cp "$CLIENT_DIR/.env.example" "$CLIENT_DIR/.env.local"
                log_info "Created .env.local from .env.example for frontend."
            else
                log_info "No frontend .env needed (using defaults)."
            fi
        else
            log_info "Frontend environment file already present."
        fi

        if [[ ! -d "$CLIENT_DIR/node_modules" ]]; then
            log_step "Installing frontend dependencies (npm install)"
            (cd "$CLIENT_DIR" && npm install)
        else
            log_info "node_modules already present; skipping npm install."
        fi
    fi
else
    log_warn "Frontend installation skipped (--skip-frontend)."
fi

log_step "Ensuring MongoDB data directory exists"
mkdir -p "$MONGO_DB_PATH"

mongo_path="$(resolve_mongo_path "$MONGO_EXE")"
if [[ -z "$mongo_path" ]]; then
    log_warn "MongoDB executable not found. Start MongoDB manually before using the API."
fi

if ! $SKIP_LAUNCH; then
    if [[ -n "$mongo_path" ]]; then
        launch_mongo "$mongo_path"
    fi
    launch_uvicorn
    launch_frontend
    # Note: uvicorn will be started in foreground at the end of the script
else
    log_warn "Server launch skipped (--skip-launch). Use manual commands to start services."
fi

metrics_path="$PROJECT_ROOT/backend/models/trained/model_metrics.json"
trained_dir="$PROJECT_ROOT/backend/app/models/trained"
mkdir -p "$trained_dir"

cat <<'EOF'

╔════════════════════════════════════════════════════════════════════════════╗
║                     🎀 MamiCare Setup Complete! 🎀                         ║
║                   (macOS - Intel & Apple Silicon)                          ║
║                                                                            ║
║  All services are configured and starting now...                          ║
╚════════════════════════════════════════════════════════════════════════════╝

📍 ACCESS POINTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  🌐 Companion App (React Frontend):
     → http://localhost:5173/companion

  📚 API Documentation (Swagger UI):
     → http://localhost:8000/docs

  🏥 API Health Check:
     → http://localhost:8000/health

  🗄️  Database:
     → mongodb://127.0.0.1:27017/mamicare

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔌 CORE API ENDPOINTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Chat with MamiCare (NLP Analysis + Risk Assessment):
    POST /api/chat/ask
    Headers: Content-Type: application/json
    Body: {
      "message": "I'm feeling overwhelmed",
      "user_id": "user123",
      "language": "en"
    }

  Health Status:
    GET /health

  Model Metrics:
    GET /api/metrics

  → Full API docs: http://localhost:8000/docs

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ QUICK TEST EXAMPLES (using curl):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Test 1 - Greeting:
    curl -X POST http://localhost:8000/api/chat/ask \\
      -H "Content-Type: application/json" \\
      -d '{"message":"yo how are you","user_id":"test1","language":"en"}'

  Test 2 - Medical Symptom:
    curl -X POST http://localhost:8000/api/chat/ask \\
      -H "Content-Type: application/json" \\
      -d '{"message":"I have severe headaches and nausea","user_id":"test2","language":"en"}'

  Test 3 - Mental Health:
    curl -X POST http://localhost:8000/api/chat/ask \\
      -H "Content-Type: application/json" \\
      -d '{"message":"I feel very anxious and overwhelmed about being a parent","user_id":"test3","language":"en"}'

  → Full testing guide: See MACOS_DEPLOYMENT.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛠️  MANAGE SERVICES (in Terminal):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Restart Everything:
    ./setup_macos.sh

  Restart Backend Only:
    source .venv/bin/activate
    python -m uvicorn backend.app.main:app --reload

  Restart Frontend Only:
    cd Project/client
    npm run dev

  View Live Logs:
    Backend:   tail -f .logs/uvicorn.log
    Frontend:  tail -f .logs/vite.log
    Database:  tail -f .logs/mongod.log

  Stop All Services:
    pkill -9 mongod uvicorn npm

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❓ TROUBLESHOOTING:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Frontend won't load (blank page)?
    → Check backend health: curl http://localhost:8000/health
    → View backend logs: tail -f .logs/uvicorn.log
    → View frontend logs: tail -f .logs/vite.log

  Port 8000 already in use?
    lsof -i :8000
    kill -9 <PID>

  MongoDB won't start?
    brew install mongodb-community
    brew services start mongodb-community

  Node/npm not found?
    brew install node

  Python issues?
    brew install python@3.11
    ./setup_macos.sh --python python3.11

  → Full troubleshooting: MACOS_DEPLOYMENT.md

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✨ Services Currently Running:
EOF

printf '  ✓ MongoDB        (mongodb://127.0.0.1:27017/mamicare)\n'
printf '  ✓ FastAPI        (http://localhost:8000) - running BELOW ⬇️\n'
if [[ "$FRONTEND_RUNNING" == "true" ]]; then
    printf '  ✓ React Frontend (http://localhost:5173) - running in SEPARATE terminal\n'
else
    printf '  ⏳ React Frontend (http://localhost:5173) - check separate terminal\n'
fi

cat <<'EOF'

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 NEXT STEPS:

  1. ✓ Backend will run BELOW in this terminal
  2. ✓ Frontend opened in a SEPARATE Terminal window
  3. → Open http://localhost:5173/companion in your browser
  4. → Start chatting with MamiCare!

Press Ctrl+C in THIS window to stop the backend.
Press Ctrl+C in the FRONTEND terminal window to stop Vite.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

EOF

echo ""
echo "🚀 Starting FastAPI Backend (Ctrl+C to stop)..."
echo ""

# Launch FastAPI in foreground (THIS terminal) unless already running or skipped
if ! $SKIP_LAUNCH && [[ "$UVICORN_RUNNING" != "true" ]]; then
    log_step "Starting FastAPI backend (Ctrl+C to stop)"
    echo ""
    exec "$venv_python" -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
elif [[ "$UVICORN_RUNNING" == "true" ]]; then
    log_info "FastAPI already running. Setup complete."
    echo ""
    echo "To restart backend, run:"
    echo "  source .venv/bin/activate"
    echo "  python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload"
else
    log_info "Setup complete. Launch skipped per --skip-launch flag."
    echo ""
    echo "To start backend manually:"
    echo "  source .venv/bin/activate"
    echo "  python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload"
fi
