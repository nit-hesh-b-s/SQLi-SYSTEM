"""Verify the delivered documentation and byte-identical raw evidence bundle."""

import hashlib
import json
from pathlib import Path
import re

required = [
    "README.md",
    "PLAN.md",
    "AGENTS.md",
    *[
        f"docs/{name}.md"
        for name in (
            "er_diagram",
            "relational_mapping",
            "normalization",
            "indexing",
            "concurrency",
            "dbms_mapping",
            "database_schema",
            "threat_model",
            "correlation",
            "data_acquisition",
            "decisions",
            "limitations",
            "demo_script",
            "viva_questions",
        )
    ],
    *[
        f"reports/{name}.md"
        for name in ("final_report", "final_summary", "verification_matrix", "evidence_index", "qa_progress")
    ],
]
for name in required:
    path = Path(name)
    assert path.is_file() and path.stat().st_size > 0, name
    path.read_text(encoding="utf-8")
entries = json.loads(Path("reports/evidence_bundle/manifest.json").read_text())
for item in entries:
    path = Path(item["path"])
    bundle = Path("reports/evidence_bundle") / path.relative_to("reports/evidence")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
    assert bundle.read_bytes() == path.read_bytes(), item["path"]
viva = Path("docs/viva_questions.md").read_text(encoding="utf-8")
viva_count = len(re.findall(r"^\d+\. ", viva, re.M))
assert viva_count >= 50
spec = Path("CODEX_MASTER_PROMPT.md").read_text(encoding="utf-8")
part_b = spec.split("````markdown", 1)[1].split("````", 1)[0].strip()
assert Path("AGENTS.md").read_text(encoding="utf-8-sig").strip() == part_b
assert Path("reports/release_state.json").exists()
print(
    f"{len(required)} required documents readable as UTF-8; {len(entries)} bundle files match SHA-256 and source bytes; {viva_count} viva questions; Part B instructions preserved"
)
