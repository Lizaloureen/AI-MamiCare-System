"""EPDS scoring utilities."""

from __future__ import annotations

from typing import Iterable, List

RiskLevel = str


def score_epds(responses: Iterable[int]) -> int:
    values = list(responses)
    if len(values) != 10:
        raise ValueError("EPDS requires exactly 10 responses.")
    if any(value < 0 or value > 3 for value in values):
        raise ValueError("EPDS responses must be between 0 and 3.")
    return sum(values)


def classify_epds_risk(total_score: int) -> RiskLevel:
    if total_score >= 13:
        return "HIGH"
    if total_score >= 9:
        return "MODERATE"
    return "LOW"
