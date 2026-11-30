# ADR-0004: Unabhängige Verifikation

- **Status:** Akzeptiert
- **Datum:** laufender Betrieb; Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten

## Kontext

Ergebnisse sollen erst dann als „zugestellt“ gelten, wenn ein **tatsächlicher
Nachweis** vorliegt. Eine Prüfung durch den ausführenden Agenten selbst wäre
nicht glaubwürdig. Es braucht eine Instanz, die technisch vom Agenten getrennt ist.

## Entscheidung

**Eigenständiger Verifier-Prozess** (`oh-verifier`):

- läuft als eigener Benutzer `ohverify` (verweigert Start als root),
- mit eigenem Schlüssel `/etc/ohverifier/verify.key` (0600) und eigenem
  Unix-Socket `/run/ohverifier/verify.sock`,
- liefert HMAC-SHA256-signierte Verdicts
  (`VERIFIED | VERIFICATION_FAILED | INCOMPLETE | NOT_TESTED`),
- prüft Checks durch echte Ausführung (Argument-Liste, timeouts) gegen
  erwartete Exit-Codes,
- durchsetzt nonce-Replay-Schutz und Zeitfenster.

## Konsequenzen

- **Vorteil:** Beweiskraft; Signatur macht Verdicts nachprüfbar/änderungsfest.
- **Nachteil:** Schlüssel-Management und Berechtigungs-Disziplin erforderlich;
  Komponente ist Nicht-Null-Betrieb (Service).
- **Beleg:** Mechanik lesend erfasst (2026-11-30); eigener Test-Harness in
  `tests/test_verifier_model.py`, Feld-Einsatz noch nicht durch Angriffstest
  verifiziert (docs/testing.md).

## Beziehung

Stützt die Zustell-Regel in `work_watchdog` („erst nach echtem Nachweis
zugestellt“).