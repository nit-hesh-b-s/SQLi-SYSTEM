import pytest
from app.detection.rules import detect
from app.detection.scoring import evaluate

CASES = [
    ("' OR 1=1--", "tautology"),
    ("0 UNION SELECT 1", "union"),
    ("1 AND 2>1", "boolean_blind"),
    ("1 AND pg_sleep(0)", "time_based"),
    ("EXTRACTVALUE(1,'x')", "error_based"),
    ("1; SELECT 1", "stacked"),
    ("'--", "comment"),
    ("profile='x' OR 1=1--", "second_order"),
]


@pytest.fixture(autouse=True)
def rules_configuration(monkeypatch):
    monkeypatch.setenv("DETECTION_MODE", "rules")


@pytest.mark.parametrize("payload,category", CASES)
def test_all_categories(payload, category):
    result = detect(payload)
    assert category in {m["category"] for m in result["matches"]}
    assert all(0 <= m["span"][0] < m["span"][1] <= len(payload) for m in result["matches"])
    assert evaluate(payload)["decision"] != "ALLOW"


@pytest.mark.parametrize(
    "payload", ["coffee", "order by date please", "O'Reilly", "hello world", "", "a union of friends"]
)
def test_benign(payload):
    assert evaluate(payload)["decision"] == "ALLOW"


def test_missing_model_safe_fallback(monkeypatch):
    monkeypatch.setenv("DETECTION_MODE", "auto")
    monkeypatch.setenv("MODEL_PATH", "models/absent-for-negative-test.joblib")
    monkeypatch.delenv("MODEL_SHA256", raising=False)
    result = evaluate("' OR 1=1--")
    assert result["model_version"] == "rules-v1"
    assert result["ml_score"] is None
    assert result["reasons"]["fallback"]


def test_url_decode_and_sql_tokens():
    assert detect("%27%20OR%201%3D1--")["matches"]
    assert detect("SELECT 1")["tokens"]


def test_bounded_nested_input_does_not_crash_tokenizer():
    assert evaluate("(" * 4096)["decision"] == "ALLOW"


def test_failed_model_metadata_cannot_leave_ml_score_on_fallback(monkeypatch):
    monkeypatch.setenv("DETECTION_MODE", "auto")
    monkeypatch.setenv("MODEL_SHA256", "0" * 64)
    from pathlib import Path
    import app.detection.scoring as scoring

    original = Path.read_text

    def read(path, *args, **kwargs):
        if path.as_posix() == "models/metadata.json":
            import json
            import sklearn

            return json.dumps(
                {
                    "thresholds": {},
                    "params": {"serialization_schema": 1, "sklearn_version": sklearn.__version__},
                }
            )
        return original(path, *args, **kwargs)

    class FakeModel:
        def predict_proba(self, rows):
            return [[0.0, 1.0]]

    monkeypatch.setattr(Path, "read_text", read)
    monkeypatch.setattr(scoring, "load_verified", lambda *args: FakeModel())
    result = scoring.evaluate("coffee")
    assert result["ml_score"] is None and result["model_version"] == "rules-v1"
    assert result["decision"] == "ALLOW"
