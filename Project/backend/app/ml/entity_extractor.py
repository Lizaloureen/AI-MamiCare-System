"""Extract symptom phrases using lightweight heuristics."""

from __future__ import annotations

from typing import List


class SymptomExtractor:
    def __init__(self) -> None:
        self.symptom_keywords: List[str] = [
            "can't sleep",
            "insomnia",
            "crying",
            "anxious",
            "panic",
            "no appetite",
            "exhausted",
            "tired",
            "headache",
            "sad",
            "hopeless",
        ]

    def extract(self, text: str) -> List[str]:
        lowered = text.lower()
        return [keyword for keyword in self.symptom_keywords if keyword in lowered]


symptom_extractor = SymptomExtractor()

