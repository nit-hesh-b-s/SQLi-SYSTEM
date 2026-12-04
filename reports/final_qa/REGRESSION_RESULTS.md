# Regression results

Historical baseline: 74 collected and 74 passed on the current checkout using newly provisioned PostgreSQL 16.6. Repaired environment: Windows Python 3.12.16; pinned scikit-learn 1.6.0 and existing dependencies. Linux packaged image uses pinned Python 3.12.8 and PostgreSQL 16.6.

Final suite: **116 unique pytest cases, 116 passed, 0 failed, 0 errors, 0 skipped** on Windows Python. The same set separately passed in the Linux image: **116 passed**, 0 failed/errors/skipped. These are two environment runs of the same cases, not 232 unique regression tests.

New tests: 42 cases across five files. Seventeen cover the repaired input/validation/model/auth paths (including valid controls); 25 add actual PostgreSQL key/domain/cascade/trigger/aggregate coverage and mocked acquisition/network/archive failure coverage. No unrelated test was disabled.

Evidence: `reports/final_stress_testing/final_regression.xml`, `docker_regression.xml`, baseline and before/after JUnit files, `logs/final_native_regression_*.json`, `logs/docker_full_regression_*.json`. Exact commands and real exit codes are in receipts. Lint and pip check exited 0. Docker reused the cached locked-dependency layer; no dependency upgrades occurred.

Source changes remain reviewable in the working tree; source commit is `a7e8c969168686e6b30fb857cf22c2959badd9d0`. No push, commit, tag, remote CI or publication was performed.
