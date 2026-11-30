"""Isolierte, repräsentative Repräsentation der Verifier-Logik.

Abbildung der tatsächlich implementierten Logik aus `/opt/ohverifier/verifier.py`
(realer Betrieb, 2026-11-30): Verdict-Validierung und HMAC-SHA256-Signatur.

WICHTIG: Diese Datei ist KEINE Kopie des Produktivcodes; sie enthält keinen
Schlüssel und keine Betriebsdetails. Sie dient dazu, das Verdict-Format und
die Prüfregeln in den Repo-Tests ohne das Originalsystem abzubilden.
"""

from __future__ import annotations

import hashlib
import hmac
import time
from datetime import datetime, timezone

VALID_VERDICTS = ("VERIFIED", "VERIFICATION_FAILED", "INCOMPLETE", "NOT_TESTED")

MAX_AGE_S = 300
FUTURE_TOLERANCE_S = 60


def sign(key: bytes, subject: str, verdict: str, nonce: str, ts: str) -> str:
    """Signatur real: HMAC-SHA256 über 'subject|verdict|nonce|ts'."""
    msg = f"{subject}|{verdict}|{nonce}|{ts}".encode()
    return hmac.new(key, msg, hashlib.sha256).hexdigest()


def _ts_age(ts: str, now: float = None):
    try:
        t = datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None
    return (now or time.time()) - t


def verify(subject: str, nonce: str, ts: str, checks, key: bytes, now: float = None) -> dict:
    """Liefert ein signiertes Verdict gemäß der realen Prüfkette."""
    now = now if now is not None else time.time()
    ts_str = str(ts) if ts is not None else ""
    subject = str(subject or "")

    def answer(verdict: str, err=None, results=None):
        body = {"verdict": verdict, "subject": subject, "nonce": nonce,
                "ts": ts, "checks": results or []}
        if err:
            body["error"] = err
        body["sig"] = sign(key, subject, verdict, nonce, ts_str)
        return body

    if not subject or not nonce or not ts_str:
        return answer("INCOMPLETE", err="missing_fields")
    age = _ts_age(ts_str, now)
    if age is None:
        return answer("INCOMPLETE", err="bad_ts")
    if age > MAX_AGE_S:
        return answer("INCOMPLETE", err="stale")
    if age < -FUTURE_TOLERANCE_S:
        return answer("INCOMPLETE", err="future_ts")
    if not checks:
        return answer("NOT_TESTED", err="no_checks")

    results = [{"id": c.get("id"), "exit": c.get("exit"), "expect": c.get("expect", 0)}
               for c in checks]
    ok = all(r["exit"] == r["expect"] for r in results)
    return answer("VERIFIED" if ok else "VERIFICATION_FAILED", results=results)


class Ledger:
    """In-Memory-Pendant zum realen JSONL-Ledger und nonce-Replay-Schutz."""

    def __init__(self):
        self._nonces = set()

    def seen(self, nonce: str) -> bool:
        seen = nonce in self._nonces
        self._nonces.add(nonce)
        return seen


def verify_with_replay(log: Ledger, subject, nonce, ts, checks, key, now=None):
    """Wie `verify`, aber mit nonce-Replay-Schutz (wie im realen Verifier)."""
    if log.seen(nonce):
        return {**verify(subject, nonce, ts, checks, key, now),
                "error": "nonce_reused", "verdict": "INCOMPLETE"}
    return verify(subject, nonce, ts, checks, key, now)