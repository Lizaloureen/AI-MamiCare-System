import pytest

from backend.app.ml.epds_scoring import classify_epds_risk, score_epds


def test_epds_score_requires_ten_answers():
    with pytest.raises(ValueError):
        score_epds([0] * 9)


def test_epds_classification_thresholds():
    assert classify_epds_risk(5) == "LOW"
    assert classify_epds_risk(10) == "MODERATE"
    assert classify_epds_risk(14) == "HIGH"
