-- Additive upgrade: raw-source and preprocessing facts remain SQL-queryable.
set role admin_dba;
alter table public.data_sources add column if not exists profile jsonb not null default '{}';
reset role;
