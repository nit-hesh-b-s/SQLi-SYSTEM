"""Train D1 train only; select hyperparameters and thresholds on validation only."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import joblib
import sklearn
import numpy as np
import pandas as pd
import psycopg
from psycopg.types.json import Jsonb
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from app.detection.rules import detect


def fit_pipeline(train: pd.DataFrame, ngram=(2, 5), class_weight="balanced") -> Pipeline:
    if train.empty or set(train.split) != {"train"} or set(train.source_id) != {"D1"}:
        raise ValueError("fit accepts D1 train rows only")
    pipeline = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(analyzer="char", ngram_range=ngram, max_features=60000, sublinear_tf=True),
            ),
            ("classifier", LogisticRegression(class_weight=class_weight, random_state=42, max_iter=500)),
        ]
    )
    pipeline.fit(train.payload.tolist(), train.is_sqli.to_numpy())
    return pipeline


def select_threshold(scores, labels):
    candidates = []
    for threshold in np.linspace(0.05, 0.95, 37):
        positive = scores >= threshold
        negatives = labels == 0
        fpr = float(positive[negatives].mean()) if negatives.any() else None
        recall = float(positive[labels == 1].mean()) if (labels == 1).any() else None
        if fpr is not None and recall is not None and fpr <= 0.05:
            candidates.append((recall, -fpr, float(threshold)))
    if not candidates:
        raise ValueError("No validation threshold satisfies FPR <= .05; no production threshold selected")
    return max(candidates)


def main():
    if not Path("data/processed/samples.parquet").exists():
        raise SystemExit(
            "BLOCKED: verified D1 train/validation data required; run the primary DVC pipeline after acquisition"
        )
    frame = pd.read_parquet("data/processed/samples.parquet")
    train = frame[(frame.source_id == "D1") & (frame.split == "train")]
    val = frame[(frame.source_id == "D1") & (frame.split == "val")]
    if val.empty or val.is_sqli.nunique() != 2:
        raise ValueError("Both validation classes required")
    rules = np.array([detect(p)["score"] for p in val.payload])
    choices = []
    for gram in [(2, 5), (3, 5)]:
        for class_weight in [None, "balanced"]:
            model = fit_pipeline(train, gram, class_weight)
            scores = model.predict_proba(val.payload.tolist())[:, 1]
            for rw in [0.4, 0.7]:
                combined = rw * rules + (1 - rw) * scores
                objective = select_threshold(combined, val.is_sqli.to_numpy())
                choices.append((objective, model, gram, class_weight, rw))
    objective, model, gram, cw, rw = max(choices, key=lambda c: c[0])
    digest = hashlib.sha256(Path("data/processed/samples.parquet").read_bytes()).hexdigest()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    source_hash = hashlib.sha256(
        b"".join(
            Path(p).read_bytes()
            for p in ("ml/train.py", "ml/preprocess.py", "ml/split_dataset.py", "app/detection/rules.py")
        )
    ).hexdigest()
    version = "char-logreg-" + digest[:10] + "-" + source_hash[:10]
    ml_objective = select_threshold(model.predict_proba(val.payload.tolist())[:, 1], val.is_sqli.to_numpy())
    thresholds = {
        "flag": objective[2],
        "reject": max(0.7, objective[2]),
        "rule_weight": rw,
        "ml_weight": 1 - rw,
        "ml_flag": ml_objective[2],
        "rules_flag": 0.35,
    }
    params = {
        "ngram": gram,
        "class_weight": cw,
        "seed": 42,
        "fit_scope": "D1/train",
        "tune_scope": "D1/val",
        "train_rows": len(train),
        "val_rows": len(val),
        "objective": "maximize recall at validation FPR<=0.05",
        "validation_recall": objective[0],
        "validation_fpr": -objective[1],
        "source_fingerprint": source_hash,
        "git_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], text=True).strip()),
        "sklearn_version": sklearn.__version__,
        "serialization_schema": 1,
        "validation_ml_recall": ml_objective[0],
        "validation_ml_fpr": -ml_objective[1],
    }
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/pipeline.joblib")
    artifact_hash = hashlib.sha256(Path("models/pipeline.joblib").read_bytes()).hexdigest()
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
        run = conn.execute(
            """insert into model_runs(model_version,git_sha,data_hash,params,thresholds)
         values(%s,%s,%s,%s,%s) on conflict(model_version) do update set params=excluded.params,thresholds=excluded.thresholds returning model_run_id""",
            (version, sha, digest, Jsonb({**params, "artifact_sha256": artifact_hash}), Jsonb(thresholds)),
        ).fetchone()[0]
    metadata = {
        "git_sha": sha,
        "version": version,
        "model_run_id": run,
        "artifact_sha256": artifact_hash,
        "data_hash": digest,
        "params": params,
        "thresholds": thresholds,
    }
    Path("models/metadata.json").write_text(json.dumps(metadata, indent=2))
    Path("config/model_trust.json").write_text(
        json.dumps(
            {
                "version": version,
                "artifact_sha256": artifact_hash,
                "metadata_sha256": hashlib.sha256(Path("models/metadata.json").read_bytes()).hexdigest(),
                "serialization_schema": 1,
            },
            indent=2,
        )
    )
    Path("config/thresholds.json").write_text(json.dumps(metadata, indent=2))
    Path("reports/metrics/threshold_selection.json").write_text(json.dumps(metadata, indent=2))
    with Path("docs/decisions.md").open("a") as f:
        f.write(
            "\n- Validation-only model selection: "
            + json.dumps(params)
            + "; weights "
            + str(rw)
            + "/"
            + str(1 - rw)
            + ".\n"
        )
    print("Trained trusted local model; pin MODEL_SHA256 to", artifact_hash, "before runtime loading.")


if __name__ == "__main__":
    main()
