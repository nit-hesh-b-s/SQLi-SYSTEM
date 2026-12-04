-- Bootstrap once with the migration connection. Runtime logins never own schema objects.
do $$ begin
  if not exists(select from pg_roles where rolname='admin_dba') then create role admin_dba nologin; end if;
  if not exists(select from pg_roles where rolname='app_rw') then create role app_rw nologin; end if;
  if not exists(select from pg_roles where rolname='analyst_ro') then create role analyst_ro nologin; end if;
  if not exists(select from pg_roles where rolname='investigator_ro') then create role investigator_ro nologin; end if;
  if not exists(select from pg_roles where rolname='admin_runtime') then create role admin_runtime nologin; end if;
end $$;
revoke create on schema public from public;
grant usage, create on schema public to admin_dba;
grant usage on schema public to app_rw, analyst_ro, investigator_ro, admin_runtime;
alter default privileges for role admin_dba in schema public revoke execute on functions from public;
