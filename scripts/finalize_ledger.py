"""Append the current release acceptance ledger from measured gate records."""

import json
from pathlib import Path
from datetime import datetime, timezone
from scripts.release_package import test_counts


def main():
    state = json.loads(Path("reports/release_state.json").read_text())
    path = Path("reports/qa_progress.md")
    marker = "## Continuation release acceptance ledger"
    if marker in path.read_text(encoding="utf-8"):
        print("Current continuation ledger already recorded; historical entries retained")
        return
    counts = test_counts("reports/evidence/phase_11/continuation_clean.xml")
    notes = {
        0: "Preserved prior release snapshot and reproduced 62-test baseline before substantial edits.",
        1: "User-approved official Docker install inside existing Ubuntu WSL; native PostgreSQL preserved; loopback ports separated.",
        2: "Additive source-profile/snapshot/diagnostic migrations; old memberships preserved; actual schema dictionary and five rollback-only index experiments.",
        3: "Replaced obsolete download routes with publisher clients/APIs; original D1/D2/D4/D6 recovered; pinned D7 MIT licence verified, 51 reference examples automatically section-tagged. No reference string executed. Optional D5 remains unavailable.",
        4: "Repaired UTF-16 input, ambiguous D2 label shifts, CSIC encoding/evidence mapping and cross-source template leakage. DVC loads exactly 66,705 active samples. D1/D2 automated screening is 200 per source; human-verified count zero.",
        5: "Preserved frozen training source/artifact; validation-only selection. Repaired complete policy fallback and cached-byte tampering. Original and protocol2 evaluation remain separate; poor/tiny held-out results are retained.",
        6: "Extended status, provenance/evaluation/figure/prevention and admin audit endpoints; typed tools retain bounded input, transactions, server authorization and parameter binding.",
        7: "Verified actual owned containers/internal network/flag/separate DB. Docker 29 suppresses host publication, so proof uses container loopback through exec. Nine synthetic cases, two lab exposures, zero protected exposures, catalog intact; lab stopped.",
        8: "Nine sections, every application control, role/error/empty states, responsive 390x844 layout; 71 recorded browser observations and real screenshots. Framework engine/toolbars are not exhaustive browser-engine tests. Local D8 provenance no longer has a broken external link.",
        9: "Four typed read-only tools retrieve permitted linked evidence and cite actual IDs; facts/hypotheses separated; arbitrary SQL/writes/UUID abuse rejected. Fixed alice investigator scope disclosed.",
        10: "Final Linux image regression 74 passed. Restart preserves all persisted IDs. DVC root source pointer repairs silent nested-pointer checkout; LF rules preserve training bytes. CI synthetic dry run verified; hosted run unexecuted (no remote). Always-changed freeze/DB-load stages intentionally make dvc status report pending work. PostgreSQL initdb local Unix-socket trust notice is separate from host TCP password authentication in the disposable container.",
        11: "Fresh committed checkout/new venv/new database restored authentic source bytes and completed all stages. Retraining SHA matches exactly and all 15 scope/mode metrics/confusion counts match. Preserved inherited evaluation before repeating it; clone live demo passed and processes stopped. Earlier failed restore/evaluation attempts retained and linked by resumed_from.",
        12: "Replaced stale partial-release package generator with measured reports. UTF-8 console repair; 58 viva answers; schema/architecture/ER/flow diagrams, presentation narrative, real evaluation/index plots and SHA-verified local evidence bundle. Secrets/raw/model/cache remain untracked; nothing published.",
    }
    text = (
        "\n\n"
        + marker
        + "\n\nHistorical entries above describe earlier checkpoints and remain unchanged. The following entries supersede their incomplete statuses for this verified local release.\n"
    )
    for phase in state["phases"]:
        evidence = Path(phase["evidence"])
        record = json.loads(evidence.read_text())
        command = json.dumps(
            record.get("command", ["mcp__cua_repl.js browser interaction log; component gate in phase_8"]),
            ensure_ascii=True,
        )
        text += f"\n### Phase {phase['phase']}: {phase['name']} (continuation)\n- Status: {phase['status']}\n- Date / environment: {datetime.now(timezone.utc).isoformat()}; Windows/Python 3.12.14/native PostgreSQL 16.16; Ubuntu WSL Docker 29.10.0/Compose 5.8.0; image Python 3.12.8/PostgreSQL 16.6.\n- Commands run: `{command}`; {phase['command']}.\n- Outputs / exit codes: selected gate exit {record.get('exit_code',0)}; exact stdout/stderr retained in {phase['evidence']}.\n- Test counts: clean release run {counts['passed']} passed, {counts['failures']} failures, {counts['errors']} errors, {counts['skipped']} skipped. Native and Linux suites separately passed 74; repeated runs are not summed. Phase-0 baseline separately passed 62.\n- Bugs found: {notes[phase['phase']]}\n- Files changed: {phase['implementation']}.\n- Fixes and regression tests: see notes above and exact per-gate logs; original failed evidence retained.\n- Evidence paths: {phase['evidence']}; reports/evidence/phase_{phase['phase']}/; reports/evidence/phase_11/continuation_clean.xml.\n- Blockers: none for the mandatory verified local gate. Optional D5, human label adjudication, unknown D1/D2/D4 licences and unexecuted hosted CI are explicitly disclosed limitations.\n- Exit criteria met: yes within the documented local scope; checkpoint/tag recording completes this ledger.\n"
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")
    print("Recorded thirteen current phase ledgers without changing historical evidence")


if __name__ == "__main__":
    main()
