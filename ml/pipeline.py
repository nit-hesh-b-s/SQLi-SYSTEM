"""Sixteen explicit, reproducible DVC transformations. Missing D1 fails closed."""

import argparse
import csv
import json
from pathlib import Path
from urllib.parse import unquote
import pandas as pd
import yaml
from ml.acquire import verify
from ml.preprocess import exact_key, template
from ml.split_dataset import split_primary
from ml.leakage_check import check
from ml.source_io import harmonize


def log(stage, data):
    path = Path(f"reports/data/{stage:02d}.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str))
    print(json.dumps(data, default=str))


def read_sources():
    manifest = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    if not any(r["source_id"] == "D1" and r["status"] == "ACQUIRED" for r in manifest):
        raise RuntimeError("BLOCKED: D1 primary archive is required; no synthetic substitution")
    frames = []
    for source in ("D1", "D2", "D5", "D6"):
        for rec in manifest:
            if (
                rec["source_id"] != source
                or not rec["file_name"].lower().endswith(".csv")
                or rec["status"] != "ACQUIRED"
            ):
                continue
            if source == "D2" and Path(rec["file_name"]).name != "SQLiV3.csv":
                continue  # V1/V2 are acquired provenance, not independent evaluation scopes.
            if source == "D6":
                import pandas as _pd

                preview = _pd.read_csv(rec["file_name"], nrows=1)
                if not any(c.lower() in ("query", "sentence", "payload") for c in preview):
                    continue  # Numeric-only optional source is incompatible with text classifier.
            frame, repairs = harmonize(Path(rec["file_name"]), source)
            repairs.to_csv(f"reports/data/{source}_schema_actions.csv", index=False)
            frames.append(frame)
    p = Path("data/raw/D3/SQLiV5.json")
    if p.exists():
        d = pd.DataFrame(json.loads(p.read_text()))
        original = Path("data/raw/D3/SQLiV3.json")
        originals = {r["pattern"] for r in json.loads(original.read_text())} if original.exists() else set()
        # V5 includes originals; provenance only supports tagging new strings as candidate mutations.
        d = d[~d.pattern.isin(originals)]
        frames.append(
            pd.DataFrame(
                dict(
                    payload=d.pattern,
                    label_orig=d.type,
                    source_id="D3",
                    row_id=["SQLiV5.json:" + str(i) for i in d.index],
                    category="adversarial_candidate",
                )
            )
        )
    from ml.csic import parse_requests

    for rec in manifest:
        if rec["source_id"] == "D4" and rec["status"] == "ACQUIRED" and rec["file_name"].endswith(".txt"):
            content = Path(rec["file_name"]).read_bytes()
            try:
                raw = content.decode("utf-8")
            except UnicodeDecodeError:
                raw = content.decode("latin-1")
            parsed = pd.DataFrame(parse_requests(raw, "anomalous" in rec["file_name"].lower()))
            if parsed.empty:
                continue
            excluded = parsed[parsed.is_sqli.isna()]
            excluded[["row_id", "category", "label_basis"]].to_csv(
                "reports/data/D4_other_attack_exclusions.csv", index=False
            )
            parsed = parsed[parsed.is_sqli.notna()].copy()
            parsed["source_id"] = "D4"
            parsed["label_orig"] = parsed.is_sqli.astype(int).astype(str)
            parsed["row_id"] = rec["file_name"] + ":" + parsed.row_id
            frames.append(parsed[["payload", "label_orig", "source_id", "row_id", "category"]])
    return pd.concat(frames, ignore_index=True)


def stage(n):
    Path("data/interim").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    if n == 1:
        verify()
        import os
        import stat

        for rec in csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")):
            if rec["status"] == "ACQUIRED":
                p = Path(rec["file_name"])
                os.chmod(p, stat.S_IREAD | stat.S_IRGRP | stat.S_IROTH)
                if p.stat().st_mode & stat.S_IWUSR:
                    raise RuntimeError("Could not enforce raw read-only mode")
        log(
            n,
            {
                "verified": True,
                "raw_policy": "raw files chmod read-only; hashes checked; no raw transformations",
            },
        )
        return
    if n == 2:
        df = read_sources()
        from ml.profile_data import profile

        profile(df)
        for source, group in df.groupby("source_id"):
            Path(f"reports/data/{source}_pipeline_profile.md").write_text(
                f"# {source} profile\n\nRows: {len(group)}\n\nColumns: {list(group)}\n\nNulls: {group.isna().sum().to_dict()}\n\nLabels: {group.label_orig.value_counts().to_dict()}\n\nSample row IDs per class: "
                + str(group.groupby("label_orig").row_id.apply(lambda s: s.head(20).tolist()).to_dict())
            )
        log(n, {"rows": len(df), "profiles": sorted(df.source_id.unique().tolist())})
        return
    if n == 3:
        df = read_sources()
    elif n <= 14:
        df = pd.read_parquet(f"data/interim/{n-1:02d}.parquet")
    else:
        df = pd.read_parquet("data/processed/samples.parquet")
    info = {"input_rows": len(df)}
    if n == 4:
        mapping = yaml.safe_load(Path("config/label_map.yaml").read_text())
        df["is_sqli"] = [
            mapping.get(source, {}).get(str(label).lower())
            for source, label in zip(df.source_id, df.label_orig)
        ]
        if df.is_sqli.isna().any():
            raise ValueError("Unmapped label; require reviewed config/label_map.yaml")
        df["is_sqli"] = df.is_sqli.astype(int)
    if n == 5:
        empty = (
            df.payload.isna()
            | df.payload.astype(str).str.strip().eq("")
            | df.payload.astype(str).str.contains("\x00", regex=False)
        )
        df[empty].to_csv("reports/data/empty_rows.csv", index=False)
        df = df[~empty]
    if n == 6:
        df["payload_decoded"] = df.payload.map(unquote)
    if n == 7:
        original = df.payload.copy()
        df["payload_hash"] = df.payload.map(exact_key)
        assert df.payload.equals(original), "Hash stage changed stored SQL syntax"
    if n == 8:
        # Conflict identities are retained for stage 9 before first-row exact deduplication.
        conflicts = df[df.groupby("payload_hash").is_sqli.transform("nunique") > 1]
        conflicts.to_csv("reports/data/conflicts.csv", index=False)
        df = df[~df.payload_hash.isin(conflicts.payload_hash)]
        df[df.duplicated("payload_hash")].to_csv("reports/data/dedupe_log.csv", index=False)
        df = df.drop_duplicates("payload_hash")
    if n == 9:
        assert (df.groupby("payload_hash").is_sqli.nunique() <= 1).all()
        info["policy"] = "All conflicting exact-label rows excluded before splitting, with traceable row IDs"
    if n == 10:
        df["group_id"] = df.payload.map(template)
    if n == 11:
        seen = set()
        retained = []
        for source in ["D1", "D2", "D3", "D4", "D5", "D6"]:
            group = df[df.source_id == source]
            keep = group[~group.group_id.isin(seen)]
            removed = group[group.group_id.isin(seen)]
            removed.to_csv(f"reports/data/overlap_{source}.csv", index=False)
            retained.append(keep)
            seen.update(keep.group_id)
        df = pd.concat(retained, ignore_index=True)
    if n == 12:
        info["class_counts"] = df.groupby(["source_id", "is_sqli"]).size().to_dict().__str__()
        info["oversampling"] = "none"
        from ml.profile_data import class_chart

        class_chart(df)
    if n == 13:
        primary = split_primary(df[df.source_id == "D1"])
        rest = df[df.source_id != "D1"].copy()
        rest["split"] = rest.source_id.map(lambda s: "adversarial" if s == "D3" else "heldout")
        df = pd.concat([primary, rest], ignore_index=True)
        info["target_ratios"] = {"train": 0.7, "val": 0.15, "test": 0.15}
        info["actual_counts"] = df.groupby(["source_id", "split", "is_sqli"]).size().to_dict().__str__()
    if n == 14:
        df.to_parquet("data/processed/samples.parquet", index=False)
        for scope, group in df.groupby(["source_id", "split"]):
            group.to_parquet(f"data/processed/{scope[0]}_{scope[1]}.parquet", index=False)
    if n == 15:
        from ml.load_samples import load

        load(df)
    if n == 16:
        info["pairs"] = check(df)
        Path("reports/data/leakage.md").write_text("# Leakage report\n\n" + json.dumps(info, indent=2))
    if 3 <= n <= 14:
        df.to_parquet(f"data/interim/{n:02d}.parquet", index=False)
    info["output_rows"] = len(df)
    log(n, info)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--stage", type=int, choices=range(1, 17), required=True)
    stage(p.parse_args().stage)
