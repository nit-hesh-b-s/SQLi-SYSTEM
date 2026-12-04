from ml.source_io import harmonize
from ml.preprocess import template


def test_utf16_and_shifted_label_are_traceable(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text(
        'Sentence,Label,Unnamed: 2\n"\' OR 1=1--",,1\ncoffee,0,\nambiguous,x,y\n', encoding="utf-16"
    )
    frame, log = harmonize(path, "D2")
    assert frame.payload.tolist() == ["' OR 1=1--", "coffee"]
    assert frame.label_orig.tolist() == ["1", "0"]
    assert set(log.action) == {
        "recover_binary_label_from_lone_extra_column",
        "quarantine_ambiguous_schema_or_label",
    }


def test_equivalent_whitespace_numeric_and_comment_templates():
    assert template("'x' OR 1=1 -- a") == template("'y' or  2 = 2 -- b")
    assert template("SELECT 1;") == template("select 2")
