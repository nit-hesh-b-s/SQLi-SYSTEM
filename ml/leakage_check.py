from itertools import combinations
from pathlib import Path
import pandas as pd


def check(frame: pd.DataFrame) -> list[dict]:
    rows = []
    groups = dict(tuple(frame.groupby("split")))
    for a, b in combinations(sorted(groups), 2):
        exact = len(set(groups[a].payload_hash) & set(groups[b].payload_hash))
        templates = len(set(groups[a].group_id) & set(groups[b].group_id))
        rows.append(dict(a=a, b=b, exact_overlap=exact, template_overlap=templates))
        if exact or templates:
            raise ValueError(f"Leakage between {a} and {b}: exact={exact}, template={templates}")
    return rows


if __name__ == "__main__":
    frame = pd.read_parquet("data/processed/samples.parquet")
    report = check(frame)
    Path("reports/data/leakage.md").write_text(
        "# Leakage\n\n" + pd.DataFrame(report).to_markdown(index=False) + "\n"
    )
    print(report)
