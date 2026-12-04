import pandas as pd
import pytest
from ml.preprocess import sanitize, template
from ml.split_dataset import split_primary
from ml.leakage_check import check


def test_syntax_preserved_and_conflicts_logged():
    df = pd.DataFrame(
        {
            "payload": ["' OR 1=1--", "duplicate", "duplicate", "conflict", "conflict", ""],
            "is_sqli": [1, 0, 0, 0, 1, 0],
        }
    )
    clean, drops, conflicts = sanitize(df)
    assert clean.iloc[0].payload == "' OR 1=1--"
    assert len(drops) == 1 and len(conflicts) == 2 and len(clean) == 2
    assert template("'x' OR 1=1--") == template("'y' OR 2=2--")


def test_group_split_no_overlap_and_reproducible():
    df = pd.DataFrame(
        {
            "payload": [f"word_{i}" for i in range(100)],
            "is_sqli": [i % 2 for i in range(100)],
            "source_id": "D1",
        }
    )
    clean, _, _ = sanitize(df)
    a = split_primary(clean)
    b = split_primary(clean)
    assert a.split.equals(b.split)
    assert all(r["template_overlap"] == 0 for r in check(a))


def test_leakage_fails():
    df = pd.DataFrame({"split": ["train", "test"], "payload_hash": ["x", "x"], "group_id": ["g", "g"]})
    with pytest.raises(ValueError):
        check(df)
