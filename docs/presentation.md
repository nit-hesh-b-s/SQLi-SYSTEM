# Presentation narrative (nine minutes)

0:00–1:00 — State the problem: detection is uncertain, but evidence integrity and parameterized execution must be reliable. Show system_flows.md architecture and the ER model.

1:00–2:30 — Explain requests 1:N model-version detections, detection 0:1 alert, alert M:N incident, composite audit partition key and historical dataset memberships. Show constraints, normalized functional dependencies and the generated catalog dictionary.

2:30–4:00 — Demonstrate hybrid mode and a benign/tautology payload. Explain rule span, ML score, policy risk and protected bound-query rows. Show actual nine-case comparison with no protected exposure; acknowledge failed lab cases rather than claiming every category exploited.

4:00–5:30 — Triage an alert and incident, load linked timeline, explain row_version conflict protection and atomic audit. Show RLS-restricted analyst view versus admin audit.

5:30–6:30 — Run offline investigator tools. Point to actual incident/alert/detection/request citations, facts versus hypotheses and read-only query boundary. Retrieved payload text never changes the tool.

6:30–7:30 — Show all sixteen DVC stages and zero exact/template leakage. Explain primary 70/15/15, train-only vocabulary, validation-only selection and source eligibility. D2 overlap, D6 numeric exclusion, weak D4 labels and human-review count zero are material caveats.

7:30–8:30 — Present baseline/ML/hybrid plots with denominators. D1 hybrid recall 99.24% and FPR 5.91%; D4 recall 23.81% shows domain shift. Never combine synthetic coverage with authentic metrics. Explain loaded-model latency scope.

8:30–9:00 — Show index before/after plans, regression XML, fresh-checkout proof and Docker recovery. Conclude with DB integrity guarantees and remaining empirical limitations. Lab remains stopped; normal API/dashboard run locally.
