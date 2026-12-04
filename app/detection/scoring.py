from pathlib import Path
import json
import os
from time import perf_counter
import yaml
import hashlib
import sklearn
import math
from app.detection.rules import detect
from app.detection.ml_model import load_verified


def evaluate(payload: str) -> dict:
    started = perf_counter()
    rules = detect(payload)
    initial = yaml.safe_load(Path("config/detection.yaml").read_text())
    cfg = initial.copy()
    ml_score = None
    version = "rules-v1"
    fallback = "model unavailable"
    try:
        mode = os.environ.get("DETECTION_MODE", "auto")
        if mode == "rules":
            raise ValueError("rules-only configuration selected")
        metadata_path = Path(os.environ.get("MODEL_METADATA_PATH", "models/metadata.json"))
        metadata = json.loads(metadata_path.read_text())
        trusted = os.environ.get("MODEL_SHA256", "")
        if not trusted:
            anchor = json.loads(Path("config/model_trust.json").read_text())
            if anchor["metadata_sha256"] != hashlib.sha256(metadata_path.read_bytes()).hexdigest():
                raise ValueError("metadata digest mismatch")
            trusted = anchor["artifact_sha256"]
            if anchor["version"] != metadata["version"]:
                raise ValueError("trusted model version mismatch")
        if (
            metadata["params"].get("serialization_schema") != 1
            or metadata["params"].get("sklearn_version") != sklearn.__version__
        ):
            raise ValueError("incompatible model schema/library")
        model = load_verified(Path(os.environ.get("MODEL_PATH", "models/pipeline.joblib")), trusted)
        ml_score = float(model.predict_proba([payload])[0, 1])
        if not math.isfinite(ml_score) or not 0 <= ml_score <= 1:
            raise ValueError("invalid model probability")
        version = metadata["version"]
        cfg.update(metadata["thresholds"])
        if mode == "ml":
            cfg.update(rule_weight=0.0, ml_weight=1.0, flag=cfg["ml_flag"])
            cfg["reject"] = max(cfg["reject"], cfg["flag"])
            version += "-ml"
        if not all(
            isinstance(cfg[k], (int, float)) and math.isfinite(cfg[k]) and 0 <= cfg[k] <= 1
            for k in ("flag", "reject", "rule_weight", "ml_weight")
        ):
            raise ValueError("invalid model policy values")
        if cfg["flag"] > cfg["reject"] or abs(cfg["rule_weight"] + cfg["ml_weight"] - 1) > 1e-9:
            raise ValueError("invalid model policy ordering/weights")
        if mode not in ("auto", "hybrid", "ml"):
            raise ValueError("unknown detector configuration")
        fallback = None
    except Exception as exc:
        # Corrupt optional artifacts must not prevent rules and mandatory audit processing.
        fallback = "model unavailable: " + type(exc).__name__
        ml_score = None
        version = "rules-v1"
        cfg = initial.copy()
    risk = (
        rules["score"]
        if ml_score is None
        else cfg["rule_weight"] * rules["score"] + cfg["ml_weight"] * ml_score
    )
    decision = "REJECT" if risk >= cfg["reject"] else "FLAG" if risk >= cfg["flag"] else "ALLOW"
    return dict(
        rule_score=rules["score"],
        ml_score=ml_score,
        risk_score=risk,
        classification="sqli" if decision != "ALLOW" else "benign",
        decision=decision,
        reasons={"rules": rules["matches"], "fallback": fallback, "model_version": version},
        model_version=version,
        latency_ms=(perf_counter() - started) * 1000,
        mode="rules" if ml_score is None else "ml" if cfg["rule_weight"] == 0 else "hybrid",
    )
