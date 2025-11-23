"""Training scripts for intent, sentiment, and risk classification models."""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import numpy as np
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import classification_report, f1_score, precision_score, recall_score
    from sklearn.model_selection import train_test_split
except ImportError:
    print("[warn] Required ML packages not installed. Install with: pip install scikit-learn pandas numpy")
    raise

from ..core.config import settings

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models" / "trained"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

DATA_DIR = Path(settings.data_dir)
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_DIR / "raw"


def train_intent_model() -> Dict[str, float]:
    """Train intent classification model."""
    print("[info] Training intent classification model...")
    
    # Load processed data
    train_file = PROCESSED_DIR / "intent_training.csv"
    if not train_file.exists():
        print("[warn] No intent training data found. Processing datasets...")
        from ..data.process_datasets import process_conversations_for_intent
        process_conversations_for_intent()
        if not train_file.exists():
            print("[error] Could not create intent training data")
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    df = pd.read_csv(train_file)
    df = df.dropna(subset=["text", "intent"])
    
    if len(df) < 100:
        print("[warn] Insufficient training data for intent model")
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["intent"], test_size=0.2, random_state=42, stratify=df["intent"]
    )
    
    # Use TF-IDF + Logistic Regression for faster training
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    
    # Save model
    model_path = MODELS_DIR / "intent_model.pkl"
    vectorizer_path = MODELS_DIR / "intent_vectorizer.pkl"
    
    with model_path.open("wb") as f:
        pickle.dump(model, f)
    with vectorizer_path.open("wb") as f:
        pickle.dump(vectorizer, f)
    
    print(f"[ok] Intent model trained: Precision={precision:.3f}, Recall={recall:.3f}, F1={f1:.3f}")
    print(f"[ok] Model saved to {model_path}")
    
    return {"precision": float(precision), "recall": float(recall), "f1": float(f1)}


def train_sentiment_model() -> Dict[str, float]:
    """Train sentiment analysis model."""
    print("[info] Training sentiment analysis model...")
    
    train_file = PROCESSED_DIR / "sentiment_training.csv"
    if not train_file.exists():
        print("[warn] No sentiment training data found. Processing datasets...")
        from ..data.process_datasets import process_for_sentiment
        process_for_sentiment()
        if not train_file.exists():
            print("[error] Could not create sentiment training data")
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    df = pd.read_csv(train_file)
    df = df.dropna(subset=["text", "sentiment"])
    
    if len(df) < 100:
        print("[warn] Insufficient training data for sentiment model")
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["sentiment"], test_size=0.2, random_state=42, stratify=df["sentiment"]
    )
    
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    
    model_path = MODELS_DIR / "sentiment_model.pkl"
    vectorizer_path = MODELS_DIR / "sentiment_vectorizer.pkl"
    
    with model_path.open("wb") as f:
        pickle.dump(model, f)
    with vectorizer_path.open("wb") as f:
        pickle.dump(vectorizer, f)
    
    print(f"[ok] Sentiment model trained: Precision={precision:.3f}, Recall={recall:.3f}, F1={f1:.3f}")
    print(f"[ok] Model saved to {model_path}")
    
    return {"precision": float(precision), "recall": float(recall), "f1": float(f1)}


def train_risk_classifier() -> Dict[str, float]:
    """Train risk classification model."""
    print("[info] Training risk classification model...")
    
    train_file = PROCESSED_DIR / "risk_classification_training.csv"
    if not train_file.exists():
        print("[warn] No risk training data found. Processing datasets...")
        from ..data.process_datasets import process_for_risk_classification
        process_for_risk_classification()
        if not train_file.exists():
            print("[error] Could not create risk training data")
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    df = pd.read_csv(train_file)
    df = df.dropna(subset=["text", "risk_level"])
    
    if len(df) < 100:
        print("[warn] Insufficient training data for risk model")
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["risk_level"], test_size=0.2, random_state=42, stratify=df["risk_level"]
    )
    
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    model = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    precision = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)
    
    model_path = MODELS_DIR / "risk_classifier.pkl"
    vectorizer_path = MODELS_DIR / "risk_vectorizer.pkl"
    
    with model_path.open("wb") as f:
        pickle.dump(model, f)
    with vectorizer_path.open("wb") as f:
        pickle.dump(vectorizer, f)
    
    print(f"[ok] Risk classifier trained: Precision={precision:.3f}, Recall={recall:.3f}, F1={f1:.3f}")
    print(f"[ok] Model saved to {model_path}")
    
    return {"precision": float(precision), "recall": float(recall), "f1": float(f1)}


def train_all_models() -> Dict[str, Dict[str, float]]:
    """Train all models and return metrics."""
    print("\n[info] Starting model training pipeline...")
    print(f"[info] Models will be saved to: {MODELS_DIR}\n")
    
    metrics = {}
    
    try:
        metrics["intent"] = train_intent_model()
    except Exception as exc:
        print(f"[error] Intent model training failed: {exc}")
        metrics["intent"] = {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    try:
        metrics["sentiment"] = train_sentiment_model()
    except Exception as exc:
        print(f"[error] Sentiment model training failed: {exc}")
        metrics["sentiment"] = {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    try:
        metrics["risk"] = train_risk_classifier()
    except Exception as exc:
        print(f"[error] Risk classifier training failed: {exc}")
        metrics["risk"] = {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    # Save metrics to JSON
    metrics_path = MODELS_DIR / "model_metrics.json"
    with metrics_path.open("w") as f:
        json.dump(metrics, f, indent=2)
    
    print("\n[ok] Model training complete!")
    print(f"[info] Metrics saved to: {metrics_path}")
    
    return metrics


if __name__ == "__main__":
    train_all_models()

