"""Observed data quality, review queues and class plots; no claimed human adjudication."""

import json
import os
from pathlib import Path
import pandas as pd
from app.detection.rules import detect
from app.services import redact


def profile(frame: pd.DataFrame) -> None:
    folder = Path("reports/data/profiles")
    folder.mkdir(parents=True, exist_ok=True)
    for source, group in frame.groupby("source_id"):
        info = {
            "source": source,
            "rows": len(group),
            "columns": list(group),
            "nulls": group.isna().sum().to_dict(),
            "class_counts": group.label_orig.value_counts().to_dict(),
            "human_verified_count": 0,
            "label_error_rate": None,
            "note": "Publisher labels retained; automated rule disagreement is not a verified label error.",
        }
        (folder / f"{source}.json").write_text(json.dumps(info, indent=2, default=int), encoding="utf-8")
        if source in ("D1", "D2"):
            sample = group.groupby("label_orig", group_keys=False).sample(n=100, random_state=42).copy()
            sample["payload_redacted"] = sample.payload.fillna("").map(redact)
            scores = sample.payload.fillna("").map(detect)
            sample["automatic_rule_label"] = [int(s["score"] >= 0.35) for s in scores]
            sample["rule_ids"] = [",".join(r["id"] for r in s["matches"]) for s in scores]
            sample["human_status"] = "PENDING"
            sample["human_label"] = ""
            sample[
                [
                    "source_id",
                    "row_id",
                    "label_orig",
                    "payload_redacted",
                    "automatic_rule_label",
                    "rule_ids",
                    "human_status",
                    "human_label",
                ]
            ].to_csv(folder / f"{source}_review_queue.csv", index=False)
            info["automatically_screened_count"] = len(sample)
            info["automatic_disagreement_count"] = int(
                (sample.label_orig.astype(int) != sample.automatic_rule_label).sum()
            )
            (folder / f"{source}.json").write_text(json.dumps(info, indent=2, default=int), encoding="utf-8")


def class_chart(frame: pd.DataFrame) -> None:
    os.environ.setdefault("MPLCONFIGDIR", str(Path(".tools/mplconfig").resolve()))
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    chart = frame.groupby(["source_id", "is_sqli"]).size().unstack(fill_value=0)
    ax = chart.plot.bar(figsize=(9, 4), color=["#2dd4bf", "#f97316"])
    ax.set_ylabel("Rows after sanitation and cross-source exclusions")
    ax.set_title("Observed source/label distribution — authentic datasets")
    ax.legend(["Source label benign", "Source label SQLi"])
    plt.tight_layout()
    plt.savefig("reports/data/class_distribution.png", dpi=150)
    plt.close()
