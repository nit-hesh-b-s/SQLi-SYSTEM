import hashlib
import joblib
import pandas as pd
import pytest
from ml.train import fit_pipeline
from ml.evaluate import metrics
from app.detection.ml_model import load_verified


def fixture():
    return pd.DataFrame(
        dict(
            payload=["coffee", "orange juice", "' OR 1=1--", "UNION SELECT 1"] * 4,
            is_sqli=[0, 0, 1, 1] * 4,
            source_id="D1",
            split="train",
        )
    )


@pytest.mark.parametrize("split", ["val", "test", "heldout", "adversarial"])
def test_no_fit_on_non_train(split):
    frame = fixture()
    frame.loc[0, "split"] = split
    with pytest.raises(ValueError):
        fit_pipeline(frame)


def test_save_load_and_hash_enforcement(tmp_path):
    # Synthetic fixture exercises serialization; no accuracy/evaluation claim is made.
    model = fit_pipeline(fixture())
    path = tmp_path / "trusted.joblib"
    joblib.dump(model, path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    restored = load_verified(path, digest)
    assert (model.predict(["coffee"]) == restored.predict(["coffee"])).all()
    with pytest.raises(ValueError):
        load_verified(path, "0" * 64)
    path.write_bytes(path.read_bytes() + b"corruption")
    with pytest.raises(ValueError):
        load_verified(path, digest)


def test_undefined_metrics_are_null():
    result = metrics([0, 0], [0.1, 0.2], 0.5)
    assert result["recall"] is None and result["precision"] is None and result["roc_auc"] is None
