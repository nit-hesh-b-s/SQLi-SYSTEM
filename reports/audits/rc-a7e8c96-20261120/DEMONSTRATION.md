# Nine-minute demonstration — preserved release candidate

This rehearsal is read-only. It uses existing database records and the already trained model. Keep the lab stopped; do not press Evaluate and persist, Update alert, Update incident, Deploy, or run demo_simulation/data/train/eval/db-reset. All examples are existing controlled synthetic traffic. A previously captured prevention experiment is evidence, not a live lab.

## Preparation

Open [the dashboard](http://127.0.0.1:8504) and [API docs](http://127.0.0.1:8004/docs). Use an existing local analyst token from ignored configuration in the masked sidebar field. Tokens are not part of this package and must not be pasted into payloads or presentation notes. The recorded browser screenshots are a fallback if the live screen is unavailable.

## 0:00–1:20 — Database contribution

Show [docs/er_diagram.md](<C:/Users/nithe/DBMS CYBER/docs/er_diagram.md>) and [docs/database_schema.md](<C:/Users/nithe/DBMS CYBER/docs/database_schema.md>). Explain request1:N model-version detections, detection0:1 alert, alert M:N incident junction, composite audit partition key and immutable dataset snapshots. There are16 top-level application/lineage tables in the current catalog. The API uses restricted logins; the migration owner is not a runtime API identity.

## 1:20–2:20 — Live overview and prevention boundary

Overview shows14 persisted requests,10 open alerts,3 active incidents and0 missing detections. Values come from PostgreSQL; these counts are synthetic runtime traffic, not classifier accuracy. Open Live Playground without submitting. Show the bound query and saved nine-case comparison: two actual vulnerable-lab hidden-row exposures, zero protected exposures; both protected catalog fixtures intact. Lab remains stopped. Explain that detection never authorizes string concatenation.

![Live overview](screenshots/01-overview.jpg)

## 2:20–3:30 — Existing queue, concurrency and timeline

Open Alert Queue, inspect an existing row and its expected version without pressing Update. Open Incident Workbench and select incident1; Load incident timeline is read-only. Its existing nine linked alerts demonstrate the burst and correlation. Explain optimistic409 conflicts and archived rollback/FOR UPDATE/SERIALIZABLE experiments; do not create a new conflict in the preserved DB.

| Alert | Detection | Request | Decision | Risk score |
|---|---|---|---|---:|
| 1 | 2 | 67661e4b-0f4d-45a8-8fa2-2cf9deb1b982 | REJECT | 0.9498 |
| 2 | 3 | fb6ebe89-6b2d-4865-904c-1a9081f69ff8 | FLAG | 0.6872 |
| 3 | 4 | 27e3f073-d002-4dc9-961b-e633bf28c8e7 | FLAG | 0.5841 |
| 4 | 5 | c500f179-2452-468d-82d6-bcddf9468a36 | FLAG | 0.6687 |
| 5 | 6 | c3749cc6-7523-4f5a-af70-bdad4438b306 | FLAG | 0.4602 |
| 6 | 7 | f3743913-e42b-4895-82ea-0e94a66b0ae7 | FLAG | 0.4553 |
| 7 | 8 | cb01f0d8-c13a-43de-afee-eb7a48f82543 | FLAG | 0.2671 |
| 8 | 9 | 932def2e-fe79-48ab-b499-f069cf3cc015 | FLAG | 0.6237 |
| 9 | 10 | 20282180-644d-4617-a7f3-ac538dcf733f | REJECT | 0.9498 |

## 3:30–4:50 — Relational analysis

In Analytics choose report_07 (chained CTE timeline), then show the six view expanders. Explain report_05 rolling window, report_06 dense rank, report_09 orphan alerts and report_10 audit completeness. All12 SQL reports were checked through the API. Runtime v_detection_accuracy is empty because all14 requests have NULL ground_truth_label; never invent live labels or accuracy. Show [docs/indexing.md](<C:/Users/nithe/DBMS CYBER/docs/indexing.md>) and the existing five warmed workload comparisons rather than rerunning an index benchmark.

## 4:50–6:15 — Frozen model and honest comparisons

In Model Evaluation choose D1_test (n4635, positives1706, negatives2929), then D2_heldout and D4_heldout. All results are already persisted and frozen. D1 hybrid precision90.73%, recall99.24%, F10.9479, FPR5.91%. D1 ML-only F10.9587 is better than hybrid on this scope; do not claim hybrid wins every comparison. D4 recall23.81%, precision2.79%, F10.0500 reveal poor transfer and weak labels. D2's one positive is missed and cannot demonstrate generalization. D3 positives alone cannot estimate FPR/AUC. D8 is explicitlySYNTHETIC.

Explain the training boundary:21,631 D1 train /4,635 validation /4,635 test; TF-IDF/classifier fit train only, parameter/flag selection uses validation only, exact/template split overlap zero. The rejection threshold0.70 is a fixed policy choice, not a learned threshold. Scores are uncalibrated outputs. Current read-only benign/tautology model inference is recorded in readonly_inference.json; it does not insert requests.

![D4 domain-shift limitations](screenshots/06c-d4-domain-shift.jpg)

## 6:15–7:35 — Evidence-grounded assistant

Choose AI Investigator, incident1, Summarize and explain, then Investigate. This action uses only fixed read-only tools; it does not persist a request. Facts cite existing alert/detection/request IDs above. Distinguish facts from hypotheses and detector decisions from proof of exploitation. Demonstrate Linked alerts or Timeline. For Request metadata use `67661e4b-0f4d-45a8-8fa2-2cf9deb1b982`. No external LLM/key is needed. A fixed alice-scoped investigator cannot inspect every admin-visible incident.

![Read-only assistant](screenshots/09-investigator.jpg)

## 7:35–8:25 — Dataset lineage and audit

Dataset Management shows active splits and source provenance. D6 is numeric-only and excluded; D5 optional unavailable; D7 has automatic reference tags, not a labelled benchmark; D8 is synthetic. Human-verified labels are zero. If authorized to show administration, switch to the existing admin token in the masked field and open Audit Evidence; show append-only events and limit controls. Return to analyst afterwards. Do not reveal tokens or click a status update.

## 8:25–9:00 — Reproducibility and conclusion

Show release_manifest.json, current source/database integrity result and the audit requirement matrix. Archived suites report74 passes each; current91 HTTP probes and all nine browser sections are separate checks. The trained model/artifact hash is unchanged. Point out original requirement exceptions instead of treating local PASS as perfect scientific validation. Nothing is pushed or published; the lab is stopped.

## Questions to answer precisely

- **Did you train every threshold?** No: flag and ML flag are selected on validation; reject0.70 and rules flag0.35 are fixed policy values.
- **Is this a zero-error detector?** No: test FPR and domain-shift recall are reported honestly; binding/least privilege enforce SQL safety independently.
- **Were labels human-reviewed?** No; automatic queues/screening are separate from human adjudication.
- **Was sqlmap run?** No. D8 and lab evidence use bounded fixed fixtures; full second-order exploitation is not demonstrated.
- **Is the final Git revision clean-retrained end to end?** Clean reproduction is5ddac95; final runtime code matches a7e8c96 and final image tests are archived. This audit deliberately retrains nothing.
- **Can the model/datasets be distributed?** Not in this package: UNKNOWN source rights remain unresolved. Source/audit backup selection excludes all dataset/model/cache payloads and credential files.
