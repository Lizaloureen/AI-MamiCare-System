#!/usr/bin/env bash

# Multi-Terminal MamiCare Deployment Script for macOS
# Launches: MongoDB + FastAPI Backend + Frontend in separate Terminal tabs/windows

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BLUE='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}[MAMICARE] Starting Multi-Terminal Deployment...${NC}"
echo -e "${BLUE}================================================${NC}"
echo ""

# Function to ensure MongoDB data directory exists
ensure_data_directory() {
    DATA_PATH="$HOME/data/db"
    if [ ! -d "$DATA_PATH" ]; then
        echo -e "${YELLOW}[DATA] Creating MongoDB data directory...${NC}"
        mkdir -p "$DATA_PATH"
        echo -e "${GREEN}[DATA] Directory created: $DATA_PATH${NC}"
    fi
}

# Function to find MongoDB executable
find_mongodb() {
    # Check common locations for MongoDB on macOS
    MONGO_PATHS=(
        "/usr/local/bin/mongod"
        "/opt/homebrew/bin/mongod"
        "/usr/local/mongodb/bin/mongod"
        "/opt/mongodb/bin/mongod"
        "$HOME/.mongodb/bin/mongod"
    )
    
    for path in "${MONGO_PATHS[@]}"; do
        if [ -f "$path" ]; then
            echo "$path"
            return 0
        fi
    done
    
    # Try to find via which
    if command -v mongod &> /dev/null; then
        which mongod
        return 0
    fi
    
    return 1
}

# Ensure data directory exists
ensure_data_directory

# Detect if we should use Terminal.app or iTerm2
if [ -d "/Applications/iTerm.app" ]; then
    TERMINAL_APP="iTerm"
    echo -e "${GREEN}[TERM] Using iTerm2${NC}"
else
    TERMINAL_APP="Terminal"
    echo -e "${GREEN}[TERM] Using Terminal.app${NC}"
fi

# Window 1: Start MongoDB
echo -e "${YELLOW}[MONGO] Searching for MongoDB...${NC}"
MONGO_PATH=$(find_mongodb)

if [ -n "$MONGO_PATH" ]; then
    echo -e "${GREEN}[MONGO] Found MongoDB at: $MONGO_PATH${NC}"
    echo -e "${GREEN}[MONGO] Starting MongoDB in new terminal tab...${NC}"
    
    if [ "$TERMINAL_APP" = "iTerm" ]; then
        # iTerm2 version
        osascript <<EOF
tell application "iTerm"
    activate
    create window with default profile
    tell current session of current window
        write text "echo '\033[0;36m[MONGODB] Server Terminal\033[0m'"
        write text "echo '\033[0;33mPort: 27017\033[0m'"
        write text "echo '\033[0;33mData: $HOME/data/db\033[0m'"
        write text "echo ''"
        write text "$MONGO_PATH --dbpath $HOME/data/db --port 27017 --bind_ip 127.0.0.1"
    end tell
end tell
EOF
    else
        # Terminal.app version
        osascript <<EOF
tell application "Terminal"
    activate
    set mongoWindow to do script "echo '\033[0;36m[MONGODB] Server Terminal\033[0m'; echo '\033[0;33mPort: 27017\033[0m'; echo '\033[0;33mData: $HOME/data/db\033[0m'; echo ''; $MONGO_PATH --dbpath $HOME/data/db --port 27017 --bind_ip 127.0.0.1"
end tell
EOF
    fi
    
    echo -e "${GREEN}[MONGO] MongoDB terminal launched${NC}"
    echo -e "${YELLOW}[MONGO] Waiting for MongoDB to initialize...${NC}"
    sleep 5
else
    echo -e "${RED}[ERROR] MongoDB not found.${NC}"
    echo -e "${RED}[ERROR] Install with: brew install mongodb-community${NC}"
    echo -e "${YELLOW}[WARN] Backend will fail without MongoDB. Continue? (y/n)${NC}"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Window 2: Start FastAPI Backend
echo -e "${GREEN}[BACKEND] Starting FastAPI Backend in new terminal tab...${NC}"

if [ "$TERMINAL_APP" = "iTerm" ]; then
    # iTerm2 version
    osascript <<EOF
tell application "iTerm"
    tell current window
        create tab with default profile
        tell current session
            write text "echo '\033[0;36m[BACKEND] FastAPI Server Terminal\033[0m'"
            write text "echo '\033[0;33mPort: 8000\033[0m'"
            write text "echo '\033[0;33mDocs: http://localhost:8000/docs\033[0m'"
            write text "echo ''"
            write text "cd '$PROJECT_ROOT/backend'"
            write text "echo '\033[0;33m[PYTHON] Checking Python version...\033[0m'"
            write text "python3 --version || python --version"
            write text "echo '\033[0;33m[DEPS] Installing/checking dependencies...\033[0m'"
            write text "pip3 install -q fastapi uvicorn motor pymongo sentence-transformers faiss-cpu numpy scipy || pip install -q fastapi uvicorn motor pymongo sentence-transformers faiss-cpu numpy scipy"
            write text "echo '\033[0;36m[BACKEND] Starting FastAPI server...\033[0m'"
            write text "python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 || python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
        end tell
    end tell
end tell
EOF
else
    # Terminal.app version
    osascript <<EOF
tell application "Terminal"
    set backendTab to do script "echo '\033[0;36m[BACKEND] FastAPI Server Terminal\033[0m'; echo '\033[0;33mPort: 8000\033[0m'; echo '\033[0;33mDocs: http://localhost:8000/docs\033[0m'; echo ''; cd '$PROJECT_ROOT/backend'; echo '\033[0;33m[PYTHON] Checking Python version...\033[0m'; python3 --version || python --version; echo '\033[0;33m[DEPS] Installing/checking dependencies...\033[0m'; pip3 install -q fastapi uvicorn motor pymongo sentence-transformers faiss-cpu numpy scipy || pip install -q fastapi uvicorn motor pymongo sentence-transformers faiss-cpu numpy scipy; echo '\033[0;36m[BACKEND] Starting FastAPI server...\033[0m'; python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 || python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
end tell
EOF
fi

echo -e "${GREEN}[BACKEND] Backend terminal launched${NC}"
sleep 2

# Window 3: Start Frontend
echo -e "${YELLOW}[FRONTEND] Searching for Frontend...${NC}"

# Check for Project/client (React/Vite)
if [ -f "$PROJECT_ROOT/Project/client/package.json" ]; then
    echo -e "${GREEN}[FRONTEND] Found React/Vite project in Project/client${NC}"
    echo -e "${GREEN}[FRONTEND] Starting Frontend in new terminal tab...${NC}"
    
    if [ "$TERMINAL_APP" = "iTerm" ]; then
        # iTerm2 version
        osascript <<EOF
tell application "iTerm"
    tell current window
        create tab with default profile
        tell current session
            write text "echo '\033[0;36m[FRONTEND] Development Server Terminal\033[0m'"
            write text "echo '\033[0;33mFramework: React + Vite\033[0m'"
            write text "echo '\033[0;33mPort: 5173\033[0m'"
            write text "echo ''"
            write text "cd '$PROJECT_ROOT/Project/client'"
            write text "echo '\033[0;33m[NPM] Checking dependencies...\033[0m'"
            write text "if [ ! -d 'node_modules' ]; then echo '\033[0;33m[NPM] Installing dependencies...\033[0m'; npm install; fi"
            write text "echo '\033[0;36m[NPM] Starting development server...\033[0m'"
            write text "npm run dev"
        end tell
    end tell
end tell
EOF
    else
        # Terminal.app version
        osascript <<EOF
tell application "Terminal"
    set frontendTab to do script "echo '\033[0;36m[FRONTEND] Development Server Terminal\033[0m'; echo '\033[0;33mFramework: React + Vite\033[0m'; echo '\033[0;33mPort: 5173\033[0m'; echo ''; cd '$PROJECT_ROOT/Project/client'; echo '\033[0;33m[NPM] Checking dependencies...\033[0m'; if [ ! -d 'node_modules' ]; then echo '\033[0;33m[NPM] Installing dependencies...\033[0m'; npm install; fi; echo '\033[0;36m[NPM] Starting development server...\033[0m'; npm run dev"
end tell
EOF
    fi
    
    echo -e "${GREEN}[FRONTEND] Frontend terminal launched${NC}"

elif [ -d "$PROJECT_ROOT/src" ]; then
    # Fallback to src/ (Static/Legacy)
    echo -e "${YELLOW}[FRONTEND] Found src/ directory (Static)${NC}"
    echo -e "${GREEN}[FRONTEND] Starting Frontend in new terminal tab...${NC}"
    
    if [ "$TERMINAL_APP" = "iTerm" ]; then
        osascript <<EOF
tell application "iTerm"
    tell current window
        create tab with default profile
        tell current session
            write text "echo '\033[0;36m[FRONTEND] Static Server Terminal\033[0m'"
            write text "echo '\033[0;33mPort: 3000\033[0m'"
            write text "echo ''"
            write text "cd '$PROJECT_ROOT/src'"
            write text "echo '\033[0;36m[STATIC] Serving with Python HTTP server on port 3000\033[0m'"
            write text "python3 -m http.server 3000 || python -m http.server 3000"
        end tell
    end tell
end tell
EOF
    else
        osascript <<EOF
tell application "Terminal"
    set frontendTab to do script "echo '\033[0;36m[FRONTEND] Static Server Terminal\033[0m'; echo '\033[0;33mPort: 3000\033[0m'; echo ''; cd '$PROJECT_ROOT/src'; echo '\033[0;36m[STATIC] Serving with Python HTTP server on port 3000\033[0m'; python3 -m http.server 3000 || python -m http.server 3000"
end tell
EOF
    fi
    
    echo -e "${GREEN}[FRONTEND] Frontend terminal launched${NC}"
else
    echo -e "${YELLOW}[WARN] No frontend project found (checked Project/client and src)${NC}"
fi

echo ""
echo -e "${GREEN}[SUCCESS] All services launched in separate terminals!${NC}"
echo -e "${BLUE}================================================${NC}"
echo -e "${NC}[STATUS] Service URLs:${NC}"
echo -e "   ${YELLOW}[MONGO] MongoDB:   http://localhost:27017${NC}"
echo -e "   ${YELLOW}[API] Backend:    http://localhost:8000${NC}"
echo -e "   ${YELLOW}[DOCS] API Docs:   http://localhost:8000/docs${NC}"
echo -e "   ${YELLOW}[WEB] Frontend:   http://localhost:5173 (or 3000)${NC}"
echo ""
echo -e "${BLUE}[INFO] Each service runs in its own terminal tab/window${NC}"
echo -e "${BLUE}[INFO] Close individual tabs to stop services${NC}"
echo ""
echo -e "${GREEN}[READY] MamiCare is starting up... give it 10-15 seconds${NC}"
echo ""

# Optional: Wait 10 seconds then test endpoints
sleep 10
echo -e "${YELLOW}[TEST] Testing endpoints...${NC}"

# Test MongoDB
if curl -s http://localhost:27017 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ MongoDB is responding${NC}"
else
    echo -e "${RED}✗ MongoDB not responding (may still be starting)${NC}"
fi

# Test Backend
if curl -s http://localhost:8000/health > /dev/null 2>&1 || curl -s http://localhost:8000/docs > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend is responding${NC}"
else
    echo -e "${RED}✗ Backend not responding yet (may still be loading)${NC}"
fi

# Test Frontend
if curl -s http://localhost:5173 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Frontend is responding${NC}"
elif curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Frontend is responding (port 3000)${NC}"
else
    echo -e "${RED}✗ Frontend not responding yet (may still be starting)${NC}"
fi

echo ""
echo -e "${GREEN}Setup complete! Check the terminal tabs for service logs.${NC}"
