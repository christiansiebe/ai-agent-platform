"""Tests für das Broker-Allowlist-Modell (isoliert repräsentativ)."""

from broker_harness import NonceSet, do_action, handle

UNITS = {"oh-verifier", "openhands-agent"}
PKGS = {"jq", "curl"}
ROOT = "/mnt/ssd/audit/"


def test_restart_unit_erlaubt():
    code, body = do_action("svc.restart", {"unit": "openhands-agent"}, units=UNITS,
                           returncode_stub={"exit": 0})
    assert code == 200


def test_restart_unit_abgelehnt():
    code, body = do_action("svc.restart", {"unit": "systemd-resolved"}, units=UNITS)
    assert code == 403 and body["error"] == "unit_not_allowed"


def test_pkg_abgelehnt():
    code, body = do_action("pkg.install", {"name": "docker"}, packages=PKGS)
    assert code == 403 and body["error"] == "package_not_allowed"


def test_fs_read_ro_innerhalb_erlaubt():
    code, body = do_action("fs.read_ro", {"path": f"{ROOT}report.md"}, audit_root=ROOT)
    assert code == 200


def test_fs_read_ro_ausserhalb_abgelehnt():
    code, body = do_action("fs.read_ro", {"path": "/etc/passwd"}, audit_root=ROOT)
    assert code == 403 and body["error"] == "path_not_allowed"


def test_port_ungueltig():
    code, body = do_action("net.port_open", {"port": 80})
    assert code == 403 and body["error"] == "port_not_allowed"


def test_port_valid_dry_run():
    code, body = do_action("net.port_open", {"port": 8080})
    assert code == 200 and "dry-run" in body["note"]


def test_action_unknown():
    code, body = do_action("rm_rf", {})
    assert code == 403 and body["error"] == "action_not_allowed"


def test_missing_nonce():
    r = handle({"action": "svc.restart", "args": {"unit": "oh-verifier"}, "nonce": ""})
    assert r["ok"] is False and r["error"] == "missing_nonce"


def test_nonce_replay():
    ns = NonceSet()
    req = {"action": "svc.restart", "args": {"unit": "oh-verifier"}, "nonce": "abc123"}
    r1 = handle(req, nonces=ns)   # DEFAULT_UNITS enthält oh-verifier
    r2 = handle(req, nonces=ns)
    assert r1["ok"] is True
    assert r2["ok"] is False and r2["error"] == "nonce_reused"