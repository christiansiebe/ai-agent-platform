# Technischer Nachweis A: Dispatcher

Quelle (gelesen): `/usr/local/sbin/continuous_dispatcher.py` (509 Zeilen),
Dienst `continuous-dispatcher.service`. Stand der Code-Analyse: 2026-11-30.

## Zweck

Ereignisgesteuerter Dispatcher: **sofort nach einem Agenten-/Koordinator-
Abschluss die nächste ausführbare Aufgabe aus bestehenden Aufgabenquellen
starten** — ohne künstliche Timer-Verzögerung. Integration statt neuer
Aufgabenverwaltung (nutzt `work_watchdog`, Koordinator-Wiederaufnahme,
`commander_watchdog` als unabhängige Rückfallebene).

## Ablauf pro Zyklus (`cycle`)

1. **Status-Erfassung:** `GET /api/conversations/search`; bei Übergang
   `running → finished|paused` wird ein `agent_done`-Event in die persistente
   Queue (SQLite) gelegt.
2. **Vorverarbeitung:** `work_watchdog.verify_phase()` für abgeschlossene Jobs.
3. **Sofortige Zustellung:** bis `DISP_MAX_BATCH` (Default 2) QUEUED-Jobs über
   `work_watchdog.scan_and_plan` sofort starten.
4. **Koordinator-Wiederaufnahme:** wenn offene freigegebene Arbeit existiert,
   Koordinator-Chat wieder anregen (`resume_coordinator`) — begrenzt durch
   `resume_cooldown` (Default 120 s), ein Resume je Zyklus.
5. **Event-Verarbeitung (Kette):** je Event die nächste Aufgabe anstoßen;
   Zähler `attempts` erhöhen; danach ACK.

## Statusübergänge der Event-Queue

```
created(PENDING) ──► PROCESSING ──► DONE (ACK, latency_s)
                        │
                        ▼ (Fehler/Eingriff fehlgeschlagen)
                     FAILED (last_error, retry_before, attempts--)
```
- `attempts` wird beim Fehler **dekrementiert** (kein deplatzierter
  Punktestand; verhindert Endlos-Loop) und `retry_before` auf
  `now + min(RETRY_BACKOFF, MAX_BACKOFF)` gesetzt.
- DONE/FAILED-Einträge über TTL automatisch aufgeräumt (DB wächst nicht).

## Fehlerbehandlung

- Exceptions bei `scan_and_plan` / `verify_phase` werden gefangen und geloggt
  (kein Crash des Zyklus).
- `resume-blocked` wird protokolliert (statt still zu schweigen).
- **Leerlauf-Erkennung:** `idle_with_work=true`, wenn Arbeit existiert, aber
  weder Job gestartet noch Koordinator resumed wurde und er nicht selbst läuft.
  Dieses Signal ist ein **Fehler-Kandidat für die Überwachung**, kein Eingriff.

## Wiederaufnahme nach Unterbrechung

- Engine-Neustart → Queue bleibt in SQLite; `PENDING`/`FAILED`-Events werden
  beim nächsten Zyklus wieder aufgegriffen (persistente Basis).
- Doppel-Startschutz über `resume_cooldown` und das Einmal-Resume-je-Zyklus.

## Kennzeichnung

- Mechanismus: **im Code belegt** (diese Analyse).
- Verhalten im Feld: **beobachtet** (Läufe + Logs; 2026-11-30, mehrere Chats).
- Eigenständiger automatischer Test: Zustandsmodell als Test-Harness
  (`tests/test_dispatcher_state.py`); **reproduzierbar im Repo**.