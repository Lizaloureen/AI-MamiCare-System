# MamiCare macOS Setup Guide

Complete setup and launch scripts for running MamiCare on macOS (Intel & Apple Silicon).

## Quick Start

### Fix Line Endings First (If Downloaded from Windows)

If you downloaded these files from Windows or they show `\r` errors, run this first:

```bash
# Fix line endings automatically
bash fix-line-endings.sh
```

**OR manually:**

```bash
# Remove Windows line endings
sed -i '' $'s/\r$//' start-3-macos.sh
sed -i '' $'s/\r$//' setup_macos.sh

# Make executable
chmod +x start-3-macos.sh
chmod +x setup_macos.sh
```

### Option 1: Full Setup + Launch (Recommended for First Time)

```bash
# Make the script executable (if not already done)
chmod +x setup_macos.sh

# Run the full setup
./setup_macos.sh
```

This will:
- ✅ Create Python virtual environment
- ✅ Install all backend dependencies
- ✅ Download and process datasets
- ✅ Train ML models (Intent, Sentiment, Risk)
- ✅ Build RAG knowledge base index
- ✅ Install frontend (Node.js) dependencies
- ✅ Start MongoDB in background
- ✅ Start FastAPI backend (in current terminal)
- ✅ Start React frontend (in NEW terminal window)

### Option 2: Quick Launch (3 Separate Terminals)

If you've already run setup once and just want to start the services:

```bash
# Make the script executable
chmod +x start-3-macos.sh

# Launch all services in separate terminal tabs
./start-3-macos.sh
```

This will open 3 terminal tabs:
1. **MongoDB Server** (Port 27017)
2. **FastAPI Backend** (Port 8000)
3. **React Frontend** (Port 5173)

## Prerequisites

### Required Software

1. **Python 3.9+**
   ```bash
   brew install python@3.11
   ```

2. **Node.js 16+ and npm**
   ```bash
   brew install node
   ```

3. **MongoDB Community Edition**
   ```bash
   brew tap mongodb/brew
   brew install mongodb-community
   ```

4. **Git** (usually pre-installed on macOS)
   ```bash
   git --version
   ```

### Verify Installation

```bash
python3 --version     # Should be 3.9 or higher
node --version        # Should be 16 or higher
npm --version         # Should be 8 or higher
mongod --version      # Should show MongoDB version
```

## Service URLs

Once running, access MamiCare at:

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:5173 | React + Vite dev server |
| **Companion App** | http://localhost:5173/companion | Main chat interface |
| **API Docs** | http://localhost:8000/docs | Swagger UI documentation |
| **API Health** | http://localhost:8000/health | Backend health check |
| **MongoDB** | mongodb://127.0.0.1:27017 | Database connection |

## Testing Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Chat with MamiCare
```bash
curl -X POST http://localhost:8000/api/chat/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I feel very anxious about being a new parent",
    "user_id": "test_user_001",
    "language": "en"
  }'
```

### Get Model Metrics
```bash
curl http://localhost:8000/api/metrics
```

### Mood History
```bash
curl "http://localhost:8000/api/chat/mood-history?user_id=test_user_001&days=7&session_scope=all"
```

## Managing Services

### View Logs

```bash
# Backend logs
tail -f .logs/uvicorn.log

# Frontend logs
tail -f .logs/vite.log

# MongoDB logs
tail -f .logs/mongod.log
```

### Stop Services

```bash
# Stop MongoDB
pkill mongod

# Stop Backend
pkill -f "uvicorn"

# Stop Frontend
pkill -f "npm run dev"

# Stop ALL services
pkill -9 mongod uvicorn npm
```

### Restart Individual Services

#### Restart Backend Only
```bash
source .venv/bin/activate
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Restart Frontend Only
```bash
cd Project/client
npm run dev
```

#### Restart MongoDB Only
```bash
mongod --dbpath ~/data/db --port 27017 --bind_ip 127.0.0.1
```

## Setup Options

The `setup_macos.sh` script supports various options:

```bash
# Use a specific Python version
./setup_macos.sh --python python3.11

# Skip frontend installation
./setup_macos.sh --skip-frontend

# Skip auto-launch (just install dependencies)
./setup_macos.sh --skip-launch

# Custom MongoDB path
./setup_macos.sh --mongo-exe /opt/homebrew/bin/mongod

# Custom MongoDB data directory
./setup_macos.sh --mongo-db-path ~/my-mongo-data

# Custom virtual environment directory
./setup_macos.sh --venv-dir .my-venv
```

## Troubleshooting

### Port Already in Use

**Problem**: Port 8000 or 5173 already in use

**Solution**:
```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process (replace <PID> with actual process ID)
kill -9 <PID>

# For port 5173
lsof -i :5173
kill -9 <PID>
```

### MongoDB Won't Start

**Problem**: MongoDB fails to start or not found

**Solution**:
```bash
# Install MongoDB
brew tap mongodb/brew
brew install mongodb-community

# Start as a service
brew services start mongodb-community

# Or manually
mongod --dbpath ~/data/db --port 27017 --bind_ip 127.0.0.1
```

### Python Virtual Environment Issues

**Problem**: Virtual environment appears corrupted

**Solution**:
```bash
# Remove and recreate
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### Frontend Won't Load (Blank Page)

**Problem**: Browser shows blank page at http://localhost:5173

**Solution**:
```bash
# 1. Check backend is running
curl http://localhost:8000/health

# 2. Check backend logs
tail -f .logs/uvicorn.log

# 3. Check frontend logs
tail -f .logs/vite.log

# 4. Reinstall frontend dependencies
cd Project/client
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Apple Silicon (M1/M2/M3) Issues

**Problem**: Installation fails on Apple Silicon Mac

**Solution**:
```bash
# Use Rosetta for compatibility (if needed)
arch -x86_64 brew install python@3.11

# Or use native ARM versions
brew install python@3.11 node mongodb-community

# Ensure you're using the right architecture
python3 -c "import platform; print(platform.machine())"
# Should show 'arm64' for Apple Silicon
```

### Permission Denied Errors

**Problem**: Permission errors when running scripts

**Solution**:
```bash
# Make scripts executable
chmod +x setup_macos.sh
chmod +x start-3-macos.sh

# If MongoDB data directory permission error
sudo mkdir -p ~/data/db
sudo chown -R $USER ~/data/db
```

### Line Ending Errors (`\r` or `bash\r: No such file or directory`)

**Problem**: Scripts show `\r` errors or "unknown file attribute"

**Cause**: Windows line endings (CRLF) instead of Unix line endings (LF)

**Solution**:
```bash
# Option 1: Use the fix script
bash fix-line-endings.sh

# Option 2: Manual fix
sed -i '' $'s/\r$//' start-3-macos.sh
sed -i '' $'s/\r$//' setup_macos.sh
chmod +x *.sh

# Option 3: Install dos2unix
brew install dos2unix
dos2unix start-3-macos.sh setup_macos.sh
chmod +x *.sh
```

## Terminal Preferences

### Using iTerm2 (Recommended)

The `start-3-macos.sh` script automatically detects and uses iTerm2 if installed:

```bash
# Install iTerm2 (optional but recommended)
brew install --cask iterm2
```

iTerm2 benefits:
- ✅ Better tab management
- ✅ Split panes
- ✅ Better color support
- ✅ More customization options

### Using Default Terminal.app

The script works perfectly with macOS's default Terminal.app as well. No changes needed.

## Project Structure

```
MamiCare/
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── main.py          # FastAPI application
│   │   ├── routers/         # API endpoints
│   │   ├── services/        # Business logic
│   │   ├── ml/              # Machine learning models
│   │   └── rag/             # Knowledge base & RAG
│   └── requirements.txt     # Python dependencies
├── Project/client/          # React frontend
│   ├── src/
│   │   ├── App.jsx         # Main app component
│   │   ├── components/     # React components
│   │   └── pages/          # Page components
│   └── package.json        # Node dependencies
├── .logs/                  # Service logs
│   ├── mongod.log         # MongoDB logs
│   ├── uvicorn.log        # Backend logs
│   └── vite.log           # Frontend logs
├── setup_macos.sh         # Full setup script
└── start-3-macos.sh       # Quick launch script
```

## Development Workflow

### Daily Development

1. **Start services** (if not running):
   ```bash
   ./start-3-macos.sh
   ```

2. **Open browser** to http://localhost:5173/companion

3. **Make changes**:
   - Backend changes auto-reload (thanks to `--reload` flag)
   - Frontend changes auto-reload (thanks to Vite HMR)

4. **View logs** in terminal tabs

5. **Stop when done**: Press Ctrl+C in each terminal tab

### After Pulling New Code

```bash
# Update backend dependencies
source .venv/bin/activate
pip install -r backend/requirements.txt

# Update frontend dependencies
cd Project/client
npm install

# Restart services
./start-3-macos.sh
```

## Performance Tips

### Speed Up Startup

If you don't need to retrain models every time:

```bash
# Skip ML training (models already trained)
./setup_macos.sh --skip-launch

# Then manually start services
./start-3-macos.sh
```

### Reduce Memory Usage

```bash
# Run only backend + frontend (no MongoDB if using external DB)
source .venv/bin/activate
python -m uvicorn backend.app.main:app --reload
```

## Security Notes

- ✅ Services bind to `localhost`/`127.0.0.1` by default (not exposed to network)
- ✅ No authentication required for local development
- ⚠️ **Do not expose** port 8000 or 5173 to public internet without proper authentication
- ⚠️ Change default MongoDB port/credentials for production use

## Getting Help

If you encounter issues:

1. **Check logs**: `.logs/` directory contains all service logs
2. **Verify prerequisites**: Ensure Python, Node.js, MongoDB are installed
3. **Check ports**: Ensure ports 27017, 8000, 5173 are available
4. **Review errors**: Read terminal output carefully for specific error messages

## License

MamiCare is licensed under the MIT License. See LICENSE file for details.

---

**© MamiCare — Owned by Lizaloureen Mawia**
