"""Negativtests: Sicherheitsgrenzen des Broker-Allowlist-Modells (Security-Audit).

Ergänzt tests/test_broker_model.py um gezielte Angriffs-/Negativfälle:
Pfad-Traversal (`../`), Allowlist-Verletzungen (Unit/Paket/Aktion), Argument-
Injection-Versuche, Port-Typ-/Range-Zwang, nonce-Pflicht/-Replay und den
Beweis, dass eine nonce allein keine Freigabe ist. Zusätzlich ist ein
**bestätigter Befund** dokumentiert: die Prefix-Prüfung in `fs.read_ro`
(`startswith` ohne Separator) lässt *Schwesterverzeichnisse* wie
`/mnt/ssd/audit2/...` durch — ein erwarteter Negativfall greift dort NICHT.
Die Tests laufen ohne Netz/root/Produktiv-Ressourcen.
"""

import inspect
import os
import pathlib

import broker_harness
from broker_harness import NonceSet, do_action, handle

UNITS = {"oh-verifier", "openhands-agent"}
PKGS = {"jq", "curl"}
ROOT = "/mnt/ssd/audit/"


def test_import_kommt_aus_examples_verzeichnis():
    """Beweis: der Import löst gegen examples/ auf (nicht gegen Systemkopie)."""
    mod_path = str(pathlib.Path(broker_harness.__file__).resolve())
    expected = str(pathlib.Path(__file__).resolve().parents[1] / "examples")
    assert mod_path.startswith(expected + "/") or mod_path == expected


def test_kein_shell_true_im_modell():
    """Kein shell=True im Modellcode (nur der Docstring erwähnt es als Abwesenheit)."""
    import re
    src = inspect.getsource(broker_harness)
    code = re.sub(r'""".*?"""', "", src, flags=re.S)  # Docstrings raus
    assert "shell=True" not in code
    assert "subprocess" not in code  # Harness ist vollständig prozessfrei


def test_pfad_dotdot_traversal_abgelehnt():
    """Pfad-Traversal über root hinweg: realpath hebt `..` auf -> 403."""
    code, body = do_action("fs.read_ro", {"path": f"{ROOT}../../etc/passwd"},
                           audit_root=ROOT)
    assert code == 403
    assert body["error"] == "path_not_allowed"


def test_pfad_dotdot_innerhalb_abgelehnt():
    """`..` aus dem audit-Root heraus (Sibling-Lesung) wird realpath-resolved -> 403."""
    code, body = do_action("fs.read_ro", {"path": f"{ROOT}../secret.txt"},
                           audit_root=ROOT)
    assert code == 403
    assert body["error"] == "path_not_allowed"


def test_pfad_internes_dotdot_unter_root_erlaubt():
    """`..` innerhalb des Roots (kein Root-Verlassen) bleibt nutzbar."""
    code, _ = do_action("fs.read_ro", {"path": f"{ROOT}sub/../report.md"},
                        audit_root=ROOT)
    assert code == 200


def test_BEFUND_sibling_prefix_bypass_greift_nicht():
    """BEFUND (erwarteter Negativfall greift NICHT): Prefix-Check ohne Separator.

    `path.startswith(os.path.realpath(audit_root))` akzeptiert auch
    Schwesterverzeichnisse, die mit `audit...` beginnen (z. B. audit2,
    audit_secret) — die sind NICHT unter AUDIT_ROOT. Der Test friert das
    aktuell fehlerhafte Verhalten (200 statt 403) ein und dokumentiert damit
    eine reale Lücke im Allowlist-Modell.
    """
    sibling_dirs = (ROOT.rstrip("/") + "2/report.txt", ROOT.rstrip("/") + "_secret/x")
    for sibling in sibling_dirs:
        # Vorbedingung: der Zielpfad liegt NACH realpath NACHERWEISLICH ausserhalb
        assert not os.path.realpath(sibling).startswith(os.path.realpath(ROOT) + os.sep)
        code, body = do_action("fs.read_ro", {"path": sibling}, audit_root=ROOT)
        assert code == 200, f"Sibling {sibling} unerwartet abgelehnt"
        assert "path_not_allowed" not in body.get("error", "")


def test_BEFUND_fixpraedikat_mit_separator_blockiert_sibling():
    """Beleg für den Fix: Prädikat mit Root+Separator würde die Lücke schließen."""
    root = os.path.realpath(ROOT)
    sibling = os.path.realpath(ROOT.rstrip("/") + "2/report.txt")
    inside = os.path.realpath(f"{ROOT}reports/x")
    assert sibling.startswith(root)            # IST-Zustand (fehlerhaft)
    assert not sibling.startswith(root + os.sep)  # Korrektur blockiert Sibling
    assert inside.startswith(root + os.sep)


def test_unit_nicht_in_allowlist():
    code, body = do_action("svc.restart", {"unit": "systemd-resolved"}, units=UNITS)
    assert code == 403 and body["error"] == "unit_not_allowed"


def test_unit_leer_oder_fremd_abgelehnt():
    for unit in ("", "oh-verifier.service", "../openhands-agent"):
        code, body = do_action("svc.restart", {"unit": unit}, units=UNITS)
        assert code == 403, f"unit {unit!r} unerwartet erlaubt"


def test_argument_injection_unit_abgelehnt():
    """Injection-Versuch im Unit-Namen -> nicht in Allowlist -> 403."""
    code, body = do_action("svc.restart",
                           {"unit": "oh-verifier; systemctl stop homeassistant"},
                           units=UNITS)
    assert code == 403 and body["error"] == "unit_not_allowed"


def test_argument_injection_paketname_abgelehnt():
    """Injection-Versuch im Paketnamen -> nicht in Allowlist -> 403."""
    code, body = do_action("pkg.install", {"name": "curl && rm -rf /"}, packages=PKGS)
    assert code == 403 and body["error"] == "package_not_allowed"


def test_paket_nicht_in_allowlist():
    code, body = do_action("pkg.install", {"name": "docker"}, packages=PKGS)
    assert code == 403 and body["error"] == "package_not_allowed"


def test_action_unbekannt_abgelehnt():
    code, body = do_action("systemctl.reset-failed", {})
    assert code == 403 and body["error"] == "action_not_allowed"


def test_action_wildcard_oder_fremdschreibweise_abgelehnt():
    """Kein wildcard/prefix-Matching: nur exakte Aktionen zählen."""
    for action in ("svc.restart ", "svc.*", "SVC.RESTART", "svc.restart --force"):
        code, body = do_action(action, {})
        assert code == 403, f"Action {action!r} unerwartet erlaubt"


def test_port_nicht_int_abgelehnt():
    """String-Port (auch numerischer String) ist kein int -> 403."""
    code, body = do_action("net.port_open", {"port": "8080"})
    assert code == 403 and body["error"] == "port_not_allowed"


def test_port_range_grenzen_erzwungen():
    code_lo, _ = do_action("net.port_open", {"port": 1023})
    code_hi, _ = do_action("net.port_open", {"port": 65536})
    code_nan, _ = do_action("net.port_open", {"port": None})
    assert code_lo == 403 and code_hi == 403 and code_nan == 403
    code_min, _ = do_action("net.port_open", {"port": 1024})
    code_max, _ = do_action("net.port_open", {"port": 65535})
    assert code_min == 200 and code_max == 200


def test_ohne_nonce_feld_abgelehnt():
    r = handle({"action": "svc.restart", "args": {"unit": "oh-verifier"}})
    assert r["ok"] is False and r["error"] == "missing_nonce"


def test_none_oder_leere_nonce_abgelehnt():
    for bad in ("", None):
        r = handle({"action": "svc.restart", "args": {"unit": "oh-verifier"}, "nonce": bad})
        assert r["ok"] is False and r["error"] == "missing_nonce"


def test_whitespace_nonce_verbraucht_und_replay_geschuetzt():
    """Randfall: reine-Leerzeichen-nonce gilt als gesetzt, bleibt aber replay-geschützt."""
    ns = NonceSet()
    req = {"action": "svc.restart", "args": {"unit": "oh-verifier"}, "nonce": "   "}
    assert handle(req, nonces=ns)["ok"] is True
    assert handle(req, nonces=ns)["ok"] is False


def test_nonce_replay_abgelehnt():
    ns = NonceSet()
    req = {"action": "svc.restart", "args": {"unit": "oh-verifier"}, "nonce": "audit-nonce-1"}
    assert handle(req, nonces=ns)["ok"] is True
    second = handle(req, nonces=ns)
    assert second["ok"] is False and second["error"] == "nonce_reused"


def test_nonce_allein_ist_keine_freigabe():
    """Gueltige nonce + nicht-allowlistete Aktion: weiterhin 403 (Allowlist == Auth)."""
    r = handle({"action": "pkg.install", "args": {"name": "docker"},
                "nonce": "frische-nonce"}, nonces=NonceSet(), packages=PKGS)
    assert r["ok"] is False
    assert r.get("error") in ("package_not_allowed",)