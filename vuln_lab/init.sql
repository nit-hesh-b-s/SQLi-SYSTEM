-- Separate disposable database; only two synthetic catalog records, no credentials.
create table catalog(item_id integer primary key,name text not null);
insert into catalog values(1,'coffee'),(2,'synthetic-hidden-fixture');
create role lab_reader login;
revoke all on database lab from public;
grant connect on database lab to lab_reader;
grant usage on schema public to lab_reader;
grant select on catalog to lab_reader;
revoke create on schema public from public;
