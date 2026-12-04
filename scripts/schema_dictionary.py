"""Render types, defaults, nullability and constraints from the actual PostgreSQL catalog."""

import os
from pathlib import Path
import psycopg

with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as conn:
    rows = conn.execute("""select table_name,column_name,data_type,is_nullable,coalesce(column_default,identity_generation,'')
    from information_schema.columns where table_schema='public' and table_name in
    (select tablename from pg_tables where schemaname='public' and tablename not like 'audit_log_%%')
    order by table_name,ordinal_position""").fetchall()
    constraints = conn.execute("""select c.relname,con.conname,pg_get_constraintdef(con.oid) from pg_constraint con
    join pg_class c on c.oid=con.conrelid join pg_namespace n on n.oid=c.relnamespace
    where n.nspname='public' and c.relname not like 'audit_log_%%' order by 1,2""").fetchall()
text = "# PostgreSQL schema dictionary\n\nGenerated from a freshly migrated PostgreSQL 16 database. Empty default means none. NOT NULL shown as nullable=NO. Identity columns use GENERATED ALWAYS.\n\n| Relation | Column | Type | Nullable | Default / identity |\n|---|---|---|---|---|\n"
text += "".join("| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |\n" for row in rows)
text += "\n## Keys and constraints (including FK actions)\n\n"
text += "".join(f"- `{table}.{name}`: `{definition}`\n" for table, name, definition in constraints)
text += "\nMonthly audit children inherit the parent append-only row trigger. Owner-only ensure_audit_partition creates current/next month safely with quoted identifiers and literals. Schedule it monthly with migration credentials; missing partitions fail closed.\n"
Path("docs/database_schema.md").write_text(text)
print(text)
