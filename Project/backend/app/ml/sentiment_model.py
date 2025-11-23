"""Sentiment analysis using trained ML models with heuristic fallback."""

from __future__ import annotations

from typing import List

from ..services.model_loader import load_sentiment_model

_ML_MODEL = None
_ML_VECTORIZER = None


def _load_trained_model():
    """Lazy load trained ML model."""
    global _ML_MODEL, _ML_VECTORIZER
    if _ML_MODEL is None:
        _ML_MODEL, _ML_VECTORIZER = load_sentiment_model()
    return _ML_MODEL, _ML_VECTORIZER


class SentimentAnalyzer:
    def __init__(self) -> None:
        self.positive_keywords: List[str] = [
            "hopeful",
            "excited",
            "grateful",
            "happy",
            "content",
            "joyful",
            "proud",
        ]
        self.negative_keywords: List[str] = [
            "sad",
            "down",
            "depressed",
            "crying",
            "tired",
            "scared",
            "anxious",
            "worried",
            "overwhelmed",
        ]

    def _heuristic_sentiment(self, text: str) -> str:
        lowered = text.lower()
        if any(word in lowered for word in self.positive_keywords):
            return "positive"
        if any(word in lowered for word in self.negative_keywords):
            return "sad"
        return "neutral"

    def predict(self, text: str) -> str:
        """Predict sentiment using trained model or fallback to heuristics."""
        # Try trained ML model first
        model, vectorizer = _load_trained_model()
        heuristic = self._heuristic_sentiment(text)
        if model is not None and vectorizer is not None:
            try:
                text_vec = vectorizer.transform([text])
                prediction = model.predict(text_vec)[0]
                # Allow lightweight override when model is neutral but heuristics detect strong signal.
                if prediction == "neutral" and heuristic != "neutral":
                    return heuristic
                if prediction == "sad" and heuristic == "positive":
                    return heuristic
                if prediction == "positive" and heuristic == "sad":
                    return heuristic
                return prediction
            except Exception:
                # Fallback to heuristics if ML model fails
                pass

        # Fallback to heuristic keywords
        return heuristic


sentiment_analyzer = SentimentAnalyzer()
