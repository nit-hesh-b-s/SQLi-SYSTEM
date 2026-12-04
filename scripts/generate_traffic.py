"""D8 labels originate from fixed fixtures, never the model."""

import csv
import io
from pathlib import Path
from scripts.prevention import ATTACKS

path = Path("data/raw/D8/fixtures.csv")
path.parent.mkdir(parents=True, exist_ok=True)
buffer = io.StringIO(newline="")
w = csv.DictWriter(buffer, fieldnames=["payload", "is_sqli", "category", "source_id", "status"])
w.writeheader()
w.writerows(
    dict(**a, is_sqli=int(a["category"] != "benign"), source_id="D8", status="SYNTHETIC") for a in ATTACKS
)
body = buffer.getvalue().encode("utf-8")
if path.exists():
    if path.read_bytes() != body:
        raise FileExistsError("Refusing to overwrite different existing synthetic source bytes")
else:
    path.write_bytes(body)
print("D8: nine explicitly synthetic fixed fixtures; no external targets")
