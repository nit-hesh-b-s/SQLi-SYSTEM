# Final project QA report

The authorized local QA work is complete within the executed scope. Four confirmed source-code defects and one stale-runtime environment defect were repaired with targeted changes. No application redesign, database reset, schema migration, dependency upgrade, frozen-model retraining, threshold tuning, external exploitation or publication occurred.

## Results

- Original regression baseline: 74 passed.
- Final regression:116 unique cases passed in Windows Python and the same 116 separately passed in the packaged Linux image.
- Extended deterministic contracts:383 verified, 0 final failures.
- Overall ledger: **626 distinct recorded check IDs, 626 verified, 0 final failures,0 blocked executions,0 skipped executions**. This includes regression cases, functional scenarios, preprocessing stages, frozen metric comparisons, browser observations and operational probes; it is not 626 unit tests or a claim of exhaustive coverage. Repeated runs of an identical case are counted once. Scope exclusions below were never counted as passes.
- Nine dashboard sections were exercised through actual browser interactions, including submission, triage, incident update, report/model filters, empty pagination, role-specific audit and cited investigation.
- All 16 preprocessing stages reproduced byte-identical processed data from the existing authorized DVC cache. Training stage was not executed. All 15 frozen scope/mode metric sets matched.
- Bounded 100-client loads and actual service/database failure/recovery workflows passed. A 205-alert investigation verified the 200-event cap.
- All 16 original normal-database table digests match; 14 requests, 14 detections, 11 alerts, 3 incidents, 72 audit events and 66,705 samples remain unchanged. Trusted model/data/policy hashes match.

## Final operation

Dashboard: http://127.0.0.1:8504; API health: http://127.0.0.1:8004/health; API docs: http://127.0.0.1:8004/docs. Normal API/dashboard use the verified repaired local image, whose four changed source-file hashes match the current working tree. Both are healthy. The normal dashboard is left open and uses its existing masked local token flow. Full write workflows were tested only in QA; normal-service verification was read-only except deliberate invalid requests rejected before storage. Both lab services are stopped. All disposable QA services are stopped and their named storage retained.

## Scope and limitations

- No offensive/lab/external-target exploitation; latest instruction excludes it.
- No live external-provider credential/quota tests or paid AI requests. HTTP acquisition failures mocked; no runtime external LLM adapter exists.
- No hosted GitHub CI or publication.
- No retraining of the frozen model; existing small synthetic unit-model fits remain isolated test fixtures.
- No cross-browser, mobile or sustained-soak certification.
- No user-supplied timestamp API exists: dates may be ordinary payload text; timestamp columns are server-managed.

Known limitations remain: D2 has one positive and is missed; D3 has no negatives; D4 has weak labels and poor transfer; no human adjudication; scores are uncalibrated. D1/D2/D4 redistribution rights remain UNKNOWN. Fixed local tokens and the alice investigator scope are unchanged. Future audit partitions require maintenance. Earlier phase PASS records remain historical and qualified by the original requirements review; this QA run creates no new phase PASS, commit, tag or hosted CI claim.

## Changed source and tests

- `C:\Users\nithe\DBMS CYBER\app\auth.py`
- `C:\Users\nithe\DBMS CYBER\app\detection\scoring.py`
- `C:\Users\nithe\DBMS CYBER\app\main.py`
- `C:\Users\nithe\DBMS CYBER\app\schemas.py`
- `C:\Users\nithe\DBMS CYBER\docs\dbms_mapping.md`
- `C:\Users\nithe\DBMS CYBER\tests\integration\test_auth_safety.py`
- `C:\Users\nithe\DBMS CYBER\tests\integration\test_validation_safety.py`
- `C:\Users\nithe\DBMS CYBER\tests\unit\test_model_output_safety.py`
- `C:\Users\nithe\DBMS CYBER\tests\unit\test_acquisition_failures.py`
- `C:\Users\nithe\DBMS CYBER\tests\db\test_stress_constraints.py`

The ignored `.venv/pyvenv.cfg` path was repaired and backed up. QA-only harness files under `.tools/stress_qa_20261203/` and new report folders contain the reproducible orchestration/evidence. Historical release reports and user academic documents were preserved. No Git commit/tag/push was created.

## Evidence

The complete machine-readable ledger is `reports/final_stress_testing/ALL_CASES.json`; aggregate counts are `COUNTS.json`. Exact command/stdout/stderr/exit receipts are in logs/. Final native/Linux JUnit, original failure JUnit, frozen metric recomputation, all data-stage receipts, catalog, benchmark plans, normal preservation digests, browser observations and cleanup status are retained. See DEFECTS_AND_FIXES.md, TEST_COVERAGE_MATRIX.md, PERFORMANCE_REPORT.md, SECURITY_TEST_REPORT.md and FINAL_VERIFICATION_SUMMARY.md for focused reviews.
