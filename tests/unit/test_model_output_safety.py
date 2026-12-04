"""Dependency failure injection never changes the trusted artifact or policy."""

import math

import numpy as np
import pytest


@pytest.mark.parametrize("score", [float("nan"), float("inf"), -0.1, 1.1])
def test_invalid_probability_uses_safe_rules_fallback(monkeypatch, score):
    from app.detection.scoring import evaluate

    class InvalidOutput:
        def predict_proba(self, payloads):
            return np.array([[1 - score, score]])

    monkeypatch.setenv("DETECTION_MODE", "hybrid")
    monkeypatch.delenv("MODEL_SHA256", raising=False)
    monkeypatch.setattr("app.detection.scoring.load_verified", lambda *args: InvalidOutput())
    result = evaluate("' OR 1=1--")
    assert result["mode"] == "rules"
    assert result["ml_score"] is None
    assert result["model_version"] == "rules-v1"
    assert result["decision"] == "REJECT"
    assert math.isfinite(result["risk_score"]) and 0 <= result["risk_score"] <= 1
