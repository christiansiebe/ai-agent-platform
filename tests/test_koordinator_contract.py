"""Tests für den Koordinator-Vertrag (isoliert, ohne Odroid/Groq)."""

from koordinator_contract import (
    NoopCooldown,
    decide_post,
    parse_koordinator_response,
    report_hash,
)


def test_parser_gueltiger_befehl():
    raw = '{"hat_befehl":true,"befehl":"Lies Sensoren aus","ziel":"Wert","begruendung":"x"}'
    p = parse_koordinator_response(raw)
    assert p["hat_befehl"] is True
    assert p["befehl"] == "Lies Sensoren aus"


def test_parser_unbrauchbar_sicher_false():
    for raw in ("nicht json", "", "[]", "null"):
        p = parse_koordinator_response(raw)
        assert p["hat_befehl"] is False


def test_hat_befehl_ohne_befehl_text_fuehrt_zu_keinem_post():
    p = parse_koordinator_response('{"hat_befehl":true}')
    assert p["hat_befehl"] is True
    d = decide_post(p, now=100.0, last_noop_at=0.0)
    assert d["post"] is False and d["reason"] == "no_befehl"


def test_kanal_filter_blockiert_chatgpt():
    p = {"hat_befehl": True, "befehl": "Lies aus ChatGPT-Kanal", "ziel": "", "begruendung": ""}
    d = decide_post(p, now=100.0, last_noop_at=0.0)
    assert d["post"] is False and d["reason"] == "blocked_channel"


def test_noop_cooldown_verhindert_schnell_wiederholung():
    c = NoopCooldown(cooldown_s=3600.0)
    c.mark_noop("abc", now=0.0)
    assert c.allowed("abc", now=60.0) is False
    assert c.allowed("abc", now=3601.0) is True


def test_report_hash_deterministisch():
    assert report_hash("bericht") == report_hash("bericht")
    assert report_hash("bericht") != report_hash("bericht2")