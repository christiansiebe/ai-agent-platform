# Architekturübersichten (bereinigt)

Diagramme im Textformat, erstellt aus der lesend erfassten Realität
(2026-11-30). Diese Dateien enthalten keine Secrets, keine Logs und keine
Daten aus Chat-Verläufen.

## Komponentenbild

```
                      [Betreiber / Nutzer]
                              |
                          (Chat-UI :8790, nginx /chat/)
                              |
              +---------------+----------------+
              |          agent-server :8000     |
              |  (parallele Agent-Konversationen)|
              +-------+------------------+------+
                      |                  |
        Orchestrierung|                  |Befehle/Aufträge
                      v                  v
        +-------------+-----------+  +---+----------------------+
        | Koordinator (Groq)       |  | continuous-dispatcher    |
        | production-keeper        |  | work_watchdog/verifier   |
        | oh-scheduler (SHADOW)    |  | commander_watchdog       |
        | health-watch / guards    |  | dev_mandate/backlog      |
        +-------------+-----------+  +---+----------------------+
                      |
                      v
        +-------------+-----------------+
        | LLM-Infra: groq-shim, keydrop,|  Ressourcen: agent-parallel-guard
        | keybroker, Groq/DeepSeek APIs |  RAM/PSI -> /run/agent-run-limit
        +-------------------------------+
```

## Datenfluss (vereinfacht)

1. Agent beendet Runde → `agent_final_response`.
2. Groq-Koordinator bewertet → bei sinnvollem nächsten **read-only** Schritt:
   Post an denselben Chat (`run=true`).
3. Dispatcher startet die nächste QUEUED-Aufgabe (sofort).
4. Production Keeper ergänzt, wenn sonst nichts läuft (min. 1 produktiv).
5. Verifier/Zustellung akzeptiert Ergebnisse nur mit echtem Nachweis.
6. Health-Watch startet ausgefallene Dienste in ≤2 min selbst neu.

## Dateien in diesem Ordner

- `architecture/README.md` — diese Übersicht
- (optional) weitere strukturierte Übersichten können ergänzt werden, z.&nbsp;B.
  ASCII-Sequenzdiagramme pro Datenfluss — Stand 2026-11-30 noch nicht vorhanden.