"""Parameterized DB operations; mandatory audit triggers participate in each transaction."""

import hashlib
import hmac
import json
import os
import re
from time import perf_counter
from sqlalchemy import text
from fastapi import HTTPException
from app.config import engine
from app.detection.scoring import evaluate
from app.schemas import EvaluateInput


def digest(value: str) -> str:
    key = os.environ.get("IP_HASH_KEY", "")
    if len(key) < 24:
        raise RuntimeError("IP_HASH_KEY requires local configuration")
    return hmac.new(key.encode(), value.encode(), hashlib.sha256).hexdigest()


def redact(payload: str) -> str:
    # Keep SQL operators, but never persist arbitrary request bodies or user literals.
    if re.search(r"password|passwd|token|authorization|cookie|secret", payload, re.I):
        return "[SENSITIVE PAYLOAD REDACTED]"
    value = re.sub(r"'[^']*'", "'[REDACTED]'", payload)
    value = re.sub(r"\b[\w.+-]+@[\w.-]+\b", "[EMAIL]", value)
    value = re.sub(r"\b[A-Za-z0-9_+/=-]{24,}\b", "[OPAQUE]", value)
    return value[:512]


def persist(data: EvaluateInput, source: str) -> dict:
    started = perf_counter()
    result = evaluate(data.payload)
    request_hash = digest(json.dumps(data.model_dump(mode="json"), sort_keys=True))
    params = dict(
        id=str(data.request_id),
        endpoint=data.endpoint,
        method=data.http_method,
        source=digest(source),
        hash=request_hash,
        payload=redact(data.payload),
        **result,
    )
    params["run_mode"] = os.environ.get("RUN_MODE", "demo")
    if params["run_mode"] not in ("demo", "test", "synthetic"):
        raise RuntimeError("Invalid server run mode")
    params["reasons"] = json.dumps(result["reasons"])
    with engine().begin() as conn:
        # Serializes retries of the same UUID; conflicts are rejected, never silently reinterpreted.
        conn.execute(text("select pg_advisory_xact_lock(hashtextextended(:id,0))"), params)
        old = conn.execute(text("select request_hash from requests where request_id=:id"), params).scalar()
        if old:
            if old != request_hash:
                raise HTTPException(409, "Request ID already used for different input")
            row = (
                conn.execute(
                    text(
                        "select detection_id,decision,risk_score,reasons from detection_results where request_id=:id order by detection_id limit 1"
                    ),
                    params,
                )
                .mappings()
                .one()
            )
            return {"request_id": str(data.request_id), **dict(row), "replayed": True}
        conn.execute(
            text("""insert into requests(request_id,endpoint,http_method,source_ip_hash,request_hash,payload_redacted,response_ms,run_mode)
        values(:id,:endpoint,:method,:source,:hash,:payload,0,:run_mode)"""),
            params,
        )
        params["model"] = conn.execute(
            text("select model_run_id from model_runs where model_version=:model_version"), params
        ).scalar_one()
        detection = conn.execute(
            text("""insert into detection_results(request_id,model_run_id,rule_score,ml_score,risk_score,classification,decision,reasons,latency_ms)
        values(:id,:model,:rule_score,:ml_score,:risk_score,:classification,:decision,cast(:reasons as jsonb),:latency_ms) returning detection_id"""),
            params,
        ).scalar_one()
        alert = incident = None
        if result["decision"] != "ALLOW":
            alert = conn.execute(
                text("insert into alerts(detection_id,severity) values(:d,:s) returning alert_id"),
                {"d": detection, "s": "high" if result["decision"] == "REJECT" else "medium"},
            ).scalar_one()
            incident = conn.execute(text("select correlate_alert(:id)"), {"id": alert}).scalar_one()
        conn.execute(
            text("select record_request_latency(:id,:elapsed)"),
            {"id": str(data.request_id), "elapsed": int((perf_counter() - started) * 1000)},
        )
    return {
        "request_id": str(data.request_id),
        "detection_id": detection,
        "alert_id": alert,
        "incident_id": incident,
        **result,
        "replayed": False,
    }


def status_update(kind: str, record_id: int, body, role: str) -> dict:
    table = {"alerts": "alerts", "incidents": "incidents"}[kind]
    with engine(role).begin() as conn:
        row = (
            conn.execute(
                text(
                    f"update {table} set status=:status where {table[:-1]}_id=:id and row_version=:version returning *"
                ),
                dict(status=body.status, id=record_id, version=body.row_version),
            )
            .mappings()
            .first()
        )
        if not row:
            raise HTTPException(409, "Record unavailable or version conflict")
        return dict(row)
