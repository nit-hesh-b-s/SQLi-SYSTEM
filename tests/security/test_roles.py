import uuid
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from app.config import engine
from app.schemas import EvaluateInput
from app.services import persist


def test_app_column_grants_and_analyst_assignment_denied():
    row = persist(
        EvaluateInput(request_id=uuid.uuid4(), endpoint="/roles/" + uuid.uuid4().hex, payload="' OR 1=1--"),
        "local",
    )
    for role, sql in [
        ("app", "update alerts set severity='critical' where alert_id=:id"),
        ("app", "update alerts set row_version=99 where alert_id=:id"),
        ("analyst", "update incidents set assigned_to=null where incident_id=:id"),
        ("app", "select * from users"),
        ("app", "create temporary table forbidden_temp(x int)"),
        ("investigator", "select * from data_sources"),
    ]:
        with pytest.raises(DBAPIError):
            with engine(role).begin() as c:
                c.execute(text(sql), {"id": row["alert_id"] if role == "app" else row["incident_id"]})
    with engine().begin() as c:
        c.execute(text("update alerts set status='triaged' where alert_id=:id"), {"id": row["alert_id"]})


def test_parameterization_independent_of_detector():
    # Every fixture reaches the bound query without consulting the detector.
    from scripts.prevention import ATTACKS

    with engine().connect() as c:
        for case in ATTACKS:
            rows = (
                c.execute(
                    text("select item_id,name from catalog where name=:payload"), {"payload": case["payload"]}
                )
                .mappings()
                .all()
            )
            assert len(rows) == (1 if case["category"] == "benign" else 0)
        assert c.execute(text("select count(*) from catalog")).scalar_one() == 2
