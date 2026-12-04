-- Authoritative ordered SQL migration, PostgreSQL 16. Owner: admin_dba.
set role admin_dba;
create table users (
 user_id bigint generated always as identity primary key,
 username text not null unique,
 role text not null check(role in ('customer','analyst','admin')),
 status text not null default 'active' check(status in ('active','locked','disabled')),
 created_at timestamptz not null default now()
);
create table principal_map (
 login_name name primary key,
 user_id bigint not null references users(user_id),
 is_admin boolean not null default false
);
-- Synthetic protected search fixture: no credentials or real customer data.
create table catalog(item_id integer primary key, name text not null);
create table data_sources (
 source_id text primary key, name text not null, url text not null,
 retrieved_at timestamptz, archive_name text, file_name text,
 size_bytes bigint check(size_bytes>=0), sha256 text,
 licence text not null default 'UNKNOWN', label_mapping jsonb not null default '{}',
 status text not null check(status in ('ACQUIRED','PARTIAL','BLOCKED','SYNTHETIC'))
);
create table labelled_samples (
 sample_id text primary key, source_id text not null references data_sources,
 payload text not null, payload_hash text not null, label_orig text not null,
 is_sqli smallint not null check(is_sqli in (0,1)), group_id text not null,
 split text not null check(split in ('train','val','test','heldout','adversarial')),
 category text not null default 'unknown', row_id text not null,
 unique(source_id,row_id)
);
create table model_runs (
 model_run_id bigint generated always as identity primary key,
 model_version text not null unique, git_sha text not null, data_hash text not null,
 params jsonb not null, thresholds jsonb not null, trained_at timestamptz not null default now()
);
create table evaluation_metrics (
 model_run_id bigint not null references model_runs,
 dataset_scope text not null, metric text not null, value numeric,
 primary key(model_run_id,dataset_scope,metric)
);
create table requests (
 request_id uuid primary key, ts timestamptz not null default now(),
 endpoint text not null, http_method text not null check(http_method in ('GET','POST')),
 user_id bigint references users on delete set null,
 source_ip_hash text not null, request_hash text not null,
 payload_redacted text not null check(length(payload_redacted)<=512),
 response_ms integer not null check(response_ms>=0),
 run_mode text not null check(run_mode in ('demo','test','synthetic')),
 ground_truth_label smallint check(ground_truth_label in (0,1))
);
create table detection_results (
 detection_id bigint generated always as identity primary key,
 request_id uuid not null references requests on delete cascade,
 model_run_id bigint not null references model_runs,
 rule_score numeric not null check(rule_score between 0 and 1),
 ml_score numeric check(ml_score between 0 and 1),
 risk_score numeric not null check(risk_score between 0 and 1),
 classification text not null check(classification in ('benign','sqli')),
 decision text not null check(decision in ('ALLOW','FLAG','REJECT')),
 reasons jsonb not null, latency_ms numeric not null check(latency_ms>=0),
 unique(request_id,model_run_id)
);
create table alerts (
 alert_id bigint generated always as identity primary key,
 detection_id bigint not null unique references detection_results on delete cascade,
 severity text not null check(severity in ('low','medium','high','critical')),
 status text not null default 'open' check(status in ('open','triaged','escalated','closed','false_positive')),
 created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
 row_version integer not null default 1 check(row_version>0)
);
create table incidents (
 incident_id bigint generated always as identity primary key,
 title text not null, severity text not null check(severity in ('low','medium','high','critical')),
 assigned_to bigint references users on delete set null,
 status text not null default 'open' check(status in ('open','triaged','escalated','closed','false_positive')),
 opened_at timestamptz not null default now(), closed_at timestamptz,
 row_version integer not null default 1 check(row_version>0),
 correlation_key text unique,
 check(closed_at is null or closed_at>=opened_at)
);
create table incident_alerts (
 incident_id bigint references incidents on delete cascade,
 alert_id bigint references alerts on delete cascade,
 primary key(incident_id,alert_id)
);
-- PostgreSQL partitioned uniqueness must include the partition key.
create table audit_log (
 audit_id bigint generated always as identity,
 ts timestamptz not null default now(), actor text not null, action text not null,
 table_name text not null, row_pk text not null, details jsonb not null,
 primary key(audit_id,ts)
) partition by range(ts);
create function ensure_audit_partition(month_start date) returns void
language plpgsql security definer set search_path=pg_catalog,public as $$
declare first_day date := date_trunc('month',month_start)::date;
begin
 execute format('create table if not exists public.%I partition of public.audit_log for values from (%L) to (%L)',
 'audit_log_'||to_char(first_day,'YYYYMM'),first_day,first_day+interval '1 month');
end $$;
select ensure_audit_partition(current_date);
select ensure_audit_partition((current_date+interval '1 month')::date);
create function immutable_audit() returns trigger language plpgsql as $$
begin raise exception 'audit log is append only' using errcode='42501'; end $$;
create trigger audit_immutable before update or delete on audit_log for each row execute function immutable_audit();
create function record_audit() returns trigger language plpgsql security definer
set search_path=pg_catalog,public as $$
declare body jsonb := to_jsonb(new); pk text;
begin
 pk := coalesce(body->>'request_id',body->>'alert_id',body->>'incident_id',body->>'detection_id');
 insert into public.audit_log(actor,action,table_name,row_pk,details)
 values(session_user,tg_op,tg_table_name,pk,jsonb_build_object('row_version',body->'row_version'));
 return new;
end $$;
create function increment_version() returns trigger language plpgsql as $$
begin
 if old.status<>new.status and not (
   (old.status='open' and new.status in ('triaged','escalated','false_positive')) or
   (old.status='triaged' and new.status in ('escalated','closed','false_positive')) or
   (old.status='escalated' and new.status in ('triaged','closed','false_positive'))
 ) then raise exception 'invalid status transition' using errcode='23514'; end if;
 new.row_version := old.row_version+1;
 if tg_table_name='alerts' then new.updated_at:=clock_timestamp();
 elsif new.status in ('closed','false_positive') then new.closed_at:=clock_timestamp(); end if;
 return new;
end $$;
create trigger alert_version before update on alerts for each row execute function increment_version();
create trigger incident_version before update on incidents for each row execute function increment_version();
do $$ declare t text; begin
 foreach t in array array['requests','detection_results','alerts','incidents','incident_alerts'] loop
 execute format('create trigger audit_change after insert or update on %I for each row execute function record_audit()',t);
 end loop;
end $$;
create function require_detection() returns trigger language plpgsql security definer set search_path=pg_catalog,public as $$
begin
 if exists(select from public.requests where request_id=new.request_id)
 and not exists(select from public.detection_results where request_id=new.request_id)
 then raise exception 'request requires detection' using errcode='23514'; end if;
 return null;
end $$;
create constraint trigger request_complete after insert on requests deferrable initially deferred
 for each row execute function require_detection();
create function permitted_incident(assignee bigint) returns boolean language sql stable security definer
set search_path=pg_catalog,public as $$
 select exists(select from public.principal_map p join public.users u using(user_id)
 where p.login_name=session_user and u.status='active' and (p.is_admin or p.user_id=assignee))
$$;
alter table incidents enable row level security;
alter table incidents force row level security;
create policy owner_incidents on incidents to admin_dba using(true) with check(true);
create policy analyst_incidents on incidents to analyst_ro,admin_runtime
 using(permitted_incident(assigned_to)) with check(permitted_incident(assigned_to));
-- Derive correlation from the persisted event; callers cannot choose assignment or key.
create function correlate_alert(event_id bigint) returns bigint language plpgsql security definer
set search_path=pg_catalog,public as $$
declare correlation text; result bigint; assignee bigint;
begin
 select concat(r.endpoint,'|',r.source_ip_hash,'|',coalesce(r.user_id::text,''),'|',floor(extract(epoch from r.ts)/900))
 into strict correlation from public.alerts a join public.detection_results d using(detection_id)
 join public.requests r using(request_id) where a.alert_id=event_id;
 perform pg_advisory_xact_lock(hashtextextended(correlation,0));
 select user_id into strict assignee from public.users where username='alice' and status='active';
 insert into public.incidents(title,severity,assigned_to,correlation_key)
 values('Correlated SQLi activity','high',assignee,correlation)
 on conflict(correlation_key) do nothing returning incident_id into result;
 if result is null then select incident_id into strict result from public.incidents where correlation_key=correlation; end if;
 insert into public.incident_alerts values(result,event_id) on conflict do nothing;
 return result;
end $$;
create index requests_ts_idx on requests(ts);
-- Narrow service function replaces a blanket UPDATE grant for measured processing time.
create function record_request_latency(event_id uuid, elapsed_ms integer) returns void language sql security definer
set search_path=pg_catalog,public as $$
 update public.requests set response_ms=elapsed_ms where request_id=event_id
$$;
create index requests_hash_idx on requests(request_hash);
create index requests_endpoint_ts_idx on requests(endpoint,ts);
create index alerts_open_idx on alerts(created_at) where status='open';
-- The unique(request_id, model_run_id) btree already covers the request_id prefix.
create index incident_alerts_alert_idx on incident_alerts(alert_id);
reset role;
