# 🚀 MamiCare PowerShell Scripts Reference

## Quick Command Reference

```powershell
# Full setup (first time or after updates)
.\setup.ps1

# Quick start (after setup has been run once)
.\start-servers.ps1

# Stop all services
.\stop-dev.ps1

# Check prerequisites
.\check-setup.ps1
```

---

## 📜 Script Descriptions

### **setup.ps1** ⭐ Main Setup Script
**Purpose:** Complete environment setup and server launch

**What it does:**
1. ✅ Creates/updates Python virtual environment
2. ✅ Installs backend dependencies
3. ✅ Runs dataset bootstrap (`download_data.py`)
4. ✅ Builds RAG index
5. ✅ Starts MongoDB, FastAPI, and Vite

**Usage:**
```powershell
# Full setup with all defaults
.\setup.ps1

# Skip frontend launch
.\setup.ps1 -SkipFrontend

# Setup only, don't launch servers
.\setup.ps1 -SkipLaunch

# Custom MongoDB path
.\setup.ps1 -MongoExe "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe"

# Custom Python
.\setup.ps1 -Python "python3"

# Custom MongoDB data directory
.\setup.ps1 -MongoDbPath "D:\mongodb\data"
```

**When to use:**
- First time setup
- After pulling new code
- After dependency changes
- After knowledge-base updates
- When RAG index needs rebuilding

---

### **start-servers.ps1** ⚡ Quick Server Launcher
**Purpose:** Fast server startup without reinstalling dependencies

**What it does:**
1. ✅ Starts MongoDB (if found)
2. ✅ Starts FastAPI backend
3. ✅ Starts Vite frontend

**Usage:**
```powershell
# Start all servers
.\start-servers.ps1

# Skip frontend
.\start-servers.ps1 -SkipFrontend

# Custom MongoDB path
.\start-servers.ps1 -MongoExe "C:\Path\To\mongod.exe"
```

**When to use:**
- Daily development work
- After running `setup.ps1` at least once
- Quick restarts during development

**Requirements:**
- Must have run `setup.ps1` at least once
- Virtual environment must exist (`.venv`)

---

### **stop-dev.ps1** 🛑 Stop All Services
**Purpose:** Gracefully stop all running services

**What it does:**
1. ✅ Stops MongoDB
2. ✅ Stops FastAPI (Python/Uvicorn)
3. ✅ Stops Vite frontend (Node)

**Usage:**
```powershell
.\stop-dev.ps1
```

**When to use:**
- End of development session
- Before system shutdown
- When ports are in use
- Clean restart needed

---

### **check-setup.ps1** 🔍 Prerequisites Checker
**Purpose:** Verify all required software is installed

**What it checks:**
1. ✅ MongoDB installation
2. ✅ Python installation (version)
3. ✅ Node.js and npm
4. ✅ Backend folder structure
5. ✅ Frontend folder structure
6. ✅ Virtual environment
7. ✅ Dependencies

**Usage:**
```powershell
.\check-setup.ps1
```

**When to use:**
- Before first setup
- Troubleshooting installation issues
- Verifying environment

---

## 🎯 Common Workflows

### First Time Setup
```powershell
# 1. Check prerequisites
.\check-setup.ps1

# 2. Run full setup
.\setup.ps1

# 3. Open browser
# http://localhost:5173
```

### Daily Development
```powershell
# Morning: Start servers
.\start-servers.ps1

# ... code all day ...

# Evening: Stop servers
.\stop-dev.ps1
```

### After Pulling New Code
```powershell
# Stop servers
.\stop-dev.ps1

# Full setup to update dependencies
.\setup.ps1

# Resume development
```

### Troubleshooting
```powershell
# 1. Stop everything
.\stop-dev.ps1

# 2. Check setup
.\check-setup.ps1

# 3. Re-run setup
.\setup.ps1

# 4. If still issues, check logs in .logs/ folder
```

---

## 📂 File Locations

### Logs
All server logs are stored in `.logs/` directory:
- `.logs/mongod.log` - MongoDB logs
- `.logs/uvicorn.log` - FastAPI backend logs
- `.logs/vite.log` - Frontend dev server logs

### Data
- MongoDB data: `%USERPROFILE%\data\mongodb` (default)
- Virtual environment: `.venv/`
- RAG index: `backend/app/rag/index/`

---

## 🔧 Script Parameters

### setup.ps1 Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `-Python` | string | `"python"` | Python executable name/path |
| `-VenvDir` | string | `".venv"` | Virtual environment directory |
| `-MongoExe` | string | `""` | MongoDB executable path |
| `-MongoDbPath` | string | `$env:USERPROFILE\data\mongodb` | MongoDB data directory |
| `-SkipFrontend` | switch | `false` | Skip frontend installation/launch |
| `-SkipLaunch` | switch | `false` | Setup only, don't launch servers |

### start-servers.ps1 Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `-MongoExe` | string | `""` | MongoDB executable path |
| `-MongoDbPath` | string | `$env:USERPROFILE\data\mongodb` | MongoDB data directory |
| `-SkipFrontend` | switch | `false` | Skip frontend launch |

---

## 🌐 Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:5173 | React application |
| **Backend API** | http://localhost:8000 | FastAPI REST API |
| **API Docs** | http://localhost:8000/docs | Interactive Swagger UI |
| **ReDoc** | http://localhost:8000/redoc | Alternative API docs |
| **MongoDB** | mongodb://127.0.0.1:27017/mamicare | Database |

---

## ⚠️ Troubleshooting

### "MongoDB not found"
```powershell
# Option 1: Specify path explicitly
.\setup.ps1 -MongoExe "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe"

# Option 2: Add MongoDB to PATH
# Add to System Environment Variables:
# C:\Program Files\MongoDB\Server\7.0\bin
```

### "Virtual environment corrupted"
```powershell
# Delete and recreate
Remove-Item -Recurse -Force .venv
.\setup.ps1
```

### "Port already in use"
```powershell
# Stop all services first
.\stop-dev.ps1

# Then restart
.\start-servers.ps1
```

### "RAG index build failed"
```powershell
# Ensure knowledge-base documents exist
# Then rebuild
.\setup.ps1 -SkipLaunch
```

### "Frontend won't start"
```powershell
# Reinstall frontend dependencies
cd Project\client
npm install
cd ..\..

# Then start servers
.\start-servers.ps1
```

---

## 💡 Tips & Best Practices

1. **Run `setup.ps1` after:**
   - Pulling new code
   - Changing dependencies
   - Adding knowledge-base documents
   - Database schema changes

2. **Use `start-servers.ps1` for:**
   - Daily development
   - Quick restarts
   - Testing changes

3. **Check logs when:**
   - Services won't start
   - Unexpected errors occur
   - Debugging issues
   - Logs are in `.logs/` folder

4. **Always stop servers before:**
   - System shutdown
   - Major code changes
   - Switching branches
   - Running tests

5. **Keep MongoDB data separate:**
   - Default location: `%USERPROFILE%\data\mongodb`
   - To reset database: delete this folder
   - To backup: copy this folder

---

## 🔄 Migration from Old Scripts

### Old → New Mapping

| Old Script | New Script | Notes |
|------------|------------|-------|
| `start-dev.bat` | `start-servers.ps1` | Simpler, faster |
| `start-backend.ps1` | `start-servers.ps1` | Combined into one |
| `start-frontend.ps1` | `start-servers.ps1` | Combined into one |
| N/A | `setup.ps1` | New full setup script |

### Why the change?
- ✅ **Cleaner syntax** - No try-catch-finally issues
- ✅ **Better logging** - All logs in one place
- ✅ **More robust** - Proper error handling
- ✅ **Flexible** - Many configuration options
- ✅ **Mirrors macOS** - Same workflow as `setup_macos.sh`

---

## 📚 Additional Resources

- **Backend API Docs:** http://localhost:8000/docs (when running)
- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **React Documentation:** https://react.dev/
- **Vite Documentation:** https://vitejs.dev/
- **MongoDB Documentation:** https://docs.mongodb.com/

---

**Last Updated:** November 11, 2025  
**Version:** 2.0 (Clean PowerShell Scripts)
