"""Tag source D7 reference examples by section, never execute or benchmark them."""

import csv
import json
from pathlib import Path
import pandas as pd


def main():
    mapping = [
        ("second order", "second_order"),
        ("stacked", "stacked"),
        ("union", "union"),
        ("boolean", "boolean_blind"),
        ("time based", "time_based"),
        ("error based", "error_based"),
        ("authentication bypass", "tautology"),
        ("comment", "comment"),
    ]
    rows = []
    headings = []
    for record in csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")):
        if record["source_id"] != "D7" or not record["file_name"].endswith(".md"):
            continue
        category = "unknown"
        inside = False
        for line_number, line in enumerate(
            Path(record["file_name"]).read_text(encoding="utf-8").splitlines(), 1
        ):
            if line.startswith("#") and not inside:
                candidate = next((c for word, c in mapping if word in line.lower()), None)
                if candidate:
                    category = candidate
                    headings.append(
                        dict(file=record["file_name"], line=line_number, heading=line, category=category)
                    )
                elif line.startswith("## "):
                    category = "unknown"
            elif line.startswith("```"):
                inside = not inside
            elif inside and line.strip() and category != "unknown":
                rows.append(
                    dict(
                        source_id="D7",
                        row_id=f"{record['file_name']}:{line_number}",
                        payload=line,
                        category=category,
                        status="REFERENCE",
                        label_basis="automatic document-section tag; not adjudicated",
                        excluded_from_primary=True,
                    )
                )
    assert rows
    destination = Path("data/interim/D7_reference_categories.parquet")
    destination.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(destination, index=False)
    pd.DataFrame(headings).to_csv("reports/data/D7_reference_categories.csv", index=False)
    counts = pd.DataFrame(rows).category.value_counts().to_dict()
    result = dict(
        rows=len(rows),
        category_counts=counts,
        licence="MIT (pinned repository LICENSE)",
        eligibility="Reference coverage only; never train/tune/main benchmark; no reference string executed",
        human_verified_count=0,
    )
    Path("reports/data/D7_reference_coverage.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
