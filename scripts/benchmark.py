"""Reproducible index experiments inside one rolled-back disposable transaction."""

from pathlib import Path
import json
import os
import psycopg


def main():
    folder = Path(os.environ.get("BENCHMARK_OUTPUT", "reports/evidence/phase_2"))
    folder.mkdir(parents=True, exist_ok=True)
    results = []
    with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as conn:
        assert conn.info.dbname.startswith("sqli_test_")
        conn.execute("""insert into requests(request_id,ts,endpoint,http_method,source_ip_hash,request_hash,payload_redacted,response_ms,run_mode)
        select md5('bench-'||g)::uuid,now()-g*interval '1 minute','/bench/'||(g%100),'GET','synthetic',md5(g::text),'synthetic benchmark',0,'synthetic'
        from generate_series(1,50000) g""")
        conn.execute("""insert into detection_results(request_id,model_run_id,rule_score,risk_score,classification,decision,reasons,latency_ms)
        select request_id,(select model_run_id from model_runs where model_version='rules-v1'),1,1,'sqli','REJECT','{}',0
        from requests where payload_redacted='synthetic benchmark'""")
        conn.execute("""insert into alerts(detection_id,severity,status,created_at)
        select detection_id,'high',case when detection_id%50=0 then 'open' else 'triaged' end,
        now()-detection_id*interval '1 minute' from detection_results d join requests r using(request_id)
        where r.payload_redacted='synthetic benchmark'""")
        incident = conn.execute(
            "insert into incidents(title,severity,assigned_to) select 'Synthetic index benchmark','high',user_id from users where username='alice' returning incident_id"
        ).fetchone()[0]
        conn.execute(
            "insert into incident_alerts select %s,alert_id from alerts where detection_id in(select detection_id from detection_results d join requests r using(request_id) where payload_redacted='synthetic benchmark')",
            (incident,),
        )
        conn.execute("set constraints all immediate")
        cases = [
            (
                "requests_ts_idx",
                "requests",
                "create index requests_ts_idx on requests(ts)",
                "select * from requests where ts>now()-interval '30 minute'",
            ),
            (
                "requests_hash_idx",
                "requests",
                "create index requests_hash_idx on requests(request_hash)",
                "select * from requests where request_hash=md5('25000')",
            ),
            (
                "requests_endpoint_ts_idx",
                "requests",
                "create index requests_endpoint_ts_idx on requests(endpoint,ts)",
                "select * from requests where endpoint='/bench/50' and ts>now()-interval '1000 minute'",
            ),
            (
                "alerts_open_idx",
                "alerts",
                "create index alerts_open_idx on alerts(created_at) where status='open'",
                "select * from alerts where status='open' and created_at>now()-interval '1000 minute'",
            ),
            (
                "incident_alerts_alert_idx",
                "incident_alerts",
                "create index incident_alerts_alert_idx on incident_alerts(alert_id)",
                "select * from incident_alerts where alert_id=(select max(alert_id) from alerts)",
            ),
        ]
        for name, table, ddl, query in cases:
            conn.execute("drop index " + name)
            conn.execute("analyze " + table)
            plans = {}
            for mode in ("before", "after"):
                if mode == "after":
                    conn.execute(ddl)
                    conn.execute("analyze " + table)
                # Warm both conditions once; save five measured runs and median.
                conn.execute("explain (analyze,buffers,format json) " + query).fetchone()
                runs = [
                    conn.execute("explain (analyze,buffers,format json) " + query).fetchone()[0][0]
                    for _ in range(5)
                ]
                times = sorted(p["Execution Time"] for p in runs)
                plans[mode] = {"median_ms": times[2], "runs": runs}
                (folder / f"explain_{name}_{mode}.txt").write_text(
                    json.dumps({"query": query, **plans[mode]}, indent=2)
                )
            results.append(
                {
                    "index": name,
                    "before_ms": plans["before"]["median_ms"],
                    "after_ms": plans["after"]["median_ms"],
                    "benefit_observed": plans["after"]["median_ms"] < plans["before"]["median_ms"],
                }
            )
        conn.rollback()
    (folder / "benchmark_results.json").write_text(
        json.dumps(
            {
                "rows": 50000,
                "conditions": "same transaction, statistics refreshed; warm-up plus five runs; median",
                "results": results,
            },
            indent=2,
        )
    )
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
