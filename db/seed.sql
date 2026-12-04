set role admin_dba;
insert into catalog values(1,'coffee'),(2,'synthetic-hidden-fixture') on conflict(item_id) do nothing;
insert into users(username,role) values('alice','analyst'),('bob','analyst'),('admin','admin'),('synthetic-customer','customer') on conflict(username) do nothing;
insert into principal_map(login_name,user_id,is_admin)
select p.login_name::name,u.user_id,p.is_admin from (values
 ('analyst_alice','alice',false),('analyst_bob','bob',false),
 ('investigator_alice','alice',false),('admin_service','admin',true)) p(login_name,username,is_admin)
join users u using(username) on conflict(login_name) do nothing;
insert into model_runs(model_version,git_sha,data_hash,params,thresholds)
values('rules-v1','RULES_ONLY','NO_TRAINING','{"kind":"rules-only"}','{"flag":0.35,"reject":0.7}') on conflict(model_version) do nothing;
insert into data_sources(source_id,name,url,licence,status) values
('D8','Synthetic local fixtures','local://generator','Project synthetic fixtures','SYNTHETIC') on conflict(source_id) do nothing;
reset role;
