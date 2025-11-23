# MamiCare (MVP)

AI-assisted maternal mental health companion with multilingual support (English, Kiswahili, Gikuyu), safety escalations, and transparent model metrics. The roadmap lives in `docs/MamiCare_Spec.md`.

> 🚀 **NEW:** Want to deploy to macOS or test the full API? See [`README_DEPLOYMENT.md`](README_DEPLOYMENT.md) or [`QUICK_START.md`](QUICK_START.md)!

## 🎉 Phase 3: Complete!

**Latest Release:** Robust RAG infrastructure, natural chat conversations, optimized desktop layout.

📖 **Read the update:** [`PHASE_3_EXECUTIVE_SUMMARY.md`](PHASE_3_EXECUTIVE_SUMMARY.md)  
📊 **Quick reference:** [`PHASE_3_CHANGES.md`](PHASE_3_CHANGES.md)  
🚀 **Full documentation:** [`PHASE_3_DOCUMENTATION_INDEX.md`](PHASE_3_DOCUMENTATION_INDEX.md)

**Status:** ✅ Production-ready | **Quality:** Excellent | **Compatibility:** 100% backward compatible

## Prerequisites

- Python 3.10 or later (3.11 recommended).
- Node.js 18+ (for the React frontend).
- MongoDB (local or managed instance).
- Kaggle API credentials (`kaggle.json`) placed in `%USERPROFILE%\.kaggle\` (Windows) or `~/.kaggle/` (macOS/Linux) for dataset downloads.

## Quick Setup (Platform-Specific)

### macOS Setup (One Command!)

**⚠️ Important: Fix line endings first if you get `\r` errors:**

```bash
# Fix Windows line endings (run this once)
bash fix-line-endings.sh
```

**Then run setup:**

```bash
# Full setup (first time)
./setup_macos.sh
```

**OR** for quick launch (after initial setup):

```bash
# Launch all 3 services in separate terminal tabs
./start-3-macos.sh
```

📖 **Full macOS Guide:** See [`MACOS_SETUP.md`](MACOS_SETUP.md) for detailed instructions.

### Windows: Double-Click Setup

**Simply double-click `setup.bat`** in the project root directory.

The script will automatically:
- ✅ Create/refresh `.venv`, install `backend/requirements.txt`
- ✅ Download 11+ enhanced datasets from Hugging Face
- ✅ Process datasets for model training
- ✅ Train ML models (Intent, Sentiment, Risk Classification)
- ✅ Build multilingual RAG index
- ✅ Install Node.js frontend dependencies
- ✅ Launch MongoDB, FastAPI (http://localhost:8000), and Vite (http://localhost:5173)

**What you'll see:**
- Multiple PowerShell windows will open (one for each service)
- Setup progress displayed in the main window
- Automatic error handling (continues if some datasets unavailable)

### Command Line Alternative

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

_Re-run `setup.bat` or `setup.ps1` whenever you change dependencies, update the knowledge base, or want fresh dev servers._

See `README_SETUP.md` for detailed setup instructions and troubleshooting.

## Manual Setup (Backend)

```powershell
# 1. Virtual environment
python -m venv .venv
.\.venv\Scripts\Activate

# 2. Install dependencies
pip install --upgrade pip
pip install -r backend/requirements.txt

# 3. Configure environment variables
Copy-Item .env.example .env
# edit .env with JWT secrets, Mongo URI, external API tokens, etc.
```

### Datasets & Model Training (Step 0)

**Quick training (download + process + train all models)**:
```powershell
# Windows
powershell -ExecutionPolicy Bypass -File backend\train_all.ps1

# Linux/Mac
bash backend/train_all.sh
```

**Manual steps**:

1. Download datasets:
```powershell
python backend/app/data/download_data.py
```

This downloads/creates:
- **Core Datasets**:
  - Emotion dataset (Hugging Face `dair-ai/emotion`).
  - Maternal health risk dataset (Kaggle `csafrit2/maternal-health-risk-data`).
  - WHO guideline placeholder text.
  - EPDS questionnaire JSON.
- **Enhanced Datasets** (11+ datasets for improved model intelligence):
  - Maternal Health Conversations (for intent/sentiment training).
  - Mental Health Severity Prediction (for risk classification).
  - Depression/Anxiety Text Classification.
  - Mental Health QA (for RAG improvement).
  - GoEmotions (for fine-grained emotion analysis).
  - Reddit Mental Health Posts.
  - Mental Health Dialogues.
  - Postpartum Depression Dataset.
  - Stress/Anxiety Dataset.
  - Suicide Prevention Dataset.
  - Crisis Text Line Dataset.

2. Process datasets for training:
```powershell
python backend/app/data/process_datasets.py
```

Need to refresh the enriched manual intent corpus? Run:

```bash
python backend/scripts/augment_intent_dataset.py
```

This regenerates `backend/app/data/raw/manual_intent_expanded.json` before processing.

This creates training-ready formats in `backend/app/data/processed/`:
- `intent_training.csv` - For intent classification model training.
- `sentiment_training.csv` - For sentiment analysis model training.
- `risk_classification_training.csv` - For risk assessment model training.
- `rag_qa_enrichment.json` - For RAG knowledge base enhancement.

3. Train ML models:
```powershell
python -m backend.app.ml.train_models
```

This trains and saves models to `backend/app/models/trained/`:
- `intent_model.pkl` + `intent_vectorizer.pkl` - Intent classification
- `sentiment_model.pkl` + `sentiment_vectorizer.pkl` - Sentiment analysis
- `risk_classifier.pkl` + `risk_vectorizer.pkl` - Risk assessment
- `model_metrics.json` - Training metrics (automatically used by `/api/metrics`)

**Note**: Trained models automatically replace heuristics when available. The system falls back to heuristics if models aren't found.

See `backend/app/data/ENHANCED_DATASETS.md` for detailed information on each dataset.

**All-in-one pipeline helper**:

```bash
# Processes datasets, retrains models, and rebuilds the RAG FAISS index.
python backend/scripts/retrain_pipeline.py
```

Use `python backend/scripts/retrain_pipeline.py --skip-rag` when you only need refreshed ML artefacts.

### Build Multilingual RAG Index (Step 6)

```powershell
.\.venv\Scripts\python.exe -m backend.app.rag.build_index
```

Creates FAISS indexes under `backend/app/data/vector_store/` for English, Kiswahili, and Gikuyu knowledge base documents.
- Core guidance lives in `backend/app/data/documents/`. Add or edit localized `.txt` files (for example `maternal_positive_moments_en.txt`) and re-run this command to refresh the chatbot knowledge base.

### Run Developer API Server (Steps 1-7)

```powershell
uvicorn backend.app.main:app --reload
```

Key endpoints:
- `GET /health`
- `POST /api/session/init` - create/retrieve anonymous session (language persisted).
- `POST /api/chat/ask` - chat with multilingual RAG + safety escalation.
- `POST /api/nlp/analyze` - NLP inference only (provide `{ "text": ..., "language": "sw" }`).
- `GET /api/screening/epds/start?language=ki` and `POST /api/screening/epds/submit` - EPDS flow with translated questions and feedback.
- `GET /api/metrics` - static transparency metrics for current heuristics.

### Frontend Chat (Step 8)

```powershell
cd Project/client
npm install
npm run dev
```

The frontend expects the API under `/api`. By default it targets `http://localhost:8000/api`; override with `VITE_API_BASE_URL` if your backend runs elsewhere (include the `/api` suffix).

The React app now includes (navigate via the top navigation between Companion and Support Toolkit pages):
- Language selector (English, Kiswahili, Gikuyu) synced to the backend session.
- Chat window with improved styling, RAG responses, and crisis safety banners.
- EPDS mood check workflow rendered inline in the selected language.
- Metrics sidebar displaying heuristic performance details from `/api/metrics`.
- Authentication gate with optional TOTP 2FA:
  - Register with your email/password, login, and (optionally) enable two-factor from the header “Manage 2FA” button.
  - When 2FA is enabled, logins require the temporary token + 6-digit code before the main app unlocks.

### Logging & Analytics (Step 9)

Chat turns and screenings are stored in `interaction_logs` and `screenings` collections with language tags, risk labels, and EPDS scores. Personal identifiers remain excluded.

### Packaging & Tests (Step 10)

```powershell
pytest
```

Docker compose demo:

```powershell
cd docker
docker compose up --build
```

Services launched:
- FastAPI backend (port 8000)
- MongoDB (port 27017)

### Authentication & 2FA

- Register new dashboard users: `POST /api/auth/register` with JSON `{ "email": "...", "password": "...", "full_name": "..." }`.
- Login (`POST /api/auth/login`) returns a JWT when 2FA is disabled; if 2FA is enabled it returns a temporary token requiring verification.
- Enable TOTP 2FA:
  1. Call `POST /api/auth/2fa/setup` with the access token to receive a secret and provisioning URI.
  2. Scan the URI with any authenticator app and confirm with `POST /api/auth/2fa/enable`.
- Subsequent logins require the temp token + `POST /api/auth/2fa/verify` to obtain the final bearer token.

## Roadmap Tracking

Steps 0 through 10 are implemented, including multilingual support and transparency endpoints. Future roadmap (multilingual expansion, clinician dashboard, automated retraining, WhatsApp integration) stays captured in the spec for post-MVP iterations.
