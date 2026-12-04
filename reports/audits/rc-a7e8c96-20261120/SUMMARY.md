# Release-candidate audit summary

**Operational status: READY FOR LOCAL READ-ONLY DEMONSTRATION.**
**Original master compliance: QUALIFIED / PARTIAL; no explicit waivers found.**

- Frozen candidate: `a7e8c969168686e6b30fb857cf22c2959badd9d0`; tag `release-local-2026-11-20`.
- API [health](http://127.0.0.1:8004/health), [documentation](http://127.0.0.1:8004/docs); [dashboard](http://127.0.0.1:8504).
- Existing PostgreSQL/API/dashboard containers were already running and remain healthy. Lab stays stopped. No rebuild, restart, migration, reset, data load, retraining, dependency installation, push or publication.
- Verified 252 archived evidence mirrors, 20 raw/source-file hashes, processed-data SHA, model/metadata trust and all14 running application source hashes.
- 91 current non-mutating HTTP checks passed; nine dashboard sections checked in a real browser. Valid write success paths were not repeated.
- Archived regressions independently report74 native,74 Linux-container and74 clean-checkout passes, no failures/skips. These are verified historical runs, not newly executed tests.
- Current data: 14 requests, 14 detections, 11 alerts, 3 incidents; active source snapshot66,705 samples. Audit completeness0.
- Model `char-logreg-bb6ae2a2a6-504c09f31b`; SHA `44d10750a5919a3c4dfe0868fa80a56c6bd05dfc0ce4872d5112598f99e7175f`. Candidate files and complete DB/sequence fingerprints are checked again at closeout.

The principal original-requirement exceptions are:

1. D1/D2 human label review and observed label-error rate remain absent. D7 manual category adjudication and original D8 sqlmap traffic acquisition were not done. D3 mutation provenance is candidate-only; literal `is_adversarial` flag is represented by split/category instead.
2. Hybrid flag0.075 and ML flag0.125 are validation-selected; reject0.70 and rules flag0.35 are policy constants. Not all decision thresholds were validation-tuned.
3. Held-out inference is limited: D2 has one positive (missed), D3 has no negatives, D4 labels are weak. D1 hybrid FPR5.91%; D4 recall23.81%. Synthetic coverage is separate. Hybrid is not the best D1 baseline on every metric.
4. Evaluation used legacy then protocol2 baselines; no evidence of test-driven tuning was found. Clean reproduction is expressly required by A12, so repeating an unchanged evaluation is allowed. Full clean reproduction records5ddac95, not final a7e8c96; final app/image was separately verified. Core test fixtures default to rules mode; dedicated model/mode and live hybrid checks are separate.
5. Hosted CI, automatic future audit-partition maintenance and optional D5 remain deferred. Local DVC cache is allowed; no remote was provided. Final continuation commits/tags were grouped rather than phase-by-phase.
6. The nineteen ACQUIRED source files are read-only, but SYNTHETIC data/raw/D8/fixtures.csv retains its user-write bit. All twenty file hashes match; no bytes or permissions were changed by this audit.

7. D1/D2/D4 licences remainUNKNOWN. Public redistribution is not cleared. Model/data/cache, derived dataset examples, secrets, third-party runtimes and broad historical payload-bearing reports are excluded from the portable backup selection.

Use [the complete clause matrix](ORIGINAL_REQUIREMENTS_REVIEW.md), [read-only demonstration](DEMONSTRATION.md), [operations and backup instructions](OPERATIONS_AND_BACKUP.md), [important files](IMPORTANT_FILES.md), and [release manifest](release_manifest.json). Existing PASS artifacts remain intact with these audit qualifications attached.
