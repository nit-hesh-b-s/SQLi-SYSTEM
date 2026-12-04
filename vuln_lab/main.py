"""Explicitly enabled, isolated synthetic demonstration. Never reuse in protected code."""

import os
from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text

app = FastAPI(title="Isolated synthetic lab")


@app.get("/search")
def search(payload: str = Query(max_length=200)):
    if os.environ.get("ENABLE_VULNERABLE_LAB") != "1":
        raise HTTPException(403, "Lab disabled")
    # Fixed demo allowlist prevents this endpoint becoming arbitrary exploit tooling.
    from scripts.prevention import LAB_ATTACKS

    if payload not in {a["payload"] for a in LAB_ATTACKS}:
        raise HTTPException(400, "Only fixed bounded fixtures supported")
    url = os.environ["LAB_DATABASE_URL"]
    if "@lab_postgres:" not in url:
        raise HTTPException(503, "Lab target refused")
    db = create_engine(url, connect_args={"connect_timeout": 3})
    try:
        with db.connect() as conn:
            conn.execute(text("set transaction read only"))
            # The one deliberately unsafe statement in the isolated lab.
            rows = (
                conn.execute(text("select item_id,name from catalog where name='" + payload + "'"))
                .mappings()
                .all()
            )
            return [dict(r) for r in rows]
    except Exception:
        return {"error": "Lab query failed", "rows": []}
    finally:
        db.dispose()
