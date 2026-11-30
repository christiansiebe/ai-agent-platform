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
| Broker-Allowlist + 403 | ja (Code) | am Referenzmodell (Negativtests, aber Prefix-Lücke → Befund unten) |
| nonce-Replay-Schutz (Broker/Verifier) | ja (Code) | am Referenzmodell (Negativtests, Abschnitt 6) |
| Verifier-Verdict-Signatur | ja (Code) | Modell-Harness (tests/) + Negativtests am Referenzmodell |
| Read-only-Zwang | Verhaltensregel + Filter | organisatorisch (Prompt/String), kein Härtungstest |

Siehe auch: docs/decisions/ADR-007 (Sicherheitsgrenzen).

## 6. Negativtests (Security-Audit, 2026-11-30)

Reproduzierbare Negativtests, die belegen, dass die Grenzen greifen — bzw.
explizit benennen, wo ein erwarteter Negativfall **nicht** greift. Alle Tests
laufen ohne Netz/root/Produktiv-Ressourcen und sind Teil von
`python3 tests/runtests.py` (und pytest).

> **Einordnung:** Diese Negativtests prüfen ausschließlich die **isolierten
> Referenzmodelle** (`examples/`). Sie belegen das Modellverhalten der
> Sicherheitsmechanismen, ersetzen **keinen** Angriffstest gegen die produktiven
> Verifier-/Broker-Endpunkte am Referenzsystem — ein solcher Feldtest wurde
> nicht durchgeführt (siehe docs/testing.md, Abschnitt C).

| Datei | Fälle | Was belegt wird |
|---|---|---|
| `tests/test_security_verifier.py` | 14 | HMAC mit falschem Schlüssel, Signatur bindet alle Felder, nonce-Replay (2. Aufruf abgelehnt), Zeitfenster (stale/future/bad_ts + Toleranz), fehlende Pflichtfelder, kein stilles `VERIFIED` ohne Checks |
| `tests/test_security_broker.py` | 21 | Pfad-Traversal `../` (blockiert), Unit/Paket/Aktion nicht in Allowlist → 403, Argument-Injection, Port-Typ/Range, nonce-Pflicht/-Replay, „nonce allein = keine Freigabe", kein `shell=True` im Modell |
| `tests/test_security_koordinator.py` | 8 | Striktes JSON → Fail-Safe, Kanal-Filter case-insensitiv, noop-Cooldown je Chat, Berichts-Hash — als organisatorische Kontrolle |
| `tests/test_security_resource.py` | 6 | Resource-Guard: hard-limit-/RAM-Verweigerung ohne freien Slot |

**Bestätigte Befunde (erwarteter Negativfall greift NICHT):**

1. **Broker-Referenzmodell `fs.read_ro` Prefix-Lücke (Schwesterverzeichnis).**
   Im Modell `examples/broker_harness.py` entfernt
   `os.path.realpath(audit_root)` den abschließenden Separator, sodass
   `path.startswith(root)` auch Pfade *außerhalb* des Roots akzeptiert
   (`/mnt/ssd/audit2/…`, `/mnt/ssd/audit_secret/…`).
   `test_BEFUND_sibling_prefix_bypass_greift_nicht` friert das fehlerhafte
   Modellverhalten ein; `test_BEFUND_fixpraedikat_mit_separator_blockiert_sibling`
   zeigt die Korrektur (`root + os.sep`).
   **Wichtig (Integrator-Verifikation am 2026-11-30):** Der **echte** Broker
   (`/opt/ohbroker/broker.py`) prüft gegen den fest verdrahteten
   `AUDIT_ROOT = "/mnt/ssd/audit/"` **mit** Slash und blockiert damit
   Schwesterverzeichnisse derzeit korrekt — er ist aktuell NICHT von der
   Sibling-Lücke betroffen. Empfohlen wird trotzdem ein defensiver Fix im
   Produktiv-Code (Prädikat `root + os.sep` statt bloßem `startswith`), damit
   die Prüfung nicht von der konfigurierten Schreibweise des Roots abhängt.
   Dieser Eingriff betrifft eine Sicherheitsgrenze → nur mit Freigabe.
2. **Koordinator-Kanal-Filter ist ein reiner Substring-Filter.** Umschreibungen
   wie `chat-gpt` oder `chat gpt` umgehen ihn
   (`test_BEFUND_umschreibung_umgeht_kanal_filter_greift_nicht`). Beleg: Der
   Filter ist organisatorisch (Prompt/String), nicht technisch; die technische
   Grenze ist die Benutzer-/Berechtigungstrennung.
3. **Root-Verweigerung ist nicht im Modell-Harness abgebildet.** Die reale
   Weigerung (Start als `euid==0` → `sys.exit`) existiert nur im
   Produktiv-Code; im Modell ist das nächstliegende Analogon die Ablehnung
   ohne Pflichtfeld/nonce (Verifier `INCOMPLETE`, Broker `missing_nonce`),
   die per Negativtest belegt ist.