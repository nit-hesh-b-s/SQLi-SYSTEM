# Performance and concurrency

All rows below use SYNTHETIC QA input and real loopback HTTP/QA PostgreSQL. No latency/throughput SLO was specified; these measurements establish this run’s behavior, not a production capacity claim. The 100-client duplicate test separately yielded exactly one write and 99 replays.

| Requests | Clients | Success | p50 ms | p95 ms | p99 ms | Requests/s | Peak process-family RSS MiB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 48.20 | 48.20 | Unavailable | 20.42 | Unavailable |
| 10 | 1 | 10 | 28.71 | 33.44 | Unavailable | 36.12 | 218.44 |
| 2 | 2 | 2 | 38.26 | 46.58 | Unavailable | 41.61 | Unavailable |
| 10 | 10 | 10 | 131.55 | 134.52 | Unavailable | 71.99 | 225.15 |
| 50 | 50 | 50 | 381.92 | 582.35 | Unavailable | 72.27 | 226.50 |
| 100 | 100 | 100 | 717.87 | 1062.99 | 1083.37 | 72.49 | 239.69 |

Raw individual latencies, sampling counts and process CPU values are retained in load_results.json. p99 is omitted below 100 observations. CPU is summed process CPU and may exceed100% across cores; RSS is process-family RSS, not unique physical memory. Short tiers that finish before the50ms sampler run have unavailable resource measurements. The earlier launcher-only results are explicitly superseded.

## Index measurements

50,000 SYNTHETIC rows, QA PostgreSQL limited to4 CPUs/2GiB, one rolled-back transaction, refreshed statistics, one warm-up plus five measured runs; medians below. Original indexes/data are unchanged. This is a shared host; image construction also occurred during the benchmark, so comparisons are workload observations rather than isolated hardware benchmarks.

| Index | Before ms | After ms | Benefit observed |
|---|---:|---:|---|
| requests_ts_idx | 4.742 | 0.216 | True |
| requests_hash_idx | 6.851 | 0.027 | True |
| requests_endpoint_ts_idx | 0.384 | 0.052 | True |
| alerts_open_idx | 4.470 | 0.101 | True |
| incident_alerts_alert_idx | 2.704 | 0.043 | True |

EXPLAIN ANALYZE BUFFERS plans and every measured run are under benchmark/. Controlled concurrency also covers optimistic conflicts, row locks, SERIALIZABLE retry, advisory-lock idempotency and the 205-event bounded investigation history. Actual API and dashboard worker restarts are proved by listener PID changes and a closed port between processes. PostgreSQL outage returned generic503, did not create a partial request, and recovered. No sustained soak, multi-host or production availability claim is made.
