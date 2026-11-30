"""Tests für das Verifier-Verdict-Modell (isoliert repräsentativ)."""

import time

from verifier_harness import Ledger, verify, verify_with_replay, sign, VALID_VERDICTS

KEY = b"test-key-bytes"


def _req(now=None, ts=None, checks=None):
    now = now if now is not None else time.time()
    ts = ts or time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(now))
    return {
        "subject": "job-1",
        "nonce": "n-1",
        "ts": ts,
        "checks": checks or [{"id": "c1", "exit": 0, "expect": 0}],
        "now": now,
    }


def test_verified_wenn_alle_exit_ok():
    r = verify("job-1", "n-1", _req()["ts"], [{"id": "c1", "exit": 0}], KEY, now=time.time())
    assert r["verdict"] == "VERIFIED"
    assert r["checks"][0]["id"] == "c1"


def test_failed_wenn_exit_abweicht():
    r = verify("job-1", "n-1", _req()["ts"], [{"id": "c1", "exit": 3, "expect": 0}], KEY,
               now=time.time())
    assert r["verdict"] == "VERIFICATION_FAILED"


def test_incomplete_missing_fields():
    r = verify("", "", "", [{"id": "c1", "exit": 0}], KEY, now=time.time())
    assert r["verdict"] == "INCOMPLETE"
    assert r["error"] == "missing_fields"


def test_incomplete_stale():
    now = time.time()
    old_ts = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(now - 10_000))
    r = verify("job-1", "n-1", old_ts, [{"id": "c1", "exit": 0}], KEY, now=now)
    assert r["verdict"] == "INCOMPLETE"
    assert r["error"] == "stale"


def test_incomplete_bad_ts():
    r = verify("job-1", "n-1", "kein-zeitstempel", [{"id": "c1", "exit": 0}], KEY, now=time.time())
    assert r["verdict"] == "INCOMPLETE"
    assert r["error"] == "bad_ts"


def test_not_tested_ohne_checks():
    r = verify("job-1", "n-1", _req()["ts"], [], KEY, now=time.time())
    assert r["verdict"] == "NOT_TESTED"


def test_signatur_deterministisch_und_bindend():
    s1 = sign(KEY, "a", "VERIFIED", "n", "t")
    s2 = sign(KEY, "a", "VERIFIED", "n", "t")
    s3 = sign(KEY, "a", "VERIFICATION_FAILED", "n", "t")
    assert s1 == s2 and s1 != s3
    assert len(s1) == 64


def test_non_replay_schutz():
    now = time.time()
    led = Ledger()
    r1 = verify_with_replay(led, "job-1", "n-rep", _req(now=now)["ts"],
                            [{"id": "c1", "exit": 0}], KEY, now=now)
    r2 = verify_with_replay(led, "job-1", "n-rep", _req(now=now)["ts"],
                            [{"id": "c1", "exit": 0}], KEY, now=now)
    assert r1["verdict"] != "INCOMPLETE" or r1["error"] in (None, "")
    assert r2["verdict"] == "INCOMPLETE" and r2["error"] == "nonce_reused"


def test_verdict_menge_gueltig():
    assert set(VALID_VERDICTS) == {"VERIFIED", "VERIFICATION_FAILED", "INCOMPLETE", "NOT_TESTED"}