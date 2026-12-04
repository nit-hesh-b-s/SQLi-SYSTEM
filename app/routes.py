from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import text
from pathlib import Path
import sqlparse
import json
import csv
from fastapi.responses import FileResponse
from app.auth import Identity, analyst, authenticate
from app.config import engine
from app.schemas import EvaluateInput, IncidentInput, StatusPatch
from app.services import persist, status_update
from app.investigator import ToolInput, execute_tool

router = APIRouter(prefix="/api")


@router.post("/investigation/tools")
def investigator_tool(body: ToolInput, identity: Identity = Depends(authenticate)):
    analyst(identity)
    return execute_tool(body)


REPORTS = {
    name: f"select * from {name}"
    for name in (
        "v_top_attacking_sources",
        "v_hourly_attack_volume",
        "v_incident_summary",
        "v_detection_accuracy",
        "v_model_comparison",
        "v_dataset_split_summary",
        "v_audit_completeness",
    )
}
REPORTS.update(
    {name: f"select * from {name}" for name in ("model_runs", "evaluation_metrics", "data_sources")}
)
REPORTS.update(
    alert_severity="select severity,count(*) as n from alerts group by severity",
    incident_status="select status,count(*) as n from incidents group by status",
)
REPORTS["security_overview"] = """select (select count(*) from requests) as requests,
 (select count(*) from alerts where status='open') as open_alerts,
 (select count(*) from incidents where status not in ('closed','false_positive')) as visible_open_incidents,
 (select missing_detection from v_audit_completeness) as missing_detections"""


@router.get("/status")
def system_status(identity: Identity = Depends(authenticate)):
    from app.detection.scoring import evaluate

    state = evaluate("")
    return {
        "mode": state["mode"],
        "model_version": state["model_version"],
        "fallback": state["reasons"]["fallback"],
        "role": identity.role,
    }


@router.get("/prevention/results")
def prevention_results(identity: Identity = Depends(authenticate)):
    analyst(identity)
    path = Path("reports/prevention_results.csv")
    return {
        "status": "verified" if path.exists() else "unavailable",
        "rows": list(csv.DictReader(path.open())) if path.exists() else [],
    }


@router.get("/evaluation/summary")
def evaluation_summary(identity: Identity = Depends(authenticate)):
    analyst(identity)
    active = Path("reports/metrics/active.json")
    if not active.exists():
        return {"status": "unavailable", "scopes": []}
    record = json.loads(active.read_text())
    with engine(identity.role).connect() as conn:
        runtime_id = conn.execute(
            text("select model_run_id from model_runs where model_version=:version"),
            {"version": record["model_version"]},
        ).scalar()
    scopes = [
        {**scope, "source_evaluation_run_id": scope["run_id"], "run_id": runtime_id}
        for scope in record["scopes"]
    ]
    return {"status": "verified", "model_version": record["model_version"], "scopes": scopes}


@router.get("/evaluation/figure/{scope}/{name}")
def evaluation_figure(scope: str, name: str, identity: Identity = Depends(authenticate)):
    analyst(identity)
    active = Path("reports/metrics/active.json")
    if not active.exists():
        raise HTTPException(404, "Figure unavailable")
    report = json.loads(active.read_text())
    names = {"roc", "precision_recall", "combined_confusion", "rules_confusion", "ml_confusion", "ablation"}
    if name not in names or scope not in {s["scope"] for s in report["scopes"]}:
        raise HTTPException(404, "Figure unavailable")
    path = (Path(report["evaluation_dir"]) / f"{scope}_{name}.png").resolve()
    if not path.is_relative_to(Path("reports/metrics").resolve()) or not path.is_file():
        raise HTTPException(404, "Figure unavailable")
    return FileResponse(path, media_type="image/png")


@router.get("/audit/events")
def audit_events(identity: Identity = Depends(authenticate), limit: int = Query(50, ge=1, le=200)):
    if identity.role != "admin":
        raise HTTPException(403, "Admin access required")
    with engine("admin").connect() as conn:
        return [
            dict(r)
            for r in conn.execute(
                text("select * from audit_log order by ts desc,audit_id desc limit :limit"), {"limit": limit}
            ).mappings()
        ]


REPORTS.update(
    {
        f"report_{i:02d}": statement.strip().rstrip(";")
        for i, statement in enumerate(sqlparse.split(Path("db/reports.sql").read_text()), 1)
    }
)


@router.get("/incidents/{incident_id}/investigation")
def investigation(incident_id: int, identity: Identity = Depends(authenticate)):
    analyst(identity)
    from app.investigator import summarize

    return summarize(incident_id)


@router.post("/requests/evaluate")
def submit(body: EvaluateInput, request: Request, identity: Identity = Depends(authenticate)):
    result = persist(body, request.client.host if request.client else "local")
    # Execute the bound synthetic catalog lookup regardless of the detector's verdict.
    with engine().connect() as conn:
        result["protected_rows"] = [
            dict(r)
            for r in conn.execute(
                text("select item_id,name from catalog where name=:payload"), {"payload": body.payload}
            ).mappings()
        ]
    return result


@router.get("/{kind}")
def listing(
    kind: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0, le=100000),
    status: str | None = Query(None, max_length=30),
    identity: Identity = Depends(authenticate),
):
    role = analyst(identity)
    tables = {
        "requests": ("requests", "ts"),
        "alerts": ("alerts", "created_at"),
        "incidents": ("v_incident_summary", "opened_at"),
    }
    if kind not in tables:
        raise HTTPException(404, "Resource unavailable")
    table, order = tables[kind]
    where = " where status=:status" if status and kind != "requests" else ""
    with engine(role).connect() as conn:
        return [
            dict(row)
            for row in conn.execute(
                text(f"select * from {table}{where} order by {order} desc limit :limit offset :offset"),
                dict(status=status, limit=limit, offset=offset),
            ).mappings()
        ]


@router.patch("/alerts/{record_id}")
def patch_alert(record_id: int, body: StatusPatch, identity: Identity = Depends(authenticate)):
    return status_update("alerts", record_id, body, analyst(identity))


@router.patch("/incidents/{record_id}")
def patch_incident(record_id: int, body: StatusPatch, identity: Identity = Depends(authenticate)):
    return status_update("incidents", record_id, body, analyst(identity))


@router.post("/incidents")
def create_incident(body: IncidentInput, identity: Identity = Depends(authenticate)):
    analyst(identity)
    # Existing assigned evidence must be visible before asking the narrowly scoped correlator.
    with engine(identity.role).connect() as conn:
        visible = conn.execute(
            text(
                "select 1 from incidents i join incident_alerts ia using(incident_id) where ia.alert_id=:id"
            ),
            {"id": body.alert_id},
        ).first()
    if not visible:
        raise HTTPException(404, "Alert unavailable")
    with engine().begin() as conn:
        return {
            "incident_id": conn.execute(
                text("select correlate_alert(:id)"), {"id": body.alert_id}
            ).scalar_one()
        }


@router.get("/reports/{name}")
def report(name: str, identity: Identity = Depends(authenticate)):
    role = analyst(identity)
    if name not in REPORTS:
        raise HTTPException(404, "Report unavailable")
    with engine(role).connect() as conn:
        return [dict(row) for row in conn.execute(text(REPORTS[name] + " limit 200")).mappings()]
