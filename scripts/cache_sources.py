"""Package original file bytes for authorized local DVC restore, never publish a dataset."""

import argparse
import csv
import hashlib
from pathlib import Path
import zipfile

archive = Path("data/artifacts/raw_sources.zip")


def pack():
    archive.parent.mkdir(parents=True, exist_ok=True)
    records = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for row in records:
            if row["status"] not in ("ACQUIRED", "SYNTHETIC") or not row["file_name"]:
                continue
            path = Path(row["file_name"])
            body = path.read_bytes()
            assert hashlib.sha256(body).hexdigest() == row["sha256"]
            info = zipfile.ZipInfo(path.as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o444 << 16
            z.writestr(info, body)
    print("Packed original bytes into local DVC source bundle:", archive.stat().st_size, "bytes")


def restore():
    root = Path.cwd().resolve()
    allowed = (root / "data/raw").resolve()
    expected = {
        row["file_name"]: row["sha256"]
        for row in csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8"))
        if row["file_name"]
    }
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            target = (root / info.filename).resolve()
            if not target.is_relative_to(allowed) or info.filename not in expected:
                raise ValueError("Unrecognized/unsafe source bundle member")
            body = z.read(info)
            assert hashlib.sha256(body).hexdigest() == expected[info.filename]
            if target.exists():
                assert target.read_bytes() == body, "Refusing to overwrite different existing raw data"
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
            target.chmod(0o444)
    print("Restored verified source bytes; existing different files were never overwritten")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--restore", action="store_true")
    args = p.parse_args()
    restore() if args.restore else pack()
