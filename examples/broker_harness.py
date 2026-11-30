"""Isolierte, repräsentative Repräsentation der Broker-Allowlist.

Abbildung der tatsächlich implementierten Logik aus `/opt/ohbroker/broker.py`
(realer Betrieb, 2026-11-30): geschlossene Allowlist, nonce-Pflicht,
kein shell=True.

WICHTIG: Diese Datei ist KEINE Kopie des Produktivcodes. Die Listen sind hier
zur Testbarkeit als Parameter aufgebaut; die realen Listen werden bewusst NICHT
vollständig nachgebaut. Sie repräsentiert die *Art* der Entscheidungslogik.
"""

from __future__ import annotations

import os

# Beispielhafte, nicht-bindende Mengen (realer Betrieb hat eigene Listen;
# sie werden hier nur für die Logik-Repräsentation benutzt).
DEFAULT_UNITS = {"agent-ui", "openhands-agent", "oh-verifier", "oh-reaper"}
DEFAULT_PACKAGES = {"jq", "curl", "git", "python3-venv"}
DEFAULT_AUDIT_ROOT = "/mnt/ssd/audit/"


def do_action(action: str, args: dict, *, units=None, packages=None, audit_root=None,
              returncode_stub: dict | None = None) -> tuple[int, dict]:
    """Nachbau der Broker-Entscheidungslogik (rein, ohne echte Prozesse).

    `returncode_stub`: beim Testen eingespielte virtuelle Ausführungsergebnisse;
    im Realbetrieb liefert subprocess.run den Rückgabecode.
    """
    units = units if units is not None else DEFAULT_UNITS
    packages = packages if packages is not None else DEFAULT_PACKAGES
    audit_root = audit_root if audit_root is not None else DEFAULT_AUDIT_ROOT
    rc_stub = returncode_stub or {}

    if action == "svc.restart":
        unit = str(args.get("unit") or "")
        if unit not in units:
            return 403, {"error": "unit_not_allowed"}
        rc = rc_stub.get("exit", 0)
        return (200 if rc == 0 else 500), {"exit": rc}
    if action == "pkg.install":
        name = str(args.get("name") or "")
        if name not in packages:
            return 403, {"error": "package_not_allowed"}
        rc = rc_stub.get("exit", 0)
        return (200 if rc == 0 else 500), {"exit": rc}
    if action == "fs.read_ro":
        path = os.path.realpath(os.path.abspath(str(args.get("path") or ".")))
        if not path.startswith(os.path.realpath(audit_root)):
            return 403, {"error": "path_not_allowed"}
        return 200, {"output": "(stub: Lesen nur unterhalb AUDIT_ROOT erlaubt)"}
    if action == "net.port_open":
        port = args.get("port")
        if not isinstance(port, int) or not 1024 <= port <= 65535:
            return 403, {"error": "port_not_allowed"}
        # Realstatus: Dry-Run („Regel nicht angewandt") — experimentell.
        return 200, {"note": "dry-run: Regel nicht angewandt", "port": port}
    return 403, {"error": "action_not_allowed"}


class NonceSet:
    """Marker-basierter Replay-Schutz (Pendant zu den realen Marker-Dateien)."""

    def __init__(self):
        self._used = set()

    def consume(self, nonce: str) -> bool:
        if not nonce:
            return False
        if nonce in self._used:
            return False
        self._used.add(nonce)
        return True


def handle(req: dict, *, nonces: NonceSet | None = None, **kw) -> dict:
    """Nachbau der Broker-Anfrage-Verarbeitung inkl. nonce-Pflicht."""
    nonces = nonces or NonceSet()
    action = str(req.get("action") or "")
    args = req.get("args") or {}
    nonce = str(req.get("nonce") or "")
    if not nonce:
        return {"ok": False, "error": "missing_nonce"}
    if not nonces.consume(nonce):
        return {"ok": False, "error": "nonce_reused"}
    code, body = do_action(action, args, **kw)
    out = {"ok": code == 200, "nonce": nonce, **body}
    if code != 200:
        out.setdefault("error", body.get("error", "failed"))
    return out