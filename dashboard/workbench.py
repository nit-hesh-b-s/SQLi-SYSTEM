"""Database-backed security workbench. All privileges and writes stay server-side."""

import json
import os
import uuid
import httpx
import pandas as pd
import streamlit as st

TABS = [
    "Overview",
    "Live Playground",
    "Alert Queue",
    "Incident Workbench",
    "Analytics",
    "Model Evaluation",
    "Dataset Management",
    "Audit Evidence",
    "AI Investigator",
]
STATUSES = ["triaged", "escalated", "closed", "false_positive"]


def main():
    st.set_page_config(page_title="SQLi Observatory", page_icon="🛡", layout="wide")
    st.markdown(
        """<style>
    .block-container{max-width:1500px;padding-top:2rem;padding-bottom:3rem}
    h1,h2,h3{letter-spacing:-.025em} [data-testid="stMetric"]{background:rgba(45,212,191,.06);border:1px solid rgba(148,163,184,.2);border-radius:12px;padding:16px}
    [data-baseweb="tab-list"]{gap:6px} [data-baseweb="tab"]{padding:10px 13px}
    [data-testid="stSidebar"]{border-right:1px solid rgba(148,163,184,.18)}
    @media(max-width:800px){.block-container{padding:1rem}.stTabs{overflow:auto}}
    </style>""",
        unsafe_allow_html=True,
    )
    st.title("SQLi Observatory")
    st.caption("AI-assisted detection, prevention & incident investigation · PostgreSQL evidence workbench")
    token = st.sidebar.text_input(
        "Access token",
        type="password",
        help="Use a local analyst or admin token. The API determines privileges.",
    )
    st.sidebar.caption(
        "Local research environment. Submit synthetic examples only; never enter credentials as payloads."
    )
    if st.sidebar.button("Refresh evidence"):
        st.rerun()
    base = os.environ.get("API_BASE", "http://127.0.0.1:8000")
    cache = {}

    def api(path, method="GET", body=None):
        if not token:
            return None
        if method == "GET" and path in cache:
            return cache[path]
        try:
            response = httpx.request(
                method, base + path, headers={"Authorization": "Bearer " + token}, json=body, timeout=15
            )
            response.raise_for_status()
            result = response.json()
            if method == "GET":
                cache[path] = result
            return result
        except (httpx.HTTPError, ValueError):
            st.error("Request unavailable. Check access, service readiness or the current record version.")
            return None

    def table(rows):
        if rows:
            frame = pd.DataFrame(rows)
            for column in frame:
                if frame[column].map(lambda x: isinstance(x, (dict, list))).any():
                    frame[column] = frame[column].map(
                        lambda x: json.dumps(x) if isinstance(x, (dict, list)) else x
                    )
            st.dataframe(frame, use_container_width=True, hide_index=True)
        elif rows is not None:
            st.info("No persisted records in this view.")

    def report(name):
        return api("/api/reports/" + name)

    state = api("/api/status")
    if state:
        st.sidebar.success("HYBRID ACTIVE" if state["mode"] == "hybrid" else state["mode"].upper() + " MODE")
        st.sidebar.caption("Authenticated role: " + state["role"])
        st.sidebar.caption("Model: " + state["model_version"])
        if state["fallback"]:
            st.sidebar.info("Optional model unavailable; rules-only fallback is active.")
    elif not token:
        st.info("Enter a local access token to load persisted evidence and enable actions.")
    pages = st.tabs(TABS)
    with pages[0]:
        st.subheader("Security overview")
        totals = report("security_overview")
        if totals:
            values = totals[0]
            cards = st.columns(4)
            for col, label, key in zip(
                cards,
                ["Persisted requests", "Open alerts", "Visible open incidents", "Missing detections"],
                ["requests", "open_alerts", "visible_open_incidents", "missing_detections"],
            ):
                col.metric(label, values[key])
        volume = report("v_hourly_attack_volume")
        if volume:
            st.subheader("Attack frequency")
            st.line_chart(pd.DataFrame(volume).set_index("hour")[["attacks", "total"]])
        left, right = st.columns(2)
        for col, name, title, index in [
            (left, "alert_severity", "Alert severity", "severity"),
            (right, "incident_status", "Visible incident status", "status"),
        ]:
            rows = report(name)
            with col:
                st.markdown("**" + title + "**")
                if rows:
                    st.bar_chart(pd.DataFrame(rows).set_index(index)["n"])
                elif rows is not None:
                    st.info("No events yet.")
        st.caption(
            "All counts come from PostgreSQL. Demonstration traffic is synthetic; detector decisions alone do not prove exploitation."
        )
    with pages[1]:
        st.subheader("Live detection playground")
        payload = st.text_area("Bounded demo payload", "coffee", max_chars=4096)
        if st.button("Evaluate and persist", type="primary"):
            result = api(
                "/api/requests/evaluate", "POST", {"request_id": str(uuid.uuid4()), "payload": payload}
            )
            if result:
                st.session_state["last_detection"] = result
        result = st.session_state.get("last_detection")
        if result:
            st.metric("Decision", result["decision"])
            cols = st.columns(3)
            for col, key, label in zip(
                cols,
                ["rule_score", "ml_score", "risk_score"],
                ["Rule score", "ML score", "Policy risk score"],
            ):
                value = result.get(key)
                col.metric(label, "Unavailable" if value is None else f"{float(value):.3f}")
            st.caption(
                "Scores are detector outputs, not calibrated probabilities. Mode: "
                + result.get("mode", "rules")
            )
            st.write(
                "Protected bound query returned",
                len(result.get("protected_rows", [])),
                "synthetic catalog rows.",
            )
            for match in result.get("reasons", {}).get("rules", []):
                st.write(
                    f"Rule {match['id']}: {match['category']} · matched span {match['span']} · weight {match['weight']}."
                )
            st.json(result, expanded=False)
        st.code("SELECT item_id, name FROM catalog WHERE name = :payload", language="sql")
        st.caption(
            "The same bound query executes independently of detector accuracy. Concatenation is confined to the isolated lab."
        )
        prevention = api("/api/prevention/results")
        if prevention and prevention["status"] == "verified":
            st.markdown("**Measured isolated-lab comparison**")
            table(prevention["rows"])
        elif prevention:
            st.info("A measured lab comparison is not available in this environment.")
    with pages[2]:
        st.subheader("Alert queue")
        status = st.selectbox("Status filter", ["all", "open", *STATUSES])
        page = st.number_input("Alert page", min_value=0, max_value=100, step=1)
        rows = api(
            "/api/alerts?limit=50&offset=" + str(page * 50) + ("" if status == "all" else "&status=" + status)
        )
        table(rows)
        if rows:
            selected = st.selectbox("Alert to update", [r["alert_id"] for r in rows])
            record = next(r for r in rows if r["alert_id"] == selected)
            with st.form("triage"):
                next_status = st.selectbox("New alert status", STATUSES)
                st.caption(
                    f"Update uses row version {record['row_version']}. Concurrent changes return a conflict."
                )
                if st.form_submit_button("Update alert"):
                    result = api(
                        f"/api/alerts/{selected}",
                        "PATCH",
                        {"status": next_status, "row_version": record["row_version"]},
                    )
                    if result:
                        st.success(f"Alert {selected} updated to version {result['row_version']}.")
    incidents = api("/api/incidents")
    with pages[3]:
        st.subheader("Incident workbench")
        table(incidents)
        if incidents:
            selected = st.selectbox("Workbench incident", [r["incident_id"] for r in incidents])
            record = next(r for r in incidents if r["incident_id"] == selected)
            if st.button("Load incident timeline"):
                timeline = api(
                    "/api/investigation/tools", "POST", {"tool": "get_timeline", "incident_id": selected}
                )
                table(timeline)
            with st.form("incident_status"):
                status = st.selectbox("Incident status", STATUSES)
                st.caption(f"Expected row version: {record['row_version']}")
                if st.form_submit_button("Update incident"):
                    result = api(
                        f"/api/incidents/{selected}",
                        "PATCH",
                        {"status": status, "row_version": record["row_version"]},
                    )
                    if result:
                        st.success("Incident updated to version " + str(result["row_version"]) + ".")
    with pages[4]:
        st.subheader("Relational analytics")
        name = st.selectbox("SQL report", [f"report_{i:02d}" for i in range(1, 13)])
        table(report(name))
        for name in [
            "v_top_attacking_sources",
            "v_hourly_attack_volume",
            "v_incident_summary",
            "v_detection_accuracy",
            "v_model_comparison",
            "v_dataset_split_summary",
        ]:
            with st.expander(name):
                table(report(name))
    with pages[5]:
        st.subheader("Model evaluation")
        evaluation = api("/api/evaluation/summary")
        if evaluation and evaluation["status"] == "verified":
            chosen = st.selectbox("Evaluation scope", [r["scope"] for r in evaluation["scopes"]])
            scope = next(r for r in evaluation["scopes"] if r["scope"] == chosen)
            st.caption(
                f"{scope['data_kind'].upper()} · n={scope['n']} · positive={scope['positive']} · negative={scope['negative']} · {scope['label_basis']}"
            )
            rows = [
                {"mode": mode, **{k: v for k, v in result.items() if not isinstance(v, dict)}}
                for mode, result in scope["baselines"].items()
            ]
            table(rows)
            chart = pd.DataFrame(rows).set_index("mode")
            st.bar_chart(chart[["precision", "recall", "f1"]])
            st.bar_chart(chart[["p50_ms", "p95_ms"]])
            st.caption(
                "Undefined metrics remain unavailable. Latency is loaded-model inference on a fixed sample, excluding DB/network. ROC, PR, confusion and ablation figures are in the evidence package."
            )
            st.json(
                {mode: r["per_category_recall"] for mode, r in scope["baselines"].items()}, expanded=False
            )
            if scope["n"] < 30:
                st.warning(
                    "This scope is too small for stable generalization claims. Inspect its actual denominator."
                )
            figure = st.selectbox(
                "Evaluation figure", ["roc", "precision_recall", "combined_confusion", "ablation"]
            )
            try:
                response = httpx.get(
                    base + f"/api/evaluation/figure/{chosen}/{figure}",
                    headers={"Authorization": "Bearer " + token},
                    timeout=15,
                )
                response.raise_for_status()
                st.image(response.content, use_container_width=True)
            except httpx.HTTPError:
                st.info("The verified figure is unavailable in this environment.")
        elif evaluation:
            st.info("No verified held-out evaluation is available. Values are not estimated.")
        with st.expander("Registered model lineage"):
            table(report("model_runs"))
    with pages[6]:
        st.subheader("Dataset management")
        sources = report("data_sources")
        if sources:
            chosen = st.selectbox("Dataset source", [r["source_id"] for r in sources])
            source = next(r for r in sources if r["source_id"] == chosen)
            st.write(source["name"])
            st.caption("Acquisition: " + source["status"] + " · licence: " + source["licence"])
            st.json(source, expanded=False)
            if source["url"].startswith(("https://", "http://")):
                st.link_button("Open source provenance", source["url"])
            else:
                st.caption("Generated locally from fixed synthetic fixtures; no external publisher page.")
        splits = report("v_dataset_split_summary")
        table(splits)
        if splits:
            frame = pd.DataFrame(splits)
            frame["scope"] = frame.source_id + "/" + frame.split
            st.bar_chart(
                frame.pivot_table(index="scope", columns="is_sqli", values="n", aggfunc="sum", fill_value=0)
            )
        st.caption(
            "Raw files are immutable and checksum-verified. Human review queues remain separate from automated screening. Numeric-only D6 is acquired but excluded from the text model."
        )
    with pages[7]:
        st.subheader("Audit evidence")
        table(report("v_audit_completeness"))
        st.caption(
            "Audit events append in the same transaction. Mandatory audit failure rolls back the request; runtime roles cannot edit audit history."
        )
        if state and state["role"] == "admin":
            limit = st.selectbox("Audit event limit", [25, 50, 100, 200], index=1)
            table(api("/api/audit/events?limit=" + str(limit)))
        elif token:
            st.info(
                "Global audit events require the admin token. Analyst incident evidence remains available through the workbench."
            )
    with pages[8]:
        st.subheader("Evidence-grounded AI investigator")
        st.caption("Deterministic offline mode · no external model calls · four bounded read-only tools")
        if incidents:
            chosen = st.selectbox("Investigation incident", [r["incident_id"] for r in incidents])
            action = st.selectbox(
                "Investigation tool",
                ["Summarize and explain", "Linked alerts", "Timeline", "Request metadata"],
            )
            request_id = st.text_input(
                "Request UUID",
                help="Required only for request metadata; it must belong to the selected incident.",
            )
            if st.button("Investigate", type="primary"):
                if action == "Summarize and explain":
                    result = api(f"/api/incidents/{chosen}/investigation")
                    if result:
                        st.markdown("**Facts**")
                        for fact in result["Facts"]:
                            st.write(fact)
                        st.markdown("**Hypotheses**")
                        for hypothesis in result["Hypotheses"]:
                            st.write(hypothesis)
                        table(result["event_ids"])
                else:
                    tool = {
                        "Linked alerts": "list_alerts_for_incident",
                        "Timeline": "get_timeline",
                        "Request metadata": "get_request_meta",
                    }[action]
                    args = {"tool": tool, "incident_id": chosen}
                    if action == "Request metadata":
                        args["request_id"] = request_id
                    table(api("/api/investigation/tools", "POST", args))
