"""Parse raw HTTP context without relabelling every anomaly as SQLi."""

import re
from urllib.parse import unquote_to_bytes, urlsplit


def parse_requests(raw: str, anomalous: bool) -> list[dict]:
    blocks = re.split(
        r"(?m)(?=^(?:GET|POST|PUT|DELETE|HEAD)\s+\S+\s+HTTP/1\.[01]\s*$)", raw.replace("\r\n", "\n")
    )
    rows = []
    for row_id, block in enumerate(blocks):
        match = re.match(r"(GET|POST|PUT|DELETE|HEAD)\s+(\S+)\s+HTTP/1\.[01]\n", block)
        if not match:
            continue
        method, url = match.groups()
        head, _, body = block.partition("\n\n")
        values = []
        for section in (urlsplit(url).query, body.strip()):
            for pair in section.split("&"):
                parameter, separator, payload = pair.partition("=")
                if separator:
                    values.append((parameter, payload))
        for position, (parameter, payload) in enumerate(values):
            decoded = unquote_to_bytes(payload.replace("+", " "))
            try:
                decoded = decoded.decode("utf-8")
            except UnicodeDecodeError:
                decoded = decoded.decode("latin-1")
            # Only explicit structural SQLi evidence is eligible; uncertain anomalies stay other_attack.
            evidence = bool(
                re.search(
                    r"(?:'\s*OR\s+(?:\d+\s*=\s*\d+|'\w+'?\s*=\s*'\w+)|'\s*OR\s*'\w+=\s*'\w+|;\s*(?:DROP\s+TABLE|SELECT\b)|UNION\s+SELECT|\b(?:PG_SLEEP|SLEEP)\s*\()",
                    decoded,
                    re.I,
                )
            )
            rows.append(
                dict(
                    row_id=f"{row_id}:{position}:{parameter}",
                    method=method,
                    url=url,
                    payload=payload,
                    category="sqli_evidence"
                    if anomalous and evidence
                    else "other_attack"
                    if anomalous
                    else "benign",
                    is_sqli=1 if anomalous and evidence else None if anomalous else 0,
                    label_basis="structural evidence requires review"
                    if anomalous and evidence
                    else "source context",
                )
            )
    return rows
