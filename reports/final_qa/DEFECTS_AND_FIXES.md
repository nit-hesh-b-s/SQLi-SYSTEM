# Defects, causes and minimal repairs

Four source-code defects and one environment defect were corrected. Failures and test-harness corrections are retained separately; deliberate restrictions were not weakened.

| ID | Observed failure and cause | Minimal change | Regression and evidence |
|---|---|---|---|
| ENV-01 | `.venv` referenced removed v26-1117 runtime. Disposable replay of the original launcher/config exits 103: No Python at the old path. | Updated only `.venv/pyvenv.cfg` to installed bundled Python 3.12.16; old cfg backed up. No package installation/update. | runtime receipt, stale_runtime_reproducer receipt; pip check; complete Windows suite. |
| CODE-01 | NUL reached PostgreSQL as 503; unpaired surrogate reached UTF-8 request hashing as 500. Both reduce to a one-character reproducer. | `app/schemas.py`: reject NUL and non-UTF-8-representable payloads before persistence with 422. | Four invalid-text and five valid-Unicode cases in `tests/integration/test_validation_safety.py`; no partial request row. |
| CODE-02 | Rejected extra-field input containing an unpaired surrogate made the validation-error response itself fail UTF-8 encoding. | `app/main.py`: ASCII-escaped JSON for RequestValidationError; preserve 422 and JSON error structure. | Extra-field surrogate regression in `test_validation_safety.py`; initial JUnit captures actual UnicodeEncodeError. |
| CODE-03 | Simulated model NaN/infinity/out-of-range probabilities escaped into hybrid risk and decisions. This was dependency failure injection, not a claim the trusted classifier generated them. | `app/detection/scoring.py`: require finite probability in [0,1], otherwise use existing distinct rules fallback. | Four `tests/unit/test_model_output_safety.py` cases; frozen artifact/policy hashes unchanged. |
| CODE-04 | Non-ASCII authorization header caused `hmac.compare_digest` on strings to raise TypeError, yielding 500. | `app/auth.py`: compare UTF-8 byte strings with the same constant-time comparator. | Two non-ASCII headers and a long invalid token in `tests/integration/test_auth_safety.py`; 401; normal deployed API also checked. |

The 14 initial text/model regressions had 9 failures and 5 passes before repairs; the three auth cases had 2 failures and 1 pass before their fix. Final complete suite has 116 passes in each environment. Repeated runs are not summed. No database schema, dependencies, trained model, thresholds, datasets, frontend design, normal credentials or historical evidence changed.

## QA-only issues, correctly distinguished from application defects

- The bootstrap helper initially lacked the project import path; resumed provisioning reused only the owned QA container.
- The first model stub returned a list instead of NumPy's 2-D indexing contract; corrected before assessing the real probability defect.
- A huge positive nonexistent investigator ID legitimately returned an empty permitted result; an assumed 4xx expectation was corrected.
- Unpaired surrogates must be transported as escaped JSON; an early direct TestClient JSON encoder rejection was a client-side harness issue.
- Frequent Windows evidence-file replacement hit a transient file error; switched to append-only per-run JSONL and a final JSON output.
- `admin_runtime` intentionally cannot read the protected catalog. The integrity probe now uses the existing permitted app identity.
- The row-version UPDATE trigger deliberately overwrites client values with old+1. A wrong failure expectation was replaced by INSERT-boundary and trigger-behavior assertions.
- Initial CPU/RSS sampling saw only the Windows venv launcher. Superseded measurements are retained; corrected load results include the Python process family. Very short tiers have no sample and report unavailable, never zero.
- Restart evidence was strengthened to prove the actual listener closed and a different worker PID served recovery. A final shutdown check needed bounded polling for asynchronous socket/WSL forwarding cleanup; no unrelated process was terminated.
- A transient duplicate browser locator during a Streamlit rerun was resolved by a fresh DOM snapshot.

Inspect `contract_probe_before.json`, `contract_probe_refined.json`, `new_regressions_before_fix.xml`, `auth_before_fix.xml`, superseded load evidence, per-run JSONL and command receipts for the original observations. The final ledger uses final outcomes, not erased failures.
