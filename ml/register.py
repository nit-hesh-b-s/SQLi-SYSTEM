"""Register trusted local model/data/evaluation facts in a fresh DB without retraining."""

import hashlib
import json
import os
from pathlib import Path
import psycopg
from psycopg.types.json import Jsonb
from ml.load_samples import load_manifest


def main():
    meta = json.loads(Path("models/metadata.json").read_text())
    assert hashlib.sha256(Path("models/pipeline.joblib").read_bytes()).hexdigest() == meta["artifact_sha256"]
    with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"]) as conn:
        load_manifest(conn)
        for suffix, kind in [("", "hybrid"), ("-ml", "ml-only")]:
            params = {**meta["params"], "artifact_sha256": meta["artifact_sha256"], "kind": kind}
            conn.execute(
                """insert into model_runs(model_version,git_sha,data_hash,params,thresholds) values(%s,%s,%s,%s,%s)
              on conflict(model_version) do nothing""",
                (
                    meta["version"] + suffix,
                    meta.get("git_sha", "SEE_PARAMS"),
                    meta["data_hash"],
                    Jsonb(params),
                    Jsonb(meta["thresholds"]),
                ),
            )
        run = conn.execute(
            "select model_run_id from model_runs where model_version=%s", (meta["version"],)
        ).fetchone()[0]
        active = Path("reports/metrics/active.json")
        directory = (
            Path(json.loads(active.read_text())["evaluation_dir"])
            if active.exists()
            else Path("reports/metrics") / meta["version"]
        )
        for path in directory.glob("*.json"):
            report = json.loads(path.read_text())
            if "baselines" not in report:
                continue
            for mode, metrics in report["baselines"].items():
                for metric, value in metrics.items():
                    if isinstance(value, (int, float)) or value is None:
                        conn.execute(
                            "insert into evaluation_metrics values(%s,%s,%s,%s) on conflict do nothing",
                            (run, report["scope"], "v2_" + mode + "_" + metric, value),
                        )
    print("Verified local model, data sources and available evaluation metrics registered; no retraining")


if __name__ == "__main__":
    main()
