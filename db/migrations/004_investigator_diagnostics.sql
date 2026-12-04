-- Append diagnostic columns; retain the authenticated-principal security barrier.
set role admin_dba;
create or replace view v_investigator_events with(security_barrier=true) as
select i.incident_id,i.status as incident_status,i.title,ia.alert_id,a.status,a.severity,
d.detection_id,d.decision,d.risk_score,r.request_id,r.ts,r.endpoint,r.payload_redacted,
d.rule_score,d.ml_score,d.reasons,d.model_run_id
from incidents i join incident_alerts ia using(incident_id) join alerts a using(alert_id)
join detection_results d using(detection_id) join requests r using(request_id)
where permitted_incident(i.assigned_to);
reset role;
