"""Risk classification using trained ML models with heuristic fallback."""

from __future__ import annotations

from typing import Iterable, List

_ML_MODEL = None
_ML_VECTORIZER = None


def _load_trained_model():
    """Lazy load trained ML model."""
    global _ML_MODEL, _ML_VECTORIZER
    if _ML_MODEL is None:
        from ..services.model_loader import load_risk_classifier

        _ML_MODEL, _ML_VECTORIZER = load_risk_classifier()
    return _ML_MODEL, _ML_VECTORIZER


class RiskClassifier:
    def __init__(self) -> None:
        self.high_risk_indicators: List[str] = [
            "suic",
            "suicidal",
            "suicide",
            "kill myself",
            "kill",
            "killing",
            "kill my baby",
            "kill the baby",
            "kill baby",
            "murder",
            "murdering",
            "murder myself",
            "cut myself",
            "cutting myself",
            "burn myself",
            "burning myself",
            "take poison",
            "drinking poison",
            "ingest poison",
            "die baby",
            "hurt my baby",
            "hurt the baby",
            "harm my baby",
            "harm the baby",
            "want to kill myself",
            "thinking of ending my life",
            "hurt myself",
            "end it all",
            "ending it all",
            "self-harm",
            "harm myself",
            "cannot go on",
            "want to die",
            "wanna die",
            "should die",
            "better off dead",
            "kujiua",
            "kujinyonga",
            "kujiumiza",
            "kujitupa",
            "kujitendea",
            "kujitakia kifo",
            "kujidhuru",
            "kujichoma",
            "kujikatakata",
            "kumeza sumu",
            "kunywa sumu",
            "kujipa sumu",
            "kuua mtoto",
            "ua mtoto",
            "kuumiza mtoto",
            "kudhurumu mtoto",
            "irathime",
            "kwihuta",
            "kwihutha",
            "kwinoinia",
            "kumeca sumu",
            "kuua mwana",
            "kuumiza mwana",
        ]
        self.moderate_risk_indicators: List[str] = [
            "hopeless",
            "helpless",
            "panic attack",
            "overwhelmed",
            "very anxious",
        ]

    def assess(self, text: str, sentiment: str, symptoms: Iterable[str]) -> str:
        """Assess risk using trained model or fallback to heuristics."""
        lowered = text.lower()
        symptom_list = list(symptoms)

        high_risk_flagged = any(keyword in lowered for keyword in self.high_risk_indicators)

        # Immediate heuristic escalation for explicit high-risk language
        if high_risk_flagged:
            return "HIGH_RISK"

        # Try trained ML model first
        model, vectorizer = _load_trained_model()
        if model is not None and vectorizer is not None:
            try:
                text_vec = vectorizer.transform([text])
                proba_lookup = {}
                if hasattr(model, "predict_proba"):
                    try:
                        probabilities = model.predict_proba(text_vec)[0]
                        classes = getattr(model, "classes_", [])
                        proba_lookup = {
                            str(label): float(prob) for label, prob in zip(classes, probabilities)
                        }
                    except Exception:
                        proba_lookup = {}
                prediction = model.predict(text_vec)[0]
                if prediction != "HIGH_RISK":
                    return prediction

                high_confidence = proba_lookup.get("HIGH_RISK", 0.0)
                alternate_confidence = max(
                    proba_lookup.get("LOW_RISK", 0.0),
                    proba_lookup.get("MODERATE_RISK", 0.0),
                )
                strong_negative_context = sentiment == "sad" or bool(symptom_list)
                borderline_high_risk = (
                    high_confidence < 0.75 or (high_confidence - alternate_confidence) < 0.15
                )

                if borderline_high_risk or not strong_negative_context:
                    return "MODERATE_RISK" if strong_negative_context else "LOW_RISK"

                return "HIGH_RISK"
            except Exception:
                # Fallback to heuristics if ML model fails
                pass

        # Fallback to heuristic keywords
        if sentiment == "sad" and any(
            symptom in lowered for symptom in ("hopeless", "can't sleep", "crying")
        ):
            return "MODERATE_RISK"

        if any(keyword in lowered for keyword in self.moderate_risk_indicators):
            return "MODERATE_RISK"

        if sentiment == "sad" or bool(symptom_list):
            return "LOW_RISK"

        return "LOW_RISK"


risk_classifier = RiskClassifier()
