"""Record phase status without marking unexecuted requirements passed."""

import argparse
import json
from datetime import datetime, timezone
import subprocess
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("phase", type=int)
p.add_argument("status", choices=["PASS", "PARTIAL", "BLOCKED", "FAIL"])
p.add_argument("summary")
args = p.parse_args()
phase, status = args.phase, args.status
evidence = [
    f
    for f in sorted(Path(f"reports/evidence/phase_{phase}").glob("*.json"))
    if "command" in json.loads(f.read_text())
]
if not evidence:
    raise SystemExit("Cannot checkpoint without execution evidence")
records = [json.loads(f.read_text()) for f in evidence]
entry = f"\n### Phase {phase}: {args.summary}\n- Status: {status}\n- Date / environment: {datetime.now(timezone.utc).isoformat()}; Windows, Python 3.12.14\n"
entry += (
    "- Commands run / outputs / exit codes: "
    + "; ".join(
        f'`{subprocess.list2cmdline(r["command"])}` → {r["exit_code"]} ({f.name})'
        for r, f in zip(records, evidence)
    )
    + "\n"
)
entry += (
    f"- Test counts, bugs, files, fixes, blockers: see raw evidence and phase notes below; {args.summary}\n"
)
entry += f'- Evidence paths: reports/evidence/phase_{phase}/\n- Exit criteria met: {"yes" if status=="PASS" else "no; required checks outstanding"}\n'
with Path("reports/qa_progress.md").open("a", encoding="utf-8") as f:
    f.write(entry)
plan = Path("PLAN.md").read_text()
lines = plan.splitlines()
for i, line in enumerate(lines):
    if line.startswith(f"| {phase} |"):
        cells = line.split("|")
        cells[4] = f" {status} "
        lines[i] = "|".join(cells)
plan = "\n".join(lines) + "\n"
if status == "PASS":
    plan = plan.replace(f"- [ ] Phase {phase}\n", f"- [x] Phase {phase}\n")
Path("PLAN.md").write_text(plan)
print(f"Phase {phase}: {status}; {len(evidence)} evidence records")
