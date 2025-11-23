Got it ✅ — here’s your **final, full end-to-end version** of the `MamiCare_Spec.md` file rewritten word-for-word cleanly, ready to drop straight into your repo and feed directly to **Codex in VS Code**.
This includes **STEP 0 (Dataset Download & Setup)** and all the previous steps merged into a single continuous Markdown document.

---

# 🩺 MamiCare: AI Mental Health Chatbot for Pregnant & Postnatal Women

**Spec File (Codex Build Version — with Dataset Automation)**
**Version:** 0.2

---

## 0. High-Level Mission

MamiCare is an AI-powered maternal mental-health assistant that:

* Chats empathetically with pregnant and postpartum women (up to 1 year after birth).
* Screens for depression / anxiety risk using EPDS and related tools.
* Detects emotional distress from text.
* Gives stage-aware, evidence-based health guidance via Retrieval-Augmented Generation (RAG).
* Refers high-risk users to professional help.
* Protects privacy and follows ethical AI principles.

We are building an MVP first.

---

## 1. System Overview (Architecture)

**Flow:**
User → Chat UI → Backend API → NLP & ML Models → Knowledge Base (RAG) → Response to User

Main modules: Frontend, Backend, NLP pipeline, Screening & Classification, RAG, Safety logic, Database.

---

## 2. Tech Stack

| Layer           | Tools                                                 |
| --------------- | ----------------------------------------------------- |
| Frontend        | React + Tailwind                                      |
| Backend         | FastAPI (Python 3.10+)                                |
| Models          | Hugging Face Transformers, scikit-learn, spaCy, FAISS |
| DB              | MongoDB + FAISS vector store                          |
| Deployment      | Docker + Uvicorn + Gunicorn                           |
| Testing         | Pytest, Jest                                          |
| Version Control | GitHub                                                |

---

## 3. Privacy & Ethics

* No diagnosis claims.
* Informed consent notice on first use.
* High-risk text → automatic safety response.
* All logs anonymized (`user_id` UUID only).
* Data encrypted at rest (AES-256).

---

## 4. Stepwise Implementation Roadmap

---

### STEP 0 — Dataset Download & Setup

**Goal:** Ensure required datasets exist locally for training and testing.

**Create file:** `backend/app/data/download_data.py`

**Tasks**

1. Create data directory and download open datasets:

   * Maternal health risk (Kaggle dataset).
   * Emotion recognition (Hugging Face `emotion`).
   * WHO/MOH maternal health guidelines for RAG.
   * EPDS questionnaire (10 items).

```python
# backend/app/data/download_data.py
import os, requests
from zipfile import ZipFile

DATA_DIR = "backend/app/data"
os.makedirs(DATA_DIR, exist_ok=True)

# Example: emotion dataset
url = "https://huggingface.co/datasets/emotion/resolve/main/data/train.csv"
dst = os.path.join(DATA_DIR, "emotion_train.csv")

if not os.path.exists(dst):
    print("Downloading emotion dataset...")
    r = requests.get(url, timeout=60)
    with open(dst, "wb") as f:
        f.write(r.content)
    print("Downloaded:", dst)

# Placeholder for WHO/MOH PDFs
open(os.path.join(DATA_DIR, "who_guidelines.txt"), "a").close()
print("Dataset setup complete.")
```

2. Verify run via terminal:

```bash
python backend/app/data/download_data.py
```

**Acceptance criteria**

* `backend/app/data/` contains required files.
* Script does not re-download if files already exist.
* Prints “Dataset setup complete.”

---

### STEP 1 — Project Scaffolding

**Goal:** Create the base repo structure and FastAPI skeleton.

**Create folders:**

```text
mamicare/
  backend/
    app/
      __init__.py
      main.py
      routers/
      services/
      models/
      ml/
      rag/
      db/
  frontend/
    src/
    public/
  docs/
    MamiCare_Spec.md
  tests/
  docker/
.env.example
README.md
```

**Backend FastAPI minimum (`backend/app/main.py`):**

```python
from fastapi import FastAPI

app = FastAPI(
    title="MamiCare API",
    description="Maternal mental health assistant backend (MVP)",
    version="0.1"
)

@app.get("/health")
def health_check():
    return {"status": "ok"}
```

**Acceptance criteria:**

* `uvicorn backend.app.main:app --reload` runs and `/health` returns `{"status":"ok"}`.
* README has setup instructions.

---

### STEP 2 — Data Layer & User Session Model

**Goal:** Add anonymous session tracking and DB stub.

Each user object:

```json
{
  "user_id": "uuid",
  "language": "en",
  "pregnancy_stage": "antenatal" | "postnatal" | "unknown",
  "created_at": "...",
  "last_seen": "..."
}
```

**Tasks**

1. Add MongoDB connector `backend/app/db/mongo.py`
2. Service `backend/app/services/session_service.py`:

   * `get_or_create_session()`
   * `update_session_metadata()`

**Acceptance criteria**

* Create/retrieve session via `/session/init`.
* No PII stored.

---

### STEP 3 — NLP Pipeline (Intent, Sentiment, Entities)

**Goal:** Given user text, return:

```json
{
  "intent": "expressing_overwhelm",
  "sentiment": "sad",
  "symptoms": ["can't sleep", "crying a lot"]
}
```

**Tasks**

1. `intent_model.py` → DistilBERT/SVM
2. `sentiment_model.py` → RoBERTa/LSTM
3. `entity_extractor.py` → spaCy NER
4. `nlp_service.py` → aggregate outputs
5. Endpoint `/nlp/analyze` (POST `{text:"..."}`)

**Acceptance criteria**

* Returns intent/sentiment/symptoms.
* Models can start rule-based then upgrade to ML.

---

### STEP 4 — EPDS Screening Flow

**Goal:** Implement 10-item EPDS screening.

**Tasks**

1. `epds_scoring.py` with functions:

   * `score_epds(responses)`
   * Risk thresholds: 0-8 low, 9-12 moderate, 13+ high.
2. Endpoints:

   * `/screening/epds/start` → returns questions.
   * `/screening/epds/submit` → scores & risk.
3. Store result:

```json
{
  "user_id": "...",
  "timestamp": "...",
  "tool": "EPDS",
  "total_score": 14,
  "risk_level": "high"
}
```

**Acceptance criteria**

* User can take quiz, get risk level, and flag high risk.

---

### STEP 5 — Risk Classifier Service

**Goal:** Classify general chat risk (LOW/MODERATE/HIGH).

**Tasks**

1. `risk_classifier.py` → keyword rules then RandomForest/XGBoost.
2. Integrate into `nlp_service`.

**Acceptance criteria**

* `/nlp/analyze` returns `risk_level_text`.
* High-risk messages flagged for escalation.

---

### STEP 6 — RAG Module (Information Retrieval + Safe Answer)

**Goal:** Provide factual, empathetic answers.

**Tasks**

1. `rag/knowledge_base/` → store curated texts.
2. `build_index.py` → create FAISS index.
3. `rag_service.py` → `get_supportive_answer(query)`.
4. Endpoint `/chat/ask`:

   * Runs NLP, risk classifier, then RAG.
   * Returns:

```json
{
  "bot_reply": "...",
  "risk_level_text": "...",
  "escalation": false,
  "sources": ["WHO postpartum mental health"]
}
```

**Acceptance criteria**

* Educational answers with cited sources.
* High-risk skips RAG → safety message.

---

### STEP 7 — Safety & Escalation Logic

**Goal:** Trigger crisis response for high risk.

**Tasks**

1. `safety_service.py` → `generate_safety_message()`.
2. Update `/chat/ask`: if HIGH_RISK, return safety message.

**Acceptance criteria**

* “I don’t want to live” → immediate supportive message + `"escalation":true`.

---

### STEP 8 — Frontend Chat MVP

**Goal:** React chat UI + EPDS flow.

**Tasks**

1. `ChatWindow.jsx` with chat bubbles + input.
2. Store `user_id` in `localStorage`.
3. EPDS workflow with 10 questions and result.

**Acceptance criteria**

* User can chat and take screening entirely in UI.
* High risk → visible safety panel.

---

### STEP 9 — Logging & Analytics

**Goal:** Store interactions anonymously.

**Tasks**

1. `log_service.py` → `log_interaction(user_id, user_message, bot_reply, risk_level_text)`.
2. Store in MongoDB:

```json
{
  "user_id": "...",
  "timestamp": "...",
  "user_message": "...",
  "bot_reply": "...",
  "risk_level_text": "MODERATE_RISK",
  "epds_score_if_any": 12
}
```

**Acceptance criteria**

* Each chat turn recorded without PII.

---

### STEP 10 — Packaging & Deployment

**Goal:** Dockerize and test.

**Tasks**

1. `Dockerfile` for backend.
2. `docker-compose.yml` → FastAPI + MongoDB.
3. Basic tests (health, EPDS, risk, safety).

**Acceptance criteria**

* `docker compose up` runs services.
* All core tests pass.

---

## 5. Dataset References

| Purpose              | Dataset                                             | URL                                                                                                                                      |
| -------------------- | --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Maternal Health Risk | Kaggle — “Maternal Health Risk Data Set”            | [https://www.kaggle.com/datasets/csafrit2/maternal-health-risk-data](https://www.kaggle.com/datasets/csafrit2/maternal-health-risk-data) |
| Emotion Detection    | Hugging Face — `emotion`                            | [https://huggingface.co/datasets/emotion](https://huggingface.co/datasets/emotion)                                                       |
| EPDS Questions       | Clinical literature (1987 EPDS tool)                | —                                                                                                                                        |
| Knowledge Base       | WHO & MOH maternal guidelines (text chunks for RAG) | [https://www.who.int/publications/i/item/9789241516000](https://www.who.int/publications/i/item/9789241516000)                           |

---

## 6. Safety Rules for Codex

* Always use empathetic language.
* Never diagnose or prescribe.
* Trigger safety message on high-risk intent.
* Respect privacy and data protection laws.

---

## 7. Hand-Off Message to Codex

```text
Codex, build MamiCare following MamiCare_Spec.md step-by-step, beginning with STEP 0.

Rules:
- Download datasets using backend/app/data/download_data.py.
- Proceed through STEP 1 → STEP 10 in order.
- Be empathetic, factual, and safe.
- Never store personal identifiers or make clinical claims.

Start with STEP 0.
```

---

✅ **End of File — MamiCare_Spec.md**



