"""Isolierte, repräsentative Repräsentation des Koordinator-Vertrags.

Abbildung der tatsächlich implementierten Schnittstellenlogik aus
`/usr/local/sbin/groq_koordinator.py` (realer Betrieb, 2026-11-30).

WICHTIG: Diese Datei ist KEINE Kopie des Produktivcodes und enthält keine
Betriebsdetails. Sie bildet die Vertrags- und Filterlogik als reine,
testbare Funktionen ab, sodass die Repo-Tests ohne Odroid/API laufen.
"""

import json
import time

# Kanäle, die nie weitergeleitet werden dürfen (real: deaktivierter Kanal)
BLOCKED_CHANNEL_KEYWORDS = ("chatgpt",)


def parse_koordinator_response(raw: str) -> dict:
    """Interpretiert die Groq-Antwort. Muss strikt JSON sein.

    Realverhalten: bei Parse-Fehler wird sicher `hat_befehl=false` verwendet
    (kein Crash, kein unkontrollierter Post).
    """
    try:
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError("nicht-Objekt")
    except Exception:
        return {"hat_befehl": False, "befehl": "", "ziel": "", "begruendung": ""}
    return {
        "hat_befehl": bool(parsed.get("hat_befehl", False)),
        "befehl": str(parsed.get("befehl") or ""),
        "ziel": str(parsed.get("ziel") or ""),
        "begruendung": str(parsed.get("begruendung") or ""),
    }


def is_blocked_channel(befehl: str) -> bool:
    """Kanal-Filter: verbotene Kanalerwähnungen nie weiterleiten.

    Real: `groq_koordinator.py` prüft `"chatgpt"` im Befehl und postet nicht.
    """
    low = (befehl or "").lower()
    return any(kw in low for kw in BLOCKED_CHANNEL_KEYWORDS)


def decide_post(parsed: dict, now: float, last_noop_at: float, noop_cooldown_s: float = 3600.0) -> dict:
    """Entscheidet, ob ein Koordinator-Befehl gepostet werden soll.

    - nur posten, wenn `hat_befehl` UND `befehl` vorhanden
    - Kanal-Filter blockiert
    - noop-Cooldown: nach `hat_befehl=false` wird der Chat eine Kühlzeit lang
      nicht erneut angefragt (real: kein erneuter Lauf für denselben Abschluss)
    """
    if not parsed.get("hat_befehl") or not parsed.get("befehl"):
        return {"post": False, "reason": "no_befehl"}
    if is_blocked_channel(parsed["befehl"]):
        return {"post": False, "reason": "blocked_channel"}
    if now < last_noop_at + noop_cooldown_s:
        return {"post": False, "reason": "noop_cooldown"}
    return {"post": True, "reason": "ok"}


class NoopCooldown:
    """Abkühltabelle: verhindert Prompt-/Quota-Verschwendung nach Noop-Runden."""

    def __init__(self, cooldown_s: float = 3600.0):
        self.cooldown_s = cooldown_s
        self._last = {}

    def allowed(self, conv_id: str, now: float = None) -> bool:
        now = time.time() if now is None else now
        return now >= self._last.get(conv_id, 0.0) + self.cooldown_s

    def mark_noop(self, conv_id: str, now: float = None) -> None:
        self._last[conv_id] = time.time() if now is None else now


# Berichts-Hash-Logik: nur veränderte Berichte werden erneut bewertet.
from hashlib import sha256


def report_hash(bericht: str) -> str:
    return sha256((bericht or "").encode()).hexdigest()