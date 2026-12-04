import concurrent.futures
import os
import uuid
import psycopg
import pytest
from sqlalchemy import text
from app.config import engine
from app.schemas import EvaluateInput
from app.services import persist


def event(payload="' OR 1=1--"):
    return persist(
        EvaluateInput(request_id=uuid.uuid4(), endpoint="/test/" + uuid.uuid4().hex, payload=payload),
        "127.0.0.1",
    )


def test_seed_idempotent(db):
    from pathlib import Path

    before = db.execute("select username,role,status from users order by username").fetchall()
    db.execute(Path("db/seed.sql").read_text(), prepare=False)
    db.execute(Path("db/seed.sql").read_text(), prepare=False)
    after = db.execute("select username,role,status from users order by username").fetchall()
    assert before == after


def test_all_views_and_reports(db):
    from pathlib import Path
    import sqlparse

    for statement in sqlparse.split(Path("db/reports.sql").read_text()):
        db.execute(statement).fetchall()
    for (name,) in db.execute("select viewname from pg_views where schemaname='public'").fetchall():
        from psycopg import sql

        db.execute(sql.SQL("select * from {} limit 2").format(sql.Identifier(name))).fetchall()


def test_atomic_rollback_on_alert_failure(db):
    ident = uuid.uuid4()
    with pytest.raises(psycopg.errors.CheckViolation):
        with db.transaction():
            db.execute(
                "insert into requests(request_id,endpoint,http_method,source_ip_hash,request_hash,payload_redacted,response_ms,run_mode) values(%s,'/test','GET','synthetic','synthetic','fixture',0,'synthetic')",
                (ident,),
            )
            detection = db.execute(
                "insert into detection_results(request_id,model_run_id,rule_score,risk_score,classification,decision,reasons,latency_ms) select %s,model_run_id,1,1,'sqli','REJECT','{}',0 from model_runs where model_version='rules-v1' returning detection_id",
                (ident,),
            ).fetchone()[0]
            db.execute("insert into alerts(detection_id,severity) values(%s,'invalid')", (detection,))
    assert db.execute("select count(*) from requests where request_id=%s", (ident,)).fetchone()[0] == 0
    assert (
        db.execute("select count(*) from detection_results where request_id=%s", (ident,)).fetchone()[0] == 0
    )


def test_fifty_parallel_writes():
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        rows = list(pool.map(lambda _: event(), range(50)))
    assert len({r["request_id"] for r in rows}) == 50
    with engine("admin").connect() as conn:
        assert conn.execute(text("select missing_detection from v_audit_completeness")).scalar_one() == 0


def test_optimistic_lock_and_transition():
    from app.schemas import StatusPatch
    from app.services import status_update
    from fastapi import HTTPException
    from sqlalchemy.exc import IntegrityError

    row = event()
    updated = status_update(
        "incidents", row["incident_id"], StatusPatch(status="triaged", row_version=1), "analyst"
    )
    assert updated["row_version"] == 2
    with pytest.raises(HTTPException) as exc:
        status_update("incidents", row["incident_id"], StatusPatch(status="closed", row_version=1), "analyst")
    assert exc.value.status_code == 409
    status_update("incidents", row["incident_id"], StatusPatch(status="closed", row_version=2), "analyst")
    with pytest.raises(IntegrityError):
        status_update("incidents", row["incident_id"], StatusPatch(status="open", row_version=3), "analyst")


def test_audit_immutable_across_partitions(db):
    db.execute("select ensure_audit_partition((current_date+interval '1 month')::date)")
    for month in (0, 1):
        db.execute(
            "insert into audit_log(ts,actor,action,table_name,row_pk,details) values(date_trunc('month',now())+make_interval(months=>%s),'test','INSERT','fixture','1','{}')",
            (month,),
        )
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with db.transaction():
            db.execute("update audit_log set action='tamper' where table_name='fixture'")
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with db.transaction():
            db.execute("delete from audit_log where table_name='fixture'")


def test_runtime_roles_are_not_owners_and_denied_writes():
    from sqlalchemy.exc import DBAPIError

    for role in ("app", "analyst", "investigator"):
        for statement in (
            "create table forbidden(x int)",
            "delete from requests",
            "update audit_log set action='tamper'",
            "alter table incidents disable row level security",
        ):
            with pytest.raises(DBAPIError):
                with engine(role).begin() as conn:
                    conn.execute(text(statement))
        with engine(role).connect() as conn:
            assert conn.execute(text("select current_user")).scalar_one() != "admin_dba"


def test_rls_authenticated_login_and_views(db):
    row = event()
    with engine("analyst").connect() as conn:
        assert conn.execute(
            text("select incident_id from incidents where incident_id=:id"), {"id": row["incident_id"]}
        ).first()
    url = os.environ["BOB_DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
    with psycopg.connect(url) as bob:
        # An arbitrary GUC does not change the authenticated principal.
        bob.execute("set app.user_id='1'")
        assert (
            bob.execute("select * from incidents where incident_id=%s", (row["incident_id"],)).fetchall()
            == []
        )
        assert (
            bob.execute(
                "select * from v_incident_summary where incident_id=%s", (row["incident_id"],)
            ).fetchall()
            == []
        )


def test_fk_and_required_detection(db):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with db.transaction():
            db.execute("insert into incident_alerts values(999999999,999999999)")
    with pytest.raises(psycopg.errors.CheckViolation):
        with db.transaction():
            db.execute(
                "insert into requests(request_id,endpoint,http_method,source_ip_hash,request_hash,payload_redacted,response_ms,run_mode) values(%s,'/test','GET','s','h','x',0,'synthetic')",
                (uuid.uuid4(),),
            )
            db.execute("set constraints all immediate")


def test_correlation_duplicate_safe():
    row = event()

    def correlate(_):
        with engine().begin() as conn:
            return conn.execute(text("select correlate_alert(:id)"), {"id": row["alert_id"]}).scalar_one()

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        assert set(pool.map(correlate, range(10))) == {row["incident_id"]}
