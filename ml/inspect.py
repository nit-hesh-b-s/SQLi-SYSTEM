"""Profile acquired source files independently of primary-data availability."""

import csv
import json
from pathlib import Path
import pandas as pd
from app.services import redact


def profile_available() -> None:
    records = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    files = [
        r
        for r in records
        if r["status"] == "ACQUIRED"
        and (
            (r["source_id"] in ("D1", "D2") and r["file_name"].lower().endswith(".csv"))
            or r["file_name"].endswith("SQLiV5.json")
        )
    ]
    for record in files:
        path = Path(record["file_name"])
        frame = pd.read_json(path) if path.suffix == ".json" else pd.read_csv(path)
        label = next((c for c in frame if c.lower() in ("label", "type")), None)
        info = {
            "source": record["source_id"],
            "file": record["file_name"],
            "sha256": record["sha256"],
            "rows": len(frame),
            "columns": frame.columns.tolist(),
            "dtypes": {c: str(t) for c, t in frame.dtypes.items()},
            "nulls": {c: int(v) for c, v in frame.isna().sum().items()},
            "label_counts": {str(k): int(v) for k, v in frame[label].value_counts().items()} if label else {},
            "human_reviewed": 0,
            "agent_label_reviewed": 0,
            "note": "Schema profile only; sample display is not label adjudication",
        }
        target = Path("reports/data")
        target.mkdir(exist_ok=True)
        (target / f'{record["source_id"]}_profile.json').write_text(json.dumps(info, indent=2))
        samples = frame.groupby(label).head(20).copy() if label else frame.head(20).copy()
        samples = samples.map(lambda v: redact(str(v)) if isinstance(v, str) else v)
        (target / f'{record["source_id"]}_profile.md').write_text(
            "# Source profile\n\n"
            + json.dumps(info, indent=2)
            + "\n\nRedacted observed samples (up to 20 per class):\n\n"
            + samples.to_markdown(index=False)
        )
        print(json.dumps(info, indent=2))


if __name__ == "__main__":
    profile_available()
