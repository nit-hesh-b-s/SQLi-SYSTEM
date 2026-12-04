-- R01: Four-table linked event evidence (actually six relations).
select i.incident_id,a.alert_id,d.detection_id,r.request_id,r.user_id from incidents i
join incident_alerts ia using(incident_id) join alerts a using(alert_id)
join detection_results d using(detection_id) join requests r using(request_id);
-- R02: Endpoints with repeated flagged activity, GROUP BY/HAVING.
select r.endpoint,count(*) from requests r join detection_results d using(request_id)
where d.decision<>'ALLOW' group by r.endpoint having count(*)>1;
-- R03: Correlated subquery: detections per request.
select r.request_id,(select count(*) from detection_results d where d.request_id=r.request_id) from requests r;
-- R04: CTE severity distribution.
with high as(select * from alerts where severity in ('high','critical')) select status,count(*) from high group by status;
-- R05: Window: rolling hourly attack rate over six observed hours.
select hour,attacks,total,sum(attacks) over w / nullif(sum(total) over w,0)::numeric as rolling_rate
from v_hourly_attack_volume window w as(order by hour rows between 5 preceding and current row);
-- R06: Window: endpoint attack rank per hour.
with counts as(select date_trunc('hour',r.ts) as hour,endpoint,count(*) as n from requests r
join detection_results d using(request_id) where d.classification='sqli' group by 1,2)
select *,dense_rank() over(partition by hour order by n desc) as rank from counts;
-- R07: Chained CTE incident event timeline.
with linked as(select ia.incident_id,d.request_id,ia.alert_id from incident_alerts ia join incidents i using(incident_id) join alerts a using(alert_id)
join detection_results d using(detection_id)), timeline as(select linked.*,r.ts,r.endpoint from linked join requests r using(request_id))
select *,row_number() over(partition by incident_id order by ts,alert_id) as event_number from timeline;
-- R08: False-positive rate per model; NULL means no negative denominator.
select m.model_version,a.fp/nullif(a.fp+a.tn,0)::numeric as fpr from v_detection_accuracy a join model_runs m using(model_run_id);
-- R09: LEFT JOIN orphan alerts (expected zero).
select a.alert_id from alerts a left join incident_alerts ia using(alert_id) where ia.incident_id is null;
-- R10: Mandatory audit completeness (expected zero).
select * from v_audit_completeness;
-- R11: M:N alert coverage per incident.
select incident_id,count(*) as linked_alerts from incident_alerts group by incident_id;
-- R12: Dataset lineage by label/split.
select s.name,l.split,l.is_sqli,sum(l.n) as samples from data_sources s join v_dataset_split_summary l using(source_id) group by 1,2,3;
