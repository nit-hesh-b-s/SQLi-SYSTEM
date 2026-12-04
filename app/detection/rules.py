"""Explainable bounded SQLi rules. Matched spans refer to decoded input."""

from dataclasses import asdict, dataclass
import re
from urllib.parse import unquote
import sqlparse


@dataclass(frozen=True)
class Rule:
    id: str
    category: str
    weight: float
    pattern: str


RULES = (
    Rule("R01", "tautology", 0.9, r"\bOR\s+(['\"]?)(\w+)\1\s*=\s*(['\"]?)\2\3"),
    Rule("R02", "union", 0.95, r"\bUNION\s+(?:ALL\s+)?SELECT\b"),
    Rule("R03", "boolean_blind", 0.75, r"\bAND\s+(?:\d+\s*[=<>]\s*\d+|(?:SUBSTRING|ASCII|LENGTH)\s*\()"),
    Rule("R04", "time_based", 0.95, r"\b(?:PG_SLEEP|SLEEP|BENCHMARK)\s*\(|\bWAITFOR\s+DELAY\b"),
    Rule("R05", "error_based", 0.85, r"\b(?:EXTRACTVALUE|UPDATEXML)\s*\(|\bCAST\s*\([^)]*\bAS\s+INT"),
    Rule("R06", "stacked", 0.95, r";\s*(?:SELECT|INSERT|UPDATE|DELETE|DROP|ALTER|EXEC)\b"),
    Rule("R07", "comment", 0.5, r"['\"]\s*(?:--|#|/\*)"),
    Rule("R08", "second_order", 0.7, r"(?:stored|profile|second[_ -]?order)\s*[:=].*['\"].*(?:--|\bOR\b)"),
)


def detect(payload: str) -> dict:
    decoded = unquote(payload[:4096]).replace("\r\n", "\n")
    # SQL-aware lexer exposes token classes while matching preserves source offsets.
    tokens = [{"type": str(kind), "text": value[:80]} for kind, value in sqlparse.lexer.tokenize(decoded)][
        :256
    ]
    hits = []
    for rule in RULES:
        match = re.search(rule.pattern, decoded, re.I | re.S)
        if match:
            hits.append({**asdict(rule), "span": list(match.span())})
    score = 1.0
    for hit in hits:
        score *= 1 - hit["weight"]
    return {"score": round(1 - score, 6), "matches": hits, "tokens": tokens}
