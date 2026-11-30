# Sicherheitsmodell

Dieses Dokument beschreibt die **tatsächlich implementierten** Sicherheitsgrenzen
der Plattform und trennt belegte Mechanismen von **bekannten Grenzen**.
Jede Grenze ist mit ihrer Belegquelle versehen. **Nichts hier ist eine
Sicherheitszusage** — der Feld-Nachweis für Angriffs-/Umgehungsszenarien steht
aus (docs/testing.md, docs/reliability.md).

## 1. Benutzer- und Prozess-Trennung (belegt)

| Komponente | Beleg | Trennung |
|---|---|---|
| `oh-verifier` | `/opt/ohverifier/verifier.py` | läuft als **User `ohverify`**, Weigerung als root (`sys.exit` bei euid 0), Key `/etc/ohverifier/verify.key` 0600, Socket `/run/ohverifier/verify.sock` unter eigenem `/run`-Name |
| `oh-broker` | `/opt/ohbroker/broker.py` | läuft als **User `ohbroker`**, Weigerung als root; Socket `/run/ohbroker/broker.sock` chmod 0660 |
| Agent-Chats | agent-server | unprivilegierter Dienst; privilegierte Aktionen nur über den Broker |

Damit kann ein entgleister Agent die Verifier-/Broker-Instanz weder lesen noch
deren Schlüssel einsehen. **Belegt durch Lese/Permissions-Analyse der
Skript-Dateien und systemd-Units (2026-11-30).**

## 2. Berechtigungsbroker (Allowlist) — belegt, mit bekannter Lücke

`broker.py` implementiert eine **geschlossene Allowlist**:

- `svc.restart` → nur Units aus `UNITS = {agent-ui, openhands-agent, oh-verifier, oh-reaper}`
- `pkg.install` → nur `PACKAGES = {jq, curl, git, python3-venv}`
- `fs.read_ro` → nur Pfade unter `AUDIT_ROOT = /mnt/ssd/audit/` (nach `realpath`)
- `net.port_open` → Port-Range 1024–65535, aber **Dry-Run** („Regel nicht
  angewandt“) → **experimentell, keine echte Wirkung**
- alles andere → `403 action_not_allowed`

Zusätzlich: **kein `shell=True`**, keine freien Befehle; nonce-Pflicht mit
Replay-Schutz (`/var/lib/ohbroker/nonces`); jede Anfrage wird protokolliert
(`/var/lib/ohbroker/actions.jsonl`).

**Bekannte Lücke (nicht verifiziert):** Es wurde **kein systematischer
Umgehungs-Test** gegen die Allowlist durchgeführt (z.&nbsp;B. Pfad-Traversal in
`fs.read_ro`, Argument-Injection durch nicht-schalenfreie Aufrufformen,
Race-Conditions auf nonce). Bis dahin ist der Broker eine **Kontroll-, keine
garantierte Sicherheitsgrenze**.

## 3. Verifier-Signatur (belegt)

- Verdict-Format: `{verdict, subject, nonce, ts, checks, sig}`
- `sig = HMAC-SHA256(key, "subject|verdict|nonce|ts")`
- Schutzmaßnahmen im Code: nonce-Replay-Schutz, Zeitfenster (stale/future_ts),
  `INCOMPLETE` bei fehlenden Feldern, `NOT_TESTED` ohne Checks.
- Verdicts: `VERIFIED | VERIFICATION_FAILED | INCOMPLETE | NOT_TESTED`.

Der Verifier prüft Checks durch **echte Kommando-Ausführung** (Argument-Liste,
timeout 120 s) gegen erwartete Exit-Codes. → docs/verification.md,
docs/technical-evidence/verifier.md

## 4. Read-only-Zwang — mehrere Ebenen, **nicht** nur Prompt

- LLM-System-Prompt ist eine **Verhaltensregel, keine technische Grenze**.
- Ebenen: (a) Koordinator-Auftragsvertrag (Verhaltensregel),
  (b) Ausführungs-Filter im `groq_koordinator.py` (belegt: ChatGPT-Kanal-Verweis
  wird nicht gepostet), (c) Betriebstrennung (unprivilegierte Agenten + Broker).
- **Offen:** Prompt-Injection-/Befehl-Entgleisung für OTA/Heizung/HA-Schreiben
  ist nicht durchgetestet; reale Grenze heute = Berechtigungs-/Benutzertrennung.

## 5. Zusammenfassung

| Grenze | Belegt? | Verifiziert durch Tests? |
|---|---|---|
| Benutzer-/Prozesstrennung Verifier/Broker | ja (Lese-/Permissions-Analyse) | teils (Mechanik im Code), Feld-Test offen |
| Broker-Allowlist + 403 | ja (Code) | nein (Umgehung nicht getestet) |
| nonce-Replay-Schutz (Broker/Verifier) | ja (Code) | nein (kein eigener Angriffstest) |
| Verifier-Verdict-Signatur | ja (Code) | harness-Test (tests/) |
| Read-only-Zwang | Verhaltensregel + Filter | beobachtetes Laufzeitverhalten, kein Härtungstest |

Siehe auch: docs/decisions/ADR-007 (Sicherheitsgrenzen).