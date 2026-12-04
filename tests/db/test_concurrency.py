"""Independent real connections and deterministic coordination for isolation demos."""

from concurrent.futures import ThreadPoolExecutor
import os
import threading
import psycopg


def test_lost_update_and_for_update(db):
    # Deliberately unsafe owner-only demo on a disposable incident; runtime uses row_version.
    ident = db.execute(
        "insert into incidents(title,severity,assigned_to) select '0','low',user_id from users where username='alice' returning incident_id"
    ).fetchone()[0]
    db.commit()
    barrier = threading.Barrier(2)

    def lost(_):
        with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as c:
            old = int(c.execute("select title from incidents where incident_id=%s", (ident,)).fetchone()[0])
            barrier.wait(timeout=10)
            c.execute("update incidents set title=%s where incident_id=%s", (str(old + 1), ident))

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lost, range(2)))
    assert db.execute("select title from incidents where incident_id=%s", (ident,)).fetchone()[0] == "1"
    db.execute("update incidents set title='0' where incident_id=%s", (ident,))
    db.commit()

    def locked(_):
        with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as c:
            old = int(
                c.execute("select title from incidents where incident_id=%s for update", (ident,)).fetchone()[
                    0
                ]
            )
            c.execute("update incidents set title=%s where incident_id=%s", (str(old + 1), ident))

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(locked, range(2)))
    assert db.execute("select title from incidents where incident_id=%s", (ident,)).fetchone()[0] == "2"


def test_serializable_retry_40001(db):
    ident = db.execute(
        "insert into incidents(title,severity,assigned_to) select '0','low',user_id from users where username='alice' returning incident_id"
    ).fetchone()[0]
    db.commit()
    barrier = threading.Barrier(2)
    failures = []

    def worker(_):
        for attempt in range(4):
            try:
                with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as c:
                    c.execute("set transaction isolation level serializable")
                    old = int(
                        c.execute("select title from incidents where incident_id=%s", (ident,)).fetchone()[0]
                    )
                    if attempt == 0:
                        barrier.wait(timeout=10)
                    c.execute("update incidents set title=%s where incident_id=%s", (str(old + 1), ident))
                return
            except psycopg.errors.SerializationFailure as exc:
                failures.append(exc.sqlstate)
        raise AssertionError("bounded serializable retries exhausted")

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(worker, range(2)))
    assert "40001" in failures
    assert db.execute("select title from incidents where incident_id=%s", (ident,)).fetchone()[0] == "2"
