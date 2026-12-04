import hashlib
import json
import joblib
import pandas as pd
import pytest
import sklearn
from app.detection.scoring import evaluate
from ml.train import fit_pipeline


@pytest.fixture
def trusted_model(tmp_path, monkeypatch):
    # Explicit synthetic fixtures validate behavior, not benchmark accuracy.
    data = pd.DataFrame(
        {
            "payload": ["coffee", "tea", "' OR 1=1--", "UNION SELECT 1"] * 4,
            "is_sqli": [0, 0, 1, 1] * 4,
            "source_id": "D1",
            "split": "train",
        }
    )
    model = fit_pipeline(data)
    path = tmp_path / "pipeline.joblib"
    joblib.dump(model, path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    metadata = {
        "version": "synthetic-unit-model",
        "params": {"sklearn_version": sklearn.__version__, "serialization_schema": 1},
        "thresholds": {"flag": 0.35, "reject": 0.7, "rule_weight": 0.4, "ml_weight": 0.6, "ml_flag": 0.5},
    }
    meta = tmp_path / "metadata.json"
    meta.write_text(json.dumps(metadata))
    monkeypatch.setenv("MODEL_PATH", str(path))
    monkeypatch.setenv("MODEL_METADATA_PATH", str(meta))
    monkeypatch.setenv("MODEL_SHA256", digest)
    return path, meta


@pytest.mark.parametrize(
    "mode,expected", [("rules", "rules"), ("ml", "ml"), ("hybrid", "hybrid"), ("auto", "hybrid")]
)
def test_independent_configurations(trusted_model, monkeypatch, mode, expected):
    monkeypatch.setenv("DETECTION_MODE", mode)
    result = evaluate("' OR 1=1--")
    assert result["mode"] == expected and result["decision"] != "ALLOW"


def test_bad_metadata_policy_falls_back_to_original_policy(trusted_model, monkeypatch):
    monkeypatch.setenv("DETECTION_MODE", "auto")
    path, meta = trusted_model
    body = json.loads(meta.read_text())
    body["thresholds"]["flag"] = "unsafe"
    meta.write_text(json.dumps(body))
    result = evaluate("' OR 1=1--")
    assert (
        result["mode"] == "rules" and result["model_version"] == "rules-v1" and result["decision"] == "REJECT"
    )


def test_actual_missing_model_file_is_safe(trusted_model, monkeypatch):
    monkeypatch.setenv("DETECTION_MODE", "auto")
    monkeypatch.setenv("MODEL_PATH", "models/absent-serialization-negative.joblib")
    result = evaluate("coffee")
    assert result["mode"] == "rules" and result["ml_score"] is None
