#!/usr/bin/env bash
# MamiCare macOS Startup - Simple Version

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
VENV_DIR=".venv"
LOG_DIR=".logs"

mkdir -p "$LOG_DIR"

echo ""
echo "===================================================================="
echo "                 MamiCare - macOS Startup"
echo "===================================================================="
echo ""

# Check venv
if [[ ! -d "$PROJECT_ROOT/$VENV_DIR" ]]; then
    echo "[ERROR] Virtual environment not found!"
    echo "Run ./setup_macos.sh first"
    exit 1
fi

venv_python="$PROJECT_ROOT/$VENV_DIR/bin/python"
if [[ ! -x "$venv_python" ]]; then
    echo "[ERROR] Virtual environment is corrupted!"
    echo "Run ./setup_macos.sh to recreate it"
    exit 1
fi

echo "[OK] Virtual environment found"
echo ""

# Check MongoDB
echo "[1/3] Checking MongoDB..."
if pgrep -x mongod >/dev/null 2>&1; then
    echo "[OK] MongoDB is running"
else
    echo "[INFO] MongoDB not running (trying to start...)"
    
    mongo_path=""
    if command -v mongod >/dev/null 2>&1; then
        mongo_path=$(command -v mongod)
    elif [[ -x "/usr/local/opt/mongodb-community/bin/mongod" ]]; then
        mongo_path="/usr/local/opt/mongodb-community/bin/mongod"
    elif [[ -x "/opt/homebrew/opt/mongodb-community/bin/mongod" ]]; then
        mongo_path="/opt/homebrew/opt/mongodb-community/bin/mongod"
    fi

    if [[ -n "$mongo_path" ]]; then
        MONGO_DB_PATH="$HOME/data/mongodb"
        mkdir -p "$MONGO_DB_PATH"
        "$mongo_path" --dbpath "$MONGO_DB_PATH" --port 27017 --fork --logpath "$LOG_DIR/mongod.log" >/dev/null 2>&1 || true
        echo "[OK] MongoDB started"
    else
        echo "[INFO] MongoDB not found. Install: brew install mongodb-community"
    fi
fi
echo ""

# Start Backend
echo "[2/3] Starting FastAPI Backend (port 8000)..."
if pgrep -f "uvicorn backend.app.main:app" >/dev/null 2>&1; then
    echo "[OK] Backend already running"
else
    nohup "$venv_python" -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload >"$LOG_DIR/uvicorn.log" 2>&1 &
    sleep 2
    echo "[OK] Backend started"
fi
echo ""

# Start Frontend
echo "[3/3] Starting React Frontend (port 5173)..."
CLIENT_DIR="$PROJECT_ROOT/Project/client"

if [[ ! -d "$CLIENT_DIR" ]]; then
    echo "[ERROR] Frontend directory not found"
else
    if pgrep -f "vite" >/dev/null 2>&1; then
        echo "[OK] Frontend already running"
    else
        if [[ ! -d "$CLIENT_DIR/node_modules" ]]; then
            echo "[INFO] Installing npm packages (first time - wait ~1 min)..."
            (cd "$CLIENT_DIR" && npm install >/dev/null 2>&1)
            echo "[OK] npm packages installed"
        fi
        echo "[INFO] Starting frontend in background..."
        (
            cd "$CLIENT_DIR"
            nohup npm run dev >"$LOG_DIR/vite.log" 2>&1 &
            echo $! >"$LOG_DIR/vite.pid"
        )
        sleep 3
        echo "[OK] Frontend started (check logs: tail -f .logs/vite.log)"
    fi
fi
echo ""
echo "===================================================================="
echo "                    STARTUP COMPLETE"
echo "===================================================================="
echo ""
echo "Services started:"
echo "  [1] MongoDB     - Background process"
echo "  [2] Backend     - Background process (port 8000)"
echo "  [3] Frontend    - Background process (port 5173)"
echo ""
echo "If frontend isn't loading:"
echo "  - Check logs: tail -f .logs/vite.log"
echo "  - Or restart: kill $(cat .logs/vite.pid) && cd Project/client && npm run dev"
echo ""
echo "OPEN BROWSER: http://localhost:5173/companion"
echo "API DOCS:     http://localhost:8000/docs"
echo "STOP ALL:     pkill -9 mongod uvicorn npm node"
echo ""
