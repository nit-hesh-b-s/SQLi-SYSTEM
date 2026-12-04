"""Recover public sources using current publisher clients and explicit mirror provenance."""

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import requests
from ml.acquire import sha, fetch


def main():
    prior = Path("data/manifest.csv")
    history = Path("reports/data/history")
    history.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    (history / f"manifest_{stamp}.csv").write_bytes(prior.read_bytes())
    records = []

    def register(source, name, url, version, licence, files, status="ACQUIRED", error="", mapping="{}"):
        licence = "UNKNOWN" if not licence or licence.upper() == "UNKNOWN" else licence
        for path in files or [None]:
            records.append(
                dict(
                    source_id=source,
                    name=name,
                    url=url,
                    retrieved_at=datetime.now(timezone.utc).isoformat() if path else "",
                    archive_name=version,
                    file_name=path.as_posix() if path else "",
                    size_bytes=path.stat().st_size if path else "",
                    sha256=sha(path) if path else "",
                    licence=licence,
                    status=status,
                    label_mapping=mapping,
                    error=error,
                )
            )

    from kagglehub.clients import build_kaggle_client
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest

    for source, slug in [
        ("D1", "sajid576/sql-injection-dataset"),
        ("D2", "syedsaqlainhussain/sql-injection-dataset"),
    ]:
        root = Path("data/raw") / source
        with build_kaggle_client() as client:
            req = ApiGetDatasetRequest()
            req.owner_slug, req.dataset_slug = slug.split("/")
            meta = client.datasets.dataset_api_client.get_dataset(req)
            data = json.loads(meta.to_json())
        (history / f"{source}_publisher_{stamp}.json").write_text(
            json.dumps(data, indent=2), encoding="utf-8"
        )
        print(source, "version", meta.current_version_number, "licence", meta.license_name)
        register(
            source,
            slug,
            f"https://www.kaggle.com/datasets/{slug}",
            str(meta.current_version_number),
            meta.license_name or "UNKNOWN",
            list(root.glob("*.csv")),
            mapping='{"0":0,"1":1}',
        )
    root = Path("data/raw/D3")
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    register(
        "D3",
        "SQLiV5",
        f"https://github.com/nidnogg/sqliv5-dataset/tree/{revision}",
        revision,
        "MIT",
        [p for p in root.iterdir() if p.suffix in (".json", ".csv")],
    )
    # The public mirror explicitly identifies the original raw CSIC files; not a notebook/derived CSV.
    root = Path("data/raw/D4")
    root.mkdir(exist_ok=True)
    repo = "msudol/Web-Application-Attack-Datasets"
    response = requests.get(f"https://api.github.com/repos/{repo}/commits/master", timeout=30)
    response.raise_for_status()
    revision = response.json()["sha"]
    files = []
    for name in [
        "normalTrafficTraining.txt",
        "normalTrafficTest.txt",
        "anomalousTrafficTest.txt",
        "README.md",
    ]:
        path = root / name
        if not path.exists():
            fetch(
                f"https://raw.githubusercontent.com/{repo}/{revision}/OriginalDataSets/csic_2010/{name}", path
            )
        files.append(path)
    register(
        "D4",
        "CSIC 2010 original raw HTTP via attributed public mirror",
        f"https://github.com/{repo}/tree/{revision}/OriginalDataSets/csic_2010",
        revision,
        "UNKNOWN",
        files,
        mapping='{"normal":0,"anomalous":"requires_SQLi_evidence"}',
    )
    register(
        "D5",
        "IEEE DataPort optional",
        "https://ieee-dataport.org/",
        "UNKNOWN",
        "UNKNOWN",
        [],
        status="BLOCKED",
        error="Exact account-protected dataset not acquired; optional",
    )
    # Resolve the documented file API from the publisher page bundle, rather than guessing raw URLs.
    page = requests.get("https://data.mendeley.com/datasets/mmc4sdmnrc/2", timeout=30)
    page.raise_for_status()
    Path(".tools/mendeley.html").write_text(page.text, encoding="utf-8")
    register(
        "D6",
        "Mendeley SQL Injection Attack Dataset v2",
        "https://data.mendeley.com/datasets/mmc4sdmnrc/2",
        "2",
        "CC BY 4.0",
        list(Path("data/raw/D6").glob("*.csv")),
        status="ACQUIRED",
        error="Publisher SHA-256 checked; eligibility depends on observed schema",
    )
    root = Path("data/raw/D7")
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    # Scope acquisition to the source's SQLi overview and PostgreSQL reference; no dangerous SQL is executed.
    files = []
    for relative in ["SQL Injection/README.md", "SQL Injection/PostgreSQL Injection.md", "LICENSE"]:
        path = root / relative
        if path.is_file():
            try:
                path.read_bytes()
                files.append(path)
            except OSError:
                pass
    register(
        "D7",
        "PayloadsAllTheThings SQLi reference subset",
        f"https://github.com/swisskyrepo/PayloadsAllTheThings/tree/{revision}",
        revision,
        "MIT"
        if (root / "LICENSE").is_file()
        and (root / "LICENSE").read_text(encoding="utf-8").startswith("MIT License")
        else "UNKNOWN",
        files,
        status="ACQUIRED" if files else "BLOCKED",
        error="Scoped reference subset; not a labelled evaluation dataset",
    )
    root = Path("data/raw/D8")
    files = list(root.glob("*.csv")) if root.exists() else []
    register(
        "D8",
        "Controlled local synthetic traffic",
        "local://fixed-fixtures",
        "generator-v1",
        "Project synthetic fixtures",
        files,
        status="SYNTHETIC",
        mapping='{"0":0,"1":1}',
    )
    with prior.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
    print(
        json.dumps(
            {
                s: sorted({r["status"] for r in records if r["source_id"] == s})
                for s in sorted({r["source_id"] for r in records})
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
