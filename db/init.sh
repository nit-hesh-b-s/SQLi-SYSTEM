#!/bin/sh
set -eu
for file in roles schema seed views grants; do
 psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -f "/schema/$file.sql"
done
for migration in /schema/migrations/*.sql; do
 psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -f "$migration"
done
# psql variable quoting protects generated passwords; no passwords in source or logs.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
 -v app_pw="$APP_DB_PASSWORD" -v analyst_pw="$ANALYST_DB_PASSWORD" \
 -v admin_pw="$ADMIN_API_DB_PASSWORD" -v investigator_pw="$INVESTIGATOR_DB_PASSWORD" <<'SQL'
create role app_login login password :'app_pw' in role app_rw;
create role analyst_alice login password :'analyst_pw' in role analyst_ro;
create role admin_service login password :'admin_pw' in role admin_runtime;
create role investigator_alice login password :'investigator_pw' in role investigator_ro;
SQL
