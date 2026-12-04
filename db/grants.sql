grant select,insert on requests,detection_results,alerts to app_rw;
grant select on model_runs to app_rw;
grant select on catalog to app_rw;
grant update(status,updated_at) on alerts to app_rw;
grant usage on sequence detection_results_detection_id_seq,alerts_alert_id_seq to app_rw;
-- Database-level TEMP is DDL too; remove inherited PUBLIC connect/temp privileges.
do $$ begin
 execute format('revoke all on database %I from public',current_database());
 execute format('grant connect on database %I to app_rw,analyst_ro,investigator_ro,admin_runtime,admin_dba',current_database());
end $$;
grant execute on function correlate_alert(bigint) to app_rw;
grant execute on function record_request_latency(uuid,integer) to app_rw;
revoke all on function record_request_latency(uuid,integer) from public;
grant select on incidents,incident_alerts to analyst_ro,admin_runtime;
grant update(status) on incidents to analyst_ro,admin_runtime;
grant select on alerts,requests,detection_results,model_runs,evaluation_metrics,data_sources to analyst_ro,admin_runtime;
grant update(status,updated_at) on alerts to analyst_ro,admin_runtime;
grant select on audit_log to admin_runtime;
grant execute on function permitted_incident(bigint) to analyst_ro,admin_runtime;
grant select on v_top_attacking_sources,v_hourly_attack_volume,v_incident_summary,v_detection_accuracy,
 v_model_comparison,v_dataset_split_summary,v_audit_completeness to analyst_ro,admin_runtime;
grant select on v_incident_summary,v_investigator_events to investigator_ro;
grant execute on function permitted_incident(bigint) to investigator_ro;
revoke all on function ensure_audit_partition(date),immutable_audit(),record_audit(),increment_version(),require_detection() from public;
revoke all on function correlate_alert(bigint),permitted_incident(bigint) from public;
