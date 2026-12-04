from ml.csic import parse_requests


def test_http_context_other_attacks_are_not_sqli():
    raw = "GET http://local/?q=%3Cscript%3E HTTP/1.1\r\nHost: local\r\n\r\n"
    row = parse_requests(raw, True)[0]
    assert row["category"] == "other_attack" and row["is_sqli"] is None
    assert parse_requests(raw, False)[0]["is_sqli"] == 0


def test_explicit_sql_structure_evidence_not_blanket_anomaly():
    raw = "GET http://local/?q=%27+OR+1%3D1-- HTTP/1.1\nHost: local\n\n"
    assert parse_requests(raw, True)[0]["category"] == "sqli_evidence"


def test_original_encoded_parameter_preserved_and_stacked_evidence():
    raw = "GET http://local/?q=%27%3B+DROP+TABLE+synthetic-- HTTP/1.1\nHost: local\n\n"
    row = parse_requests(raw, True)[0]
    assert row["payload"] == "%27%3B+DROP+TABLE+synthetic--"
    assert row["category"] == "sqli_evidence"
