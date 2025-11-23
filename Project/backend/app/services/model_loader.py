"""Service to load trained ML models."""

from __future__ import annotations

import pickle
from pathlib import Path
from typing import Optional

# Models are stored in backend/models/trained
# Path: backend/app/services/ -> backend/app/ -> backend/ -> backend/models/trained
MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models" / "trained"
# Ensure directory exists
MODELS_DIR.mkdir(parents=True, exist_ok=True)


def load_intent_model():
    """Load trained intent classification model."""
    model_path = MODELS_DIR / "intent_model.pkl"
    vectorizer_path = MODELS_DIR / "intent_vectorizer.pkl"
    
    if not model_path.exists() or not vectorizer_path.exists():
        return None, None
    
    with model_path.open("rb") as f:
        model = pickle.load(f)
    with vectorizer_path.open("rb") as f:
        vectorizer = pickle.load(f)
    
    return model, vectorizer


def load_sentiment_model():
    """Load trained sentiment analysis model."""
    model_path = MODELS_DIR / "sentiment_model.pkl"
    vectorizer_path = MODELS_DIR / "sentiment_vectorizer.pkl"
    
    if not model_path.exists() or not vectorizer_path.exists():
        return None, None
    
    with model_path.open("rb") as f:
        model = pickle.load(f)
    with vectorizer_path.open("rb") as f:
        vectorizer = pickle.load(f)
    
    return model, vectorizer


def load_risk_classifier():
    """Load trained risk classification model."""
    model_path = MODELS_DIR / "risk_classifier.pkl"
    vectorizer_path = MODELS_DIR / "risk_vectorizer.pkl"
    
    if not model_path.exists() or not vectorizer_path.exists():
        return None, None
    
    with model_path.open("rb") as f:
        model = pickle.load(f)
    with vectorizer_path.open("rb") as f:
        vectorizer = pickle.load(f)
    
    return model, vectorizer


def load_model_metrics() -> dict:
    """Load trained model metrics from JSON."""
    metrics_path = MODELS_DIR / "model_metrics.json"
    
    if not metrics_path.exists():
        return {}
    
    try:
        import json
        with metrics_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
            # Validate structure
            if isinstance(data, dict):
                return data
            return {}
    except (json.JSONDecodeError, IOError, OSError, Exception) as exc:
        # Log but don't fail - return empty dict to use heuristics
        print(f"[warn] Could not load model metrics: {exc}")
        return {}

