# Technischer Nachweis E: Ressourcensteuerung

Quellen (gelesen):
- `/mnt/ssd/agent-parallel-bench/guard/guard.py` (195 Zeilen) — Ressourcen-Guard
  (rekonstruiert 2026-11-30)
- `/usr/local/sbin/produktionserhalt_daemon.py` (279 Zeilen) — Production Keeper
Stand der Code-Analyse: 2026-11-30.

## RAM- und PSI-Messung (belegt)

- RAM: `/proc/meminfo` → `MemAvailable` (verfügbar, nicht nur frei).
- PSI: `/proc/pressure/memory` und `/proc/pressure/cpu` (some) mit Schwellen.

## Dynamische Parallelitätsgrenzen (belegt)

Der Guard bildet aus Messwerten einen Zustand und eine Quote:

```
normal → warning (avail < 500 MB) → critical (avail < 350 MB)
hard-limit erreicht, wenn running >= HARD_LIMIT oder avail < MIN_AVAIL_MB
psi_mem_some > 75 → weitere Drosselung
```

Ausgabe:
- `state.json`
- `/run/agent-run-limit.current` im `k=v`-Format
  (`limit=14 in_use=1 auto_quota=… psi=0.0 avail=…`) — parsen durch
  `oh_coordinator.run_limit_state()`.

## Slot-Vergabe und Freigabe (`acquire`)

- `guardctl.py acquire` → Exit 0/Nachricht, wenn ein Slot frei gegeben wird.
- Verweigert (Exit-Fehler) bei `hard-limit erreicht (running/N)` oder
  `RAM zu knapp (avail …MB < …MB)`.
- Freigabe erfolgt implizit über das periodische Messen/Neuschreiben der
  Grenze (die laufende Anzahl entscheidet bei nächstem acquire).

## Produktion Keeper (Verhalten bei Ressourcenknappheit)

- Poll ~10 s; `MAX_PARALLEL` (Standard 4); schrittweise Starts
  (`MAX_STARTS_PRO_RUNDE`); je Chat mind. `MIN_PAUSE_S` Abstand; nur innerhalb
  des aktiven Zeitfensters („bis 15:00“).
- Eigene Kontroll-Chat-ID (`SELF`) wird aus der Produktiv-Zählung ausgeschlossen.
- Ziel: Trotz Knappheit **mindestens ein** produktiver Chat läuft.

## Verhalten bei Knappheit (Übersicht)

1. Guard senkt die erlaubte Parallelität (abhängig von RAM/PSI).
2. `acquire` lehnt weitere Starts ab → neue Chats warten.
3. Production Keeper hält das Minimum aufrecht, sofern Ressourcen es erlauben.

## Kennzeichnung

- Mess-Mechanik: im Code belegt.
- Feldverhalten: beobachtet (`/run/agent-run-limit.current`, Daemon-Log
  2→4 Chats; RAM frei mehrere hundert MB, kein OOM im beobachteten Fenster).
- **Offen:** Langzeitvalidierung der rekonstruierten Guard-Logik über mehrere
  Tage (docs/reliability.md, roadmap.md).
- Reproduzierbar: `tests/test_resources_model.py` (isolierte Modell-Logik).