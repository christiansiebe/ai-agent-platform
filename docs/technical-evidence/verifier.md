# Technischer Nachweis C: Verifier

Quelle (gelesen): `/opt/ohverifier/verifier.py` (129 Zeilen), Dienst
`oh-verifier.service`. Stand der Code-Analyse: 2026-11-30.

## Unabhängige Prüfung (belegte Trennung)

- läuft als eigener Benutzer **`ohverify`** und beendet sich, wenn euid=0
  (Root-Ausführung verweigert).
- eigener Schlüssel `/etc/ohverifier/verify.key` (0600), eigener Unix-Socket
  `/run/ohverifier/verify.sock`; Agent kann weder Prozess (0750) noch Schlüssel
  lesen.

## Verdict-Format

```
{ "verdict": "VERIFIED" | "VERIFICATION_FAILED" | "INCOMPLETE" | "NOT_TESTED",
  "subject": "...", "nonce": "...", "ts": "...",
  "checks": [ {"id":..., "exit":..., "expect":..., "out":...} ],
  "sig": "<hmac-sha256 hex>" }
```

- **Signatur:** `HMAC-SHA256(Key, "subject|verdict|nonce|ts")`.
- **Ledger:** jede Anfrage wird in eine JSONL-Datei geschrieben (Nachvollziehbarkeit).

## Prüfpfad (`verify`)

1. Pflichtfelder `subject`, `nonce`, `ts` fehlen → `INCOMPLETE (missing_fields)`.
2. `nonce` bereits gesehen → `INCOMPLETE (nonce_reused)` (Replay-Schutz).
3. Zeitfenster: `ts` zu alt (`MAX_AGE`) → `INCOMPLETE (stale)`; `ts` in der
   Zukunft (>60 s) → `INCOMPLETE (future_ts)`; unparsbar → `INCOMPLETE (bad_ts)`.
4. **keine Checks** → `NOT_TESTED (no_checks)`.
5. Checks werden als **echte Kommandos** ausgeführt (Argument-Liste, timeout
   120 s) und ihr Exit-Code mit dem erwarteten (default 0) verglichen.
6. Alle ok → `VERIFIED`; sonst `VERIFICATION_FAILED`.

## Verhalten bei ungültigen Ergebnissen

- `VERIFICATION_FAILED` wird ausgeliefert (signiert) — kein Stillschweigen.
- Schlecht geformte Requests laufen in `INCOMPLETE`-Antworten, nie in einen Crash.
- `run_check` liefert bei `bad_cmd`/Exception `exit=None` + Fehlertext, sodass
  `all(exit==expect)` auf false läuft → kein fälschliches PASS.

## Verhinderung unberechtigter Zustellung

- Zustell-/Verifikations-Pfad (`work_watchdog`) behandelt Ergebnisse erst nach
  bestätigtem Verdict als zugestellt; der Verifier selbst gibt keine
  „Zustell“-Freigabe, sondern nur das signierte Prüfergebnis.

## Kennzeichnung

- Mechanik: **im Code belegt** (Lese-/Permissions-Analyse 2026-11-30).
- Reproduzierbar im Repo: `tests/test_verifier_model.py` (isolierte
  Repräsentation der HMAC-/Validierungslogik), `examples/verifier_harness.py`.
- **Offen:** kein eigener Angriffs-/Umgehungstest (docs/testing.md).