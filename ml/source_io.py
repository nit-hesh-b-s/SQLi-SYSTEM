"""Strict source decoding and auditable label recovery, without changing payload syntax."""

from pathlib import Path
import pandas as pd


def read_csv(path: Path) -> tuple[pd.DataFrame, str]:
    prefix = path.read_bytes()[:4]
    encoding = "utf-16" if prefix[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    return pd.read_csv(path, encoding=encoding, encoding_errors="strict"), encoding


def harmonize(path: Path, source: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    raw, encoding = read_csv(path)
    columns = {c.lower().strip(): c for c in raw if not c.lower().startswith("unnamed")}
    payload = columns.get("query") or columns.get("sentence") or columns.get("payload")
    label = columns.get("label") or columns.get("type")
    if not payload or not label:
        raise ValueError(f"Unrecognized source schema: {path.name}")
    labels = raw[label].astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
    extras = [c for c in raw if c.lower().startswith("unnamed")]
    recovery = []
    valid = []
    for index, row in raw.iterrows():
        original = labels.loc[index]
        nonempty = [str(row[c]).strip() for c in extras if pd.notna(row[c]) and str(row[c]).strip()]
        # A missing label with a lone binary tail has an unambiguous shifted-label repair.
        if pd.isna(original) and len(nonempty) == 1 and nonempty[0] in ("0", "1"):
            labels.loc[index] = nonempty[0]
            recovery.append({"row_id": index, "action": "recover_binary_label_from_lone_extra_column"})
            valid.append(True)
        elif pd.notna(original) and original in ("0", "1") and not nonempty:
            valid.append(True)
        else:
            valid.append(False)
            recovery.append({"row_id": index, "action": "quarantine_ambiguous_schema_or_label"})
    result = pd.DataFrame(
        {
            "payload": raw[payload],
            "label_orig": labels,
            "source_id": source,
            "row_id": [path.as_posix() + ":" + str(i) for i in raw.index],
            "category": "unknown",
            "encoding": encoding,
        }
    )
    return result.loc[valid].reset_index(drop=True), pd.DataFrame(recovery, columns=["row_id", "action"])
