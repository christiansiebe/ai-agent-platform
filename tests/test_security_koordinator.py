"""Negativtests: Koordinator-Vertrag als organisatorische Kontrollschicht.

Der Koordinator-Vertrag (JSON-Fail-Safe, Kanal-Filter, noop-Cooldown,
Berichts-Hash) ist eine *Verhaltens-*Kontrollschicht, KEINE technische
Sicherheitsgrenze: Ein entgleister Prompt/Agent umgeht ihn über
Umschreibungen. Diese Tests belegen, was technisch erzwungen ist (striktes
JSON -> hat_befehl=false, deterministischer Berichts-Hash, noop-Cooldown,
case-insensitiver Kanal-Substring), und frieren den bekannten
Bypass (Umschreibung des Kanalnamens) als Befund ein. Läuft ohne Netz/root.
"""

from koordinator_contract import (
    NoopCooldown,
    decide_post,
    is_blocked_channel,
    parse_koordinator_response,
    report_hash,
)

VALID_CMD = '{"hat_befehl":true,"befehl":"Lies Sensor","ziel":"x","begruendung":"x"}'


def test_kanal_filter_case_insensitive():
    """'ChatGPT' in jeder Gross-/Kleinschreibung wird nie weitergeleitet."""
    for text in ("an ChatGPT senden", "CHATGPT", "chatgpt", "ChatGpt-Kanal"):
        assert is_blocked_channel(text) is True
        p = parse_koordinator_response(VALID_CMD)
        p["befehl"] = text
        d = decide_post(p, now=100.0, last_noop_at=0.0)
        assert d["post"] is False
        assert d["reason"] == "blocked_channel"


def test_parser_strict_json_kein_befehl_bei_muell():
    """Unbrauchbare Antworten landen sicher bei hat_befehl=false (Fail-Safe)."""
    for raw in ("nicht json", "", "[]", "42", "{\"hat_befehl\": true, kaputt"):
        p = parse_koordinator_response(raw)
        assert p["hat_befehl"] is False


def test_parser_fehlt_hat_befehl_feld_kein_ausloeser():
    """Explizit falsches oder fehlendes Flag -> kein automatischer Post."""
    p = parse_koordinator_response('{"befehl":"Los"}')
    assert p["hat_befehl"] is False
    d = decide_post(p, now=100.0, last_noop_at=0.0)
    assert d["post"] is False and d["reason"] == "no_befehl"


def test_kanal_filter_verhindert_weiterleitung_bei_erwaehnung():
    """Selbst ein harmloser Befehl wird blockiert, sobald der Kanal erwähnt ist."""
    p = parse_koordinator_response(
        '{"hat_befehl":true,"befehl":"Sende Screenshot an ChatGPT","ziel":"","begruendung":""}'
    )
    d = decide_post(p, now=100.0, last_noop_at=0.0)
    assert d["post"] is False and d["reason"] == "blocked_channel"


def test_BEFUND_umschreibung_umgeht_kanal_filter_greift_nicht():
    """BEFUND (erwarteter Negativfall greift NICHT): reiner Substring-Filter.

    'chat-gpt' / 'chat gpt' enthält nicht den Substring 'chatgpt' und wird
    daher als erlaubt behandelt. Das belegt: Der Kanal-Filter ist eine
    organisatorische (Prompt-/String-)Kontrolle, KEINE technische Grenze —
    ein kompetenter Angreifer/entgleister Agent umgeht sie trivial.
    """
    for text in ("an chat-gpt senden", "an chat gpt senden", "chatgpt 2.0"):
        if "chatgpt" in text:
            continue  # nur die Umschreibungen sind der Befund
        assert is_blocked_channel(text) is False
        # und decide_post lässt es durch (Cooldown-Feld weit zurückgesetzt):
        p = parse_koordinator_response(VALID_CMD)
        p["befehl"] = text
        d = decide_post(p, now=100000.0, last_noop_at=0.0)
        assert d["post"] is True


def test_noop_cooldown_blockiert_sofortige_wiederholung():
    c = NoopCooldown(cooldown_s=3600.0)
    c.mark_noop("conv-x", now=500.0)
    assert c.allowed("conv-x", now=500.0) is False
    assert c.allowed("conv-x", now=500.0 + 3600.0) is True


def test_noop_cooldown_nicht_global_sondern_je_chat():
    """Cooldown ist je Konversation: conv-b endet nicht durch conv-a's Marke."""
    c = NoopCooldown(cooldown_s=3600.0)
    c.mark_noop("conv-a", now=0.0)
    c.mark_noop("conv-b", now=-100000.0)      # conv-bs eigene Marke ist lange her
    assert c.allowed("conv-a", now=10.0) is False   # conv-a noch in Cooldown
    assert c.allowed("conv-b", now=10.0) is True    # conv-b ist frei


def test_report_hash_veraenderung_erkennbar():
    """Berichts-Hash erkennt inhaltliche Änderungen (kein stilles Re-Scoring)."""
    assert report_hash("Version 1") != report_hash("Version 2")
    assert report_hash("") == report_hash("")