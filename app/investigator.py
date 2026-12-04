"""Four typed allowlisted tools, no SQL input or external LLM calls."""

from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from app.config import engine


class ToolInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal["get_incident", "list_alerts_for_incident", "get_request_meta", "get_timeline"]
    incident_id: int = Field(gt=0)
    request_id: UUID | None = None


QUERIES = {
    "get_incident": "select * from v_incident_summary where incident_id=:incident",
    "list_alerts_for_incident": "select distinct alert_id,status,severity from v_investigator_events where incident_id=:incident order by alert_id limit 200",
    "get_request_meta": "select request_id,ts,endpoint from v_investigator_events where incident_id=:incident and cast(request_id as text)=:request limit 1",
    "get_timeline": "select incident_id,alert_id,detection_id,request_id,ts,endpoint,decision,risk_score,rule_score,ml_score,reasons,model_run_id from v_investigator_events where incident_id=:incident order by ts,alert_id limit 200",
}


def execute_tool(args: ToolInput) -> list[dict]:
    with engine("investigator").begin() as conn:
        conn.execute(text("set transaction read only"))
        return [
            dict(row)
            for row in conn.execute(
                text(QUERIES[args.tool]),
                {"incident": args.incident_id, "request": str(args.request_id) if args.request_id else None},
            ).mappings()
        ]


def summarize(incident_id: int) -> dict:
    incident = execute_tool(ToolInput(tool="get_incident", incident_id=incident_id))
    if not incident:
        return {"Facts": ["No permitted incident found."], "Hypotheses": [], "event_ids": []}
    timeline = execute_tool(ToolInput(tool="get_timeline", incident_id=incident_id))
    # Only typed numeric IDs and known fields enter prose. Payloads/titles are untrusted records.
    citations = [
        {
            "incident_id": incident_id,
            "alert_id": r["alert_id"],
            "detection_id": r["detection_id"],
            "request_id": str(r["request_id"]),
        }
        for r in timeline
    ]
    facts = [
        f'Incident {incident_id} has {incident[0]["alert_count"]} linked alerts; {len(timeline)} events returned (limit 200).'
    ]
    facts.extend(
        f'Alert {r["alert_id"]}, detection {r["detection_id"]}, request {r["request_id"]}: {r["decision"]} at {r["ts"].isoformat()}.'
        for r in timeline
    )
    from app.detection.rules import RULES

    allowed = {r.id: r.category for r in RULES}
    for event in timeline:
        reasons = event["reasons"] if isinstance(event["reasons"], dict) else {}
        matches = reasons.get("rules", [])
        ids = [r.get("id") for r in matches if isinstance(r, dict) and r.get("id") in allowed]
        explanation = ", ".join(f"{i} ({allowed[i]})" for i in ids) or "no matched rule signature"
        facts.append(
            f"Detection {event['detection_id']} used model run {event['model_run_id']}, risk score {event['risk_score']}; {explanation}. Scores are detector outputs, not proof of exploitation."
        )
    return {
        "Facts": facts,
        "Hypotheses": [
            "Repeated linked alerts may represent related SQLi activity. Detector decisions alone do not prove exploitation."
        ]
        if len(timeline) > 1
        else [],
        "event_ids": citations,
    }
