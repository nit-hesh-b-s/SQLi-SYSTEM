"""Record measured file schemas without publishing original dataset rows."""

import csv
import hashlib
import json
from pathlib import Path
import pandas as pd
from ml.source_io import read_csv


def main():
    records = list(csv.DictReader(Path("data/manifest.csv").open(encoding="utf-8")))
    profiles = []
    for record in records:
        name = record["file_name"]
        info = dict(
            record,
            rows=None,
            columns=None,
            class_distribution=None,
            missing_values=None,
            human_verified_count=0,
            label_error_rate=None,
        )
        if name:
            path = Path(name)
            info["checksum_verified"] = hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
            assert info["checksum_verified"]
            if path.suffix.lower() == ".csv":
                try:
                    frame, encoding = read_csv(path)
                except pd.errors.ParserError as exc:
                    # Profile malformed unused publisher variants without silently
                    # skipping lines or treating them as model-eligible examples.
                    encoding = (
                        "utf-16" if path.read_bytes()[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
                    )
                    with path.open(encoding=encoding, newline="") as stream:
                        reader = csv.reader(stream)
                        header = next(reader)
                        widths = {}
                        for row in reader:
                            widths[len(row)] = widths.get(len(row), 0) + 1
                    info.update(
                        rows=sum(widths.values()),
                        columns=header,
                        encoding=encoding,
                        field_width_counts=widths,
                        schema_note=str(exc),
                        eligible=False,
                    )
                    profiles.append(info)
                    continue
                info["encoding"] = encoding
                info.update(rows=len(frame), columns=list(frame), missing_values=frame.isna().sum().to_dict())
                label = next((c for c in frame if c.lower() in ("label", "is_sqli", "class")), None)
                if label:
                    info["class_distribution"] = frame[label].value_counts(dropna=False).astype(int).to_dict()
            elif path.suffix.lower() == ".json":
                value = json.loads(path.read_text(encoding="utf-8-sig"))
                if isinstance(value, dict):
                    info["class_distribution"] = {k: len(v) for k, v in value.items() if isinstance(v, list)}
                    info["rows"] = sum(info["class_distribution"].values())
                    info["columns"] = ["publisher category", "payload string"]
            else:
                info["schema_note"] = (
                    "Raw HTTP stream or reference document; not a labelled tabular dataset. See source-specific pipeline profile."
                )
        profiles.append(info)
    Path("reports/data/source_file_profiles.json").write_text(
        json.dumps(profiles, indent=2, default=str), encoding="utf-8"
    )
    print(
        "Measured",
        len(profiles),
        "manifest entries; no payload rows exported; human adjudication remains pending",
    )


if __name__ == "__main__":
    main()
