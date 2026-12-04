"""Bounded acquisition from public endpoints; provenance and safe zip extraction."""

import argparse
import csv
import hashlib
from pathlib import Path
import zipfile
import requests

SOURCES = {
    "D1": ("sajid576/sql-injection-dataset", "Primary SQLi dataset"),
    "D2": ("syedsaqlainhussain/sql-injection-dataset", "SQLiV3 held-out"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(archive: Path, root: Path) -> None:
    root = root.resolve()
    with zipfile.ZipFile(archive) as z:
        if sum(i.file_size for i in z.infolist()) > 1_000_000_000:
            raise ValueError("archive exceeds size bound")
        for i in z.infolist():
            target = (root / i.filename).resolve()
            if not target.is_relative_to(root) or (i.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("unsafe archive member")
        z.extractall(root)


def fetch(url: str, path: Path) -> None:
    with requests.get(url, timeout=(15, 90), stream=True) as r:
        r.raise_for_status()
        size = 0
        with path.with_suffix(".part").open("wb") as f:
            for chunk in r.iter_content(1024 * 1024):
                size += len(chunk)
                if size > 500_000_000:
                    raise ValueError("download exceeds bound")
                f.write(chunk)
    path.with_suffix(".part").replace(path)


def acquire() -> None:
    import kagglehub

    for source, (slug, _) in SOURCES.items():
        root = Path("data/raw") / source
        root.mkdir(parents=True, exist_ok=True)
        if not list(root.glob("*.csv")):
            kagglehub.dataset_download(slug, output_dir=str(root))
    from ml.recover_sources import main

    main()


def verify() -> None:
    records = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    checked = 0
    for r in records:
        if r["status"] == "ACQUIRED":
            path = Path(r["file_name"])
            assert (
                path.is_file() and sha(path) == r["sha256"] and path.stat().st_size == int(r["size_bytes"])
            ), r["file_name"]
            checked += 1
    print(f"Checked {checked} acquired files; blocked sources are not acquired")
    if not any(r["source_id"] == "D1" and r["status"] == "ACQUIRED" for r in records):
        raise SystemExit("BLOCKED: D1 unavailable")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    verify() if args.verify else acquire()
