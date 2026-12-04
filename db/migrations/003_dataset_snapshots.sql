-- Preserve previous sample evidence while exposing exact active pipeline membership.
set role admin_dba;
create table if not exists dataset_snapshots (
 data_hash text primary key, created_at timestamptz not null default now(),
 sample_count bigint not null check(sample_count>=0)
);
create table if not exists sample_snapshot_members (
 data_hash text references dataset_snapshots on delete restrict,
 sample_id text references labelled_samples on delete restrict,
 split text not null check(split in ('train','val','test','heldout','adversarial')),
 group_id text not null,
 primary key(data_hash,sample_id)
);
create table if not exists active_dataset (
 singleton boolean primary key default true check(singleton),
 data_hash text not null references dataset_snapshots
);
create or replace view v_dataset_split_summary as
select l.source_id,m.split,l.is_sqli,count(*) as n from active_dataset a
join sample_snapshot_members m using(data_hash) join labelled_samples l using(sample_id)
group by l.source_id,m.split,l.is_sqli;
reset role;
