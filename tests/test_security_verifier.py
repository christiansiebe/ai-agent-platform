"""Negativtests: Sicherheitsgrenzen des Verifier-Modells (Security-Audit).

Ergänzt tests/test_verifier_model.py um gezielte *Angriffs*/-Negativfälle:
HMAC mit falschem Schlüssel, Signatur-Bindung an jedes Feld, nonce-Replay,
Zeitfenster (stale/future/bad_ts), fehlende Pflichtfelder und das Verbot
eines stillen VERIFIED ohne echte Checks. Laufen ohne Netz/root/Produktiv-
Ressourcen; das Verifier-Modell wird aus `examples/verifier_harness.py`
importiert.
"""

import hashlib
import hmac
import pathlib
import time

import verifier_harness
from verifier_harness import (
    FUTURE_TOLERANCE_S,
    MAX_AGE_S,
    Ledger,
    sign,
    verify,
    verify_with_replay,
)

KEY = b"security-audit-test-key"
OTHER_KEY = b"total-anderer-schluessel"


def _ts_offset(now, delta_s):
    return time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime(now + delta_s))


def test_import_kommt_aus_examples_verzeichnis():
    """Beweis: der Import löst gegen examples/ auf (nicht gegen Systemkopie)."""
    mod_path = str(pathlib.Path(verifier_harness.__file__).resolve())
    expected = str(pathlib.Path(__file__).resolve().parents[1] / "examples")
    assert mod_path.startswith(expected + "/") or mod_path == expected


def test_hmac_falscher_schluessel_signiert_anders():
    """Signatur ist schlüsselgebunden: gleiche Eingabe, anderer Key -> andere Sig."""
    payload = ("job-9", "VERIFIED", "nonce-9", "2026-11-30T10:00:00+00:00")
    s_ok = sign(KEY, *payload)
    s_fake = sign(OTHER_KEY, *payload)
    assert s_ok != s_fake
    assert len(s_ok) == 64 and len(s_fake) == 64


def test_signatur_bindet_alle_felder():
    """Jedes Feld (subject/verdict/nonce/ts) ist Teil des signierten Tupels."""
    base = ("job-1", "VERIFIED", "nonce-1", "2026-11-30T10:00:00+00:00")
    sig = sign(KEY, *base)
    for idx, replacement in (
        (0, "job-2"),
        (1, "VERIFICATION_FAILED"),
        (2, "nonce-2"),
        (3, "2026-11-30T10:00:01+00:00"),
    ):
        tampered = list(base)
        tampered[idx] = replacement
        assert sign(KEY, *tampered) != sig


def test_verdict_manipulation_am_body_erkennbar():
    """Empfänger-Seite: Signatur deckt manipulierte Felder (hier Verdict) auf."""
    now = time.time()
    ts = _ts_offset(now, 0)
    checks = [{"id": "c1", "exit": 0}]
    body = verify("job-1", "nonce-1", ts, checks, KEY, now=now)
    assert body["verdict"] == "VERIFIED"
    forged = dict(body)
    forged["verdict"] = "NOT_TESTED"
    # Empfänger berechnet die erwartete Signatur über die manipulierten Claims:
    claimed_sig = sign(KEY, forged["subject"], forged["verdict"], forged["nonce"], ts)
    assert not hmac.compare_digest(forged["sig"], claimed_sig)
    # Positivkontrolle: Original-Signatur passt zum Original-Verdict.
    orig_sig = sign(KEY, body["subject"], body["verdict"], body["nonce"], ts)
    assert hmac.compare_digest(body["sig"], orig_sig)


def test_nonce_reuse_zweiter_aufruf_abgelehnt():
    """Replay: dieselbe nonce wird beim 2. Aufruf verworfen (INCOMPLETE)."""
    ledger = Ledger()
    now = time.time()
    ts = _ts_offset(now, 0)
    checks = [{"id": "c1", "exit": 0}]
    first = verify_with_replay(ledger, "job-1", "noreplay-1", ts, checks, KEY, now=now)
    second = verify_with_replay(ledger, "job-1", "noreplay-1", ts, checks, KEY, now=now)
    assert first["verdict"] == "VERIFIED"
    assert second["verdict"] == "INCOMPLETE"
    assert second["error"] == "nonce_reused"


def test_andere_nonce_gleiche_anfrage_akzeptiert():
    """Replay-Schutz ist nonce-spezifisch: neue nonce bei gleichem Rest ist ok."""
    ledger = Ledger()
    now = time.time()
    checks = [{"id": "c1", "exit": 0}]
    r1 = verify_with_replay(ledger, "job-1", "nonce-a", _ts_offset(now, 0), checks, KEY, now=now)
    r2 = verify_with_replay(ledger, "job-1", "nonce-b", _ts_offset(now, 0), checks, KEY, now=now)
    assert r1["verdict"] == "VERIFIED"
    assert r2["verdict"] == "VERIFIED"


def test_leere_nonce_abgelehnt():
    """nonce "" -> Pflichtfeld fehlt, kein Verdict."""
    now = time.time()
    r = verify("job-1", "", _ts_offset(now, 0), [{"id": "c1", "exit": 0}], KEY, now=now)
    assert r["verdict"] == "INCOMPLETE"
    assert r["error"] == "missing_fields"


def test_abgelaufenes_zeitfenster_stale():
    """ts älter als MAX_AGE_S -> INCOMPLETE (stale)."""
    now = time.time()
    r = verify("job-1", "nonce-s", _ts_offset(now, -(MAX_AGE_S + 1)),
               [{"id": "c1", "exit": 0}], KEY, now=now)
    assert r["verdict"] == "INCOMPLETE"
    assert r["error"] == "stale"


def test_zeitfenster_zukunft_abgelehnt():
    """ts mehr als FUTURE_TOLERANCE_S in der Zukunft -> INCOMPLETE (future_ts)."""
    now = time.time()
    r = verify("job-1", "nonce-f", _ts_offset(now, FUTURE_TOLERANCE_S + 1),
               [{"id": "c1", "exit": 0}], KEY, now=now)
    assert r["verdict"] == "INCOMPLETE"
    assert r["error"] == "future_ts"


def test_zeitfenster_zukunft_innerhalb_toleranz_ok():
    """Kleiner Zukunftsversatz (z. B. Uhren-Drift) bleibt nutzbar."""
    now = time.time()
    r = verify("job-1", "nonce-ft", _ts_offset(now, FUTURE_TOLERANCE_S - 30),
               [{"id": "c1", "exit": 0}], KEY, now=now)
    assert r["verdict"] == "VERIFIED"


def test_unparsbarer_zeitstempel_abgelehnt():
    """Missbrauchter ts (kein ISO-Datum) -> INCOMPLETE (bad_ts), kein Befehlsausgang."""
    for garbage in ("kein-zeitstempel", "0", "-", "2026-99-99T99:99:99+00:00"):
        r = verify("job-1", "nonce-b", garbage, [{"id": "c1", "exit": 0}], KEY, now=time.time())
        assert r["verdict"] == "INCOMPLETE"
        assert r["error"] == "bad_ts"


def test_leere_checks_kein_stilles_verdict():
    """0 Checks -> NOT_TESTED (verhindert 'VERIFIED' ohne Prüfbeleg)."""
    now = time.time()
    r = verify("job-1", "nonce-e", _ts_offset(now, 0), [], KEY, now=now)
    assert r["verdict"] == "NOT_TESTED"
    assert r["error"] == "no_checks"


def test_checks_exit_abweichung_kein_falsches_pass():
    """Exit != erwartet -> VERIFICATION_FAILED statt gefälschtem VERIFIED."""
    now = time.time()
    r = verify("job-1", "nonce-x", _ts_offset(now, 0),
               [{"id": "c1", "exit": 3, "expect": 0}], KEY, now=now)
    assert r["verdict"] == "VERIFICATION_FAILED"


def test_ohne_subject_oder_ts_abgelehnt():
    """Fehlende Pflichtfelder (subject/ts) -> INCOMPLETE, nie ein Verdict."""
    now = time.time()
    for kw in ({"nonce": "n", "ts": _ts_offset(now, 0)},
               {"subject": "job-1", "nonce": "n"}):
        r = verify(kw.get("subject", ""), kw.get("nonce", ""), kw.get("ts", ""),
                   [{"id": "c1", "exit": 0}], KEY, now=now)
        assert r["verdict"] == "INCOMPLETE"
        assert r["error"] == "missing_fields"