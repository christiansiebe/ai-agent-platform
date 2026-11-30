# Technischer Nachweis D: Berechtigungsbroker

Quelle (gelesen): `/opt/ohbroker/broker.py` (124 Zeilen), Dienst
`oh-broker.service`. Stand der Code-Analyse: 2026-11-30.

## Allowlist

Fest im Code definiert (keine konfigurierbaren, agentenänderbaren Listen):

| Aktion | Erlaubt | Abgelehnt (403) |
|---|---|---|
| `svc.restart` | nur `UNITS = {agent-ui, openhands-agent, oh-verifier, oh-reaper}` | `unit_not_allowed` |
| `pkg.install` | nur `PACKAGES = {jq, curl, git, python3-venv}` | `package_not_allowed` |
| `fs.read_ro` | nur Pfade unter `AUDIT_ROOT = /mnt/ssd/audit/` (nach `realpath`) | `path_not_allowed` |
| `net.port_open` | Port 1024–65535 (int) | `port_not_allowed` — **aber Dry-Run** („Regel nicht angewandt“) |
| sonst | — | `action_not_allowed` |

## Berechtigungsprüfung

- Nachrichten über Unix-Socket `/run/ohbroker/broker.sock` (0660), JSON mit
  `action`, `args`, `nonce`.
- **nonce-Pflicht** + Replay-Schutz (Marker-Dateien in `/var/lib/ohbroker/nonces`):
  `nonce_reused` schlägt fehl.
- **Kein `shell=True`**, keine freien Befehle; Aktionen nutzen argument-listige
  `subprocess.run` mit festen binary-Pfaden und Timeouts.

## Ablehnung nicht erlaubter Aktionen

- Alle Allowlist-Verletzungen → `403` mit differenziertem `error`; jede Anfrage
  wird in `/var/lib/ohbroker/actions.jsonl` protokolliert (auch 403s).

## Schutz gegen Umgehung (belegt / offen)

- Belegt: `shell=True` fehlt; nonce-Replay; realpath-Prefix-Prüfung für
  `fs.read_ro`; Start als root verweigert.
- **Offen (nicht verifiziert):** kein systematischer Umgehungstest
  (Pfad-Traversal, Argument-Injection, nonce-Race, Socket-Berechtigungen durch
  andere lokale Nutzer). → docs/testing.md, docs/reliability.md,
  docs/security-model.md.
- `net.port_open` ist **funktional wirkungslos** (Dry-Run) → experimentell.

## Kennzeichnung

- Mechanik: **im Code belegt** (2026-11-30).
- Reproduzierbar: `tests/test_broker_model.py`, `examples/broker_harness.py`
  (isolierte Allowlist-Repräsentation).
- Effektive Sicherheitswirkung: **teilweise** (siehe offene Punkte).