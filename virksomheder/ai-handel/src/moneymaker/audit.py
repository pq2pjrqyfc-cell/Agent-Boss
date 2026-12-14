"""Append-only revisionslog med hash-kæde og redaction af hemmeligheder/persondata (P12)."""
import hashlib
import json
import re

from .db import now

_PATTERNS = [
    (re.compile(r"(?i)\b(sk|pk|rk)_(live|test)_[A-Za-z0-9]{8,}"), "[REDACTED-KEY]"),
    (re.compile(r'(?i)"([A-Za-z_-]*(?:api[_-]?key|token|secret|password|adgangskode|authorization)[A-Za-z_-]*)"\s*:\s*"[^"]*"'), r'"\1": "[REDACTED]"'),
    (re.compile(r"(?i)(api[_-]?key|token|secret|password|adgangskode)\s*[:=]\s*[^\s\",}]+"), r"\1=[REDACTED]"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED-EMAIL]"),
    (re.compile(r"\b(?:\d[ -]?){13,19}\b"), "[REDACTED-CARD]"),
    (re.compile(r"\b[0-3]\d[01]\d\d{2}-?\d{4}\b"), "[REDACTED-CPR]"),
]


def redact(text: str) -> str:
    for pat, rep in _PATTERNS:
        text = pat.sub(rep, text)
    return text


def append(con, principal: str, action: str, decision: str, detail) -> None:
    """Skal kaldes inde i en åben transaktion."""
    detail_s = redact(json.dumps(detail, sort_keys=True, ensure_ascii=False, default=str))
    row = con.execute("SELECT hash FROM audit ORDER BY seq DESC LIMIT 1").fetchone()
    prev = row[0] if row else "GENESIS"
    ts = now()
    h = hashlib.sha256(f"{prev}|{ts}|{principal}|{action}|{decision}|{detail_s}".encode()).hexdigest()
    con.execute("INSERT INTO audit (ts, principal, action, decision, detail, prev_hash, hash) VALUES (?,?,?,?,?,?,?)",
                (ts, principal, action, decision, detail_s, prev, h))


def verify_chain(con) -> bool:
    prev = "GENESIS"
    for r in con.execute("SELECT * FROM audit ORDER BY seq"):
        h = hashlib.sha256(f"{prev}|{r['ts']}|{r['principal']}|{r['action']}|{r['decision']}|{r['detail']}".encode()).hexdigest()
        if r["prev_hash"] != prev or r["hash"] != h:
            return False
        prev = h
    return True
