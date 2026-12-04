# Final project status

Normal application is operational using the repaired, locally verified image.

- Dashboard: http://127.0.0.1:8504
- API health: http://127.0.0.1:8004/health
- API documentation: http://127.0.0.1:8004/docs
- PostgreSQL:16.6, existing normal loopback port55434; original16-table digests unchanged.
- Trusted model: `char-logreg-bb6ae2a2a6-504c09f31b`; artifact `44d10750a5919a3c4dfe0868fa80a56c6bd05dfc0ce4872d5112598f99e7175f` unchanged.
- Vulnerable laboratory: stopped throughout.
- Disposable QA services: stopped; storage `sqli_stress_20261203_data` retained; no data deleted.
- Regression:116 passed on Windows and116 separately in Linux;383 extended cases passed.
- Overall distinct recorded checks:626 verified;0 final failures/blocked/skipped executed cases. Scope exclusions remain explicitly unexecuted.
- Repairs:4 source-code defects plus1 environment issue. No dependency/model/policy/schema redesign.
- Code is uncommitted and reviewable. The original local image is retained as `sqli-dbms:pre-stress-20261203`; no external publication occurred.

Normal startup remains `.venv/Scripts/python.exe -m scripts.docker compose up -d --no-build --wait`. Use the existing normal analyst/admin token through the masked sidebar; no token value is included here. Do not run `down --volumes` or a database reset.

Known limitations remain: D2 has one positive and is missed; D3 has no negatives; D4 has weak labels and poor transfer; no human adjudication; scores are uncalibrated. D1/D2/D4 redistribution rights remain UNKNOWN. Fixed local tokens and the alice investigator scope are unchanged. Future audit partitions require maintenance. Earlier phase PASS records remain historical and qualified by the original requirements review; this QA run creates no new phase PASS, commit, tag or hosted CI claim.
