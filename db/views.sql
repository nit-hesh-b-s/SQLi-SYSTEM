set role admin_dba;
create view v_top_attacking_sources as
select r.source_ip_hash,count(*) as attacks from requests r join detection_results d using(request_id)
where d.classification='sqli' group by r.source_ip_hash;
create view v_hourly_attack_volume as
select date_trunc('hour',r.ts) as hour,count(*) filter(where d.classification='sqli') as attacks,
count(*) as total from requests r join detection_results d using(request_id) group by 1;
-- Definer views explicitly check authenticated session_user, never a client-set GUC.
create view v_incident_summary with(security_barrier=true) as
select i.incident_id,i.title,i.severity,i.status,i.assigned_to,i.opened_at,i.closed_at,i.row_version,
count(ia.alert_id) as alert_count from incidents i left join incident_alerts ia using(incident_id)
where permitted_incident(i.assigned_to) group by i.incident_id;
create view v_detection_accuracy as
select d.model_run_id,count(*) as n,
count(*) filter(where ground_truth_label=1 and classification='sqli') as tp,
count(*) filter(where ground_truth_label=0 and classification='sqli') as fp,
count(*) filter(where ground_truth_label=0 and classification='benign') as tn,
count(*) filter(where ground_truth_label=1 and classification='benign') as fn
from requests r join detection_results d using(request_id) where ground_truth_label is not null group by d.model_run_id;
create view v_model_comparison as select m.model_version,e.* from model_runs m join evaluation_metrics e using(model_run_id);
create view v_dataset_split_summary as select source_id,split,is_sqli,count(*) as n from labelled_samples group by 1,2,3;
create view v_investigator_events with(security_barrier=true) as
select i.incident_id,i.status as incident_status,i.title,ia.alert_id,a.status,a.severity,
d.detection_id,d.decision,d.risk_score,r.request_id,r.ts,r.endpoint,r.payload_redacted
from incidents i join incident_alerts ia using(incident_id) join alerts a using(alert_id)
join detection_results d using(detection_id) join requests r using(request_id)
where permitted_incident(i.assigned_to);
create view v_audit_completeness as select count(*) as missing_detection from requests r
where not exists(select from detection_results d where d.request_id=r.request_id);
reset role;
