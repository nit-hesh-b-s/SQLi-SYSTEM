"""Lossless stored syntax plus traceable sanitation and template grouping."""

import hashlib
import re
import unicodedata
from urllib.parse import unquote
import pandas as pd
import sqlparse


def exact_key(payload: str) -> str:
    normalized = unicodedata.normalize("NFC", payload.replace("\r\n", "\n").replace("\r", "\n"))
    return hashlib.sha256(normalized.encode()).hexdigest()


def template(payload: str) -> str:
    value = unquote(payload)
    value = re.sub(r"'(?:''|[^'])*'", "?", value)
    value = re.sub(r"\b\d+(?:\.\d+)?\b", "N", value)
    tokens = []
    for kind, text in sqlparse.lexer.tokenize(value):
        if kind in sqlparse.tokens.Whitespace or kind in sqlparse.tokens.Newline:
            continue
        tokens.append("<comment>" if kind in sqlparse.tokens.Comment else text.casefold())
    while tokens and tokens[-1] == ";":
        tokens.pop()
    return hashlib.sha256("\x1f".join(tokens).encode()).hexdigest()


def sanitize(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    frame = frame.copy()
    frame = frame[frame.payload.notna() & frame.payload.astype(str).str.strip().ne("")]
    frame["payload_hash"] = frame.payload.map(exact_key)
    conflicts = frame[frame.groupby("payload_hash").is_sqli.transform("nunique") > 1].copy()
    frame = frame[~frame.payload_hash.isin(conflicts.payload_hash)]
    drops = frame[frame.duplicated("payload_hash", keep="first")].copy()
    frame = frame.drop_duplicates("payload_hash", keep="first")
    frame["group_id"] = frame.payload.map(template)
    frame["payload_decoded"] = frame.payload.map(unquote)
    return frame, drops, conflicts
