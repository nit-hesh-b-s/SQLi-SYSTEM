"""Additional PostgreSQL domain, key and referential-action regressions."""

import psycopg
import pytest


@pytest.mark.parametrize(
    "statement,state",
    [
        ("insert into catalog values(1,'duplicate')", "23505"),
        ("insert into catalog values(900001,null)", "23502"),
        ("insert into incident_alerts values(900000001,900000001)", "23503"),
        ("update requests set http_method='DELETE'", "23514"),
        ("update requests set payload_redacted=repeat('x',513)", "23514"),
        ("update requests set run_mode='unlabelled'", "23514"),
        ("update detection_results set risk_score='NaN'", "23514"),
        ("update detection_results set rule_score=-1", "23514"),
        ("insert into alerts(detection_id,severity,row_version) select detection_id,'high',0 from detection_results limit 1", "23514"),
    ],
)
def test_invalid_domains_and_keys_rollback(db, statement, state):
    assert db.info.dbname.startswith("sqli_test_")
    with pytest.raises(psycopg.Error) as failure:
        with db.transaction(force_rollback=True):
            db.execute(statement)
    assert failure.value.sqlstate == state
    assert db.execute("select missing_detection from v_audit_completeness").fetchone()[0] == 0


def test_per_model_duplicate_is_rejected(db):
    with pytest.raises(psycopg.errors.UniqueViolation):
        with db.transaction(force_rollback=True):
            db.execute(
                """insert into detection_results
                (request_id,model_run_id,rule_score,ml_score,risk_score,classification,decision,reasons,latency_ms)
                select request_id,model_run_id,rule_score,ml_score,risk_score,classification,decision,reasons,latency_ms
                from detection_results limit 1"""
            )


def test_row_version_is_owned_by_update_trigger(db):
    row = db.execute("select alert_id,row_version from alerts limit 1").fetchone()
    assert row is not None
    with db.transaction(force_rollback=True):
        version = db.execute(
            "update alerts set row_version=0 where alert_id=%s returning row_version", (row[0],)
        ).fetchone()[0]
        assert version == row[1] + 1


def test_request_cascade_preserves_integrity_on_rollback(db):
    row = db.execute(
        "select r.request_id,d.detection_id,a.alert_id from requests r "
        "join detection_results d using(request_id) join alerts a using(detection_id) limit 1"
    ).fetchone()
    assert row is not None
    with db.transaction(force_rollback=True):
        db.execute("delete from requests where request_id=%s", (row[0],))
        assert not db.execute("select 1 from detection_results where detection_id=%s", (row[1],)).fetchall()
        assert not db.execute("select 1 from alerts where alert_id=%s", (row[2],)).fetchall()
        assert not db.execute("select 1 from incident_alerts where alert_id=%s", (row[2],)).fetchall()
    assert db.execute("select 1 from requests where request_id=%s", (row[0],)).fetchone()


def test_membership_restricts_snapshot_deletion(db):
    row = db.execute("select data_hash from sample_snapshot_members limit 1").fetchone()
    if row is None:
        # Build a transaction-local snapshot fixture; independent of real data availability.
        with db.transaction(force_rollback=True):
            db.execute("insert into dataset_snapshots values('qa-restrict',now(),0)")
            db.execute("insert into active_dataset values(true,'qa-restrict') on conflict(singleton) do update set data_hash=excluded.data_hash")
            with pytest.raises(psycopg.errors.ForeignKeyViolation):
                with db.transaction():
                    db.execute("delete from dataset_snapshots where data_hash='qa-restrict'")
    else:
        with pytest.raises(psycopg.errors.ForeignKeyViolation):
            with db.transaction(force_rollback=True):
                db.execute("delete from dataset_snapshots where data_hash=%s", (row[0],))


def test_report_aggregate_matches_base_join(db):
    expected = db.execute("select count(*) from requests join detection_results using(request_id)").fetchone()[0]
    actual = db.execute("select coalesce(sum(total),0) from v_hourly_attack_volume").fetchone()[0]
    assert actual == expected
    expected_attacks = db.execute("select count(*) from detection_results where classification='sqli'").fetchone()[0]
    assert db.execute("select coalesce(sum(attacks),0) from v_top_attacking_sources").fetchone()[0] == expected_attacks
