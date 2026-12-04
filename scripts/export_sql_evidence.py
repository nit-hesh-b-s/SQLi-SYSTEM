"""Export actual relational report results from the owned synthetic test DB."""

import json
import os
from pathlib import Path
import psycopg
from psycopg.rows import dict_row
import sqlparse

rows = []
with psycopg.connect(os.environ["TEST_DATABASE_URL"], row_factory=dict_row) as conn:
    for i, query in enumerate(sqlparse.split(Path("db/reports.sql").read_text()), 1):
        result = conn.execute(query).fetchall()
        rows.append({"report": f"R{i:02d}", "query": query, "rows": result, "row_count": len(result)})
        print(f"R{i:02d}: {len(result)} rows")
Path("reports/evidence/phase_2/sql_reports.json").write_text(
    json.dumps(
        {"data_kind": "synthetic runtime/test traffic; no held-out evaluation claim", "reports": rows},
        indent=2,
        default=str,
    )
)
