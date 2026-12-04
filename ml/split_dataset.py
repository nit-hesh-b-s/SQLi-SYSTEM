import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split


def split_primary(frame: pd.DataFrame) -> pd.DataFrame:
    if set(frame.source_id) != {"D1"}:
        raise ValueError("Only D1 can enter primary train/validation/test splits")
    grouped = frame.groupby("group_id").is_sqli.agg(lambda s: int(s.mean() >= 0.5)).reset_index()
    train, rest = train_test_split(grouped, test_size=0.30, stratify=grouped.is_sqli, random_state=42)
    val, test = train_test_split(rest, test_size=0.50, stratify=rest.is_sqli, random_state=42)
    mapping = {
        g: split for split, group in [("train", train), ("val", val), ("test", test)] for g in group.group_id
    }
    # Improve row/class ratios while retaining indivisible template families and deterministic allocation.
    counts = (
        frame.groupby(["group_id", "is_sqli"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=[0, 1], fill_value=0)
    )
    names = ["train", "val", "test"]
    totals = np.array(
        [counts.loc[[g for g, s in mapping.items() if s == name]].sum().to_numpy() for name in names],
        dtype=float,
    )
    target = np.array([0.7, 0.15, 0.15])[:, None] * counts.sum().to_numpy()[None, :]
    order = (
        counts.sample(frac=1, random_state=42).sort_values(by=[0, 1], ascending=False, kind="stable").index
    )
    for _ in range(4):
        moved = False
        for group in order:
            current = names.index(mapping[group])
            vector = counts.loc[group].to_numpy()
            if np.any(totals[current] - vector <= 0):
                continue
            best = float((((totals - target) ** 2) / (target + 1)).sum())
            chosen = current
            for destination in range(3):
                if destination == current:
                    continue
                candidate = totals.copy()
                candidate[current] -= vector
                candidate[destination] += vector
                loss = float((((candidate - target) ** 2) / (target + 1)).sum())
                if loss < best - 1e-9:
                    best, chosen = loss, destination
            if chosen != current:
                totals[current] -= vector
                totals[chosen] += vector
                mapping[group] = names[chosen]
                moved = True
        if not moved:
            break
    result = frame.copy()
    result["split"] = result.group_id.map(mapping)
    return result
