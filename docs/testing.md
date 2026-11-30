# Testing

Dieses Dokument trennt drei Testarten konsequent: **(A)** im Repository
reproduzierbar ausführbar, **(B)** beobachtetes Feldverhalten auf dem Originalsystem,
**(C)** nicht durchgeführt (offen).

## A) Reproduzierbar im Repository (auf jedem Standard-Runner)

CI: [.github/workflows/ci.yml](../.github/workflows/ci.yml). Grundsatz: **keine
Abhängigkeit vom Odroid, von privaten APIs oder kostenpflichtigen Diensten.**

- **Markdown & Links:** alle Markdown-Dateien werden geparst; alle relativen
  Links werden auf Existenz geprüft. Zusätzlich findet tests/linkcheck.py
  Backtick-Referenzen, die wie relative Repo-Pfade aussehen, aber nicht
  existieren — damit abweichende Dateinamen zwischen Doku und Repo automatisch
  auffallen, ohne dass dafür ein GitHub-Lauf nötig ist.
- **Secret-Scan:** tests/secretscan.py prüft alle Textdateien auf Token-/Key-/
  Passwort-/Chat-ID-/Privatadress-Muster.
- **Python-Linting/Syntax:** `python -m py_compile` + `ruff` (falls installierbar)
  für `tests/` und `examples/`.
- **Isolierte Unit-Tests** (pytest) — unabhängig vom Originalsystem:
  - `tests/test_verifier_model.py`: isoliertes Modell des Verifier-Verdicts
    (HMAC-Signatur, nonce-/Zeitfenster-/Feld-Validierung) gemäß realem
    Verhalten aus `/opt/ohverifier/verifier.py`.
  - `tests/test_broker_model.py`: isoliertes Allowlist-Modell (403-Fälle,
    Pfad-/Unit-/Paketprüfung) gemäß realem `/opt/ohbroker/broker.py`.
  - `tests/test_koordinator_contract.py`: JSON-Vertrag `{hat_befehl,befehl,ziel}`,
    Kanal-Filter, noop-Cooldown — gemäß realem `groq_koordinator.py`.
  - `tests/test_dispatcher_state.py`: Event-Statusübergänge
    (PENDING→PROCESSING→DONE/FAILED, Backoff) gemäß realem
    `continuous_dispatcher.py`.
  - `tests/test_security_*.py` (verifier/broker/koordinator/resource):
    **Negativtests** gegen die Referenzmodelle (HMAC-Falschschlüssel,
    nonce-Replay, Zeitfenster, Pfad-Traversal, Allowlist-Verletzung, Injection,
    Port-Zwang, hard-limit) — Einzelheiten und bestätigte Befunde in
    docs/security-model.md Abschnitt 6.
- **Mermaid-Syntax:** falls `npx @mermaid-js/mermaid-cli` verfügbar, wird
  `architecture/diagrams/*.mmd` auf Syntax geprüft (Job ist **nicht** hard-fail,
  wenn die CLI nicht installiert werden kann — dokumentiert).

Die Repräsentationen in `examples/` bilden die **tatsächlichen Schnittstellen**
ab (Verdict-/Broker-/Koordinator-Verträge), sind aber **keine Kopien des
Produktivcodes** und enthalten keine Betriebsdetails.

## B) Beobachtetes Feldverhalten (Original-Odroid, nicht im Repo reproduzierbar)

| Prüfpunkt | Beleg |
|---|---|
| Health-Watch-Eingriff (Timer gestoppt → ALARM → restart) | system_health.log, 2026-11-30 14:08; docs/evidence-index.md |
| Koordinator hat_befehl true/false | groq_koordinator.log (Läufe ab 2026-11-25) |
| Kanal-Filter verwirft ChatGPT-Verweis | groq_koordinator.log |
| Production Keeper: 2→4 Chats nach Neustart | produktionserhalt.log, API-Search, 2026-11-30 |
| Parallel-Slot-Limit greift | /run/agent-run-limit.current: limit=14, psi=0.0, avail=… |

## C) Nicht durchgeführt / offen

- Umgehungs-/Härtungstests decken die **Referenzmodelle** ab (siehe A).
  **Nicht abgedeckt:** Angriffstest gegen die **produktiven** Broker-/Verifier-
  Endpunkte oder deren nonce-Speicher auf dem Originalsystem (nur
  Lese-/Code-Analyse; keine destruktiven Tests auf produktiven Systemen).
- **Feld-Langzeitvalidierung** des rekonstruierten Ressourcen-Guards.
- **A/B-/Last-Test** der Koordination; nur Einzelbeobachtungen.

> Keine künstlichen Testergebnisse. In (B) sind nur **tatsächlich erfasste**
> Messungen gelistet; alles andere ist (A) oder (C).