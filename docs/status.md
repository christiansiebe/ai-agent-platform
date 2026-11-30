# Aktueller Entwicklungsstand

Erfassung: **2026-11-30** (lesend). „Produktiv“ = aktiver Dienst/Timer im Betrieb
und beobachtet aktiv. „Getestet“ = mit konkretem Ergebnis verifiziert (siehe
evidence-index.md / verification.md).

## Produktiv (laufende Dienste/Timer)

- `openhands-agent.service` (agent-server :8000) — active
- `agent-ui.service` (Chat-UI :8790) + nginx — active
- `continuous-dispatcher.service` — active
- `groq-koordinator.timer` — active
- `system-health-watch.timer` (2 min) — active
- `groq-koordinator-guard.timer` (5 min) — active
- `oh-broker`, `oh-channel`, `oh-verifier`, `oh-reaper`, `oh-dashboard` — active
- `groq-shim.service` (:8899), `keydrop` — active
- `agent-parallel-guard.service`, `board-guard.service`, `eff-control.service`,
  `oh-backend-guard.service` — active
- `produktionserhalt-daemon` — aktiv im Zeitfenster („bis 15:00“), zur
  Erfassungszeit (20:12) korrekt beendet (inactive).

## Getestet (belegte Ergebnisse in dieser Erfassung)

- Koordinator-Befehls-Erkennung (hat_befehl true/false) korrekt.
- Health-Watch-Eingriff: gestoppter Timer → ALARM → restart → active.
- Parallel-Hochfahren 2 → 4 produktive Chats.
- Production-Keeper-Übergang ohne Dauerlücke.
- UI-Markierung von Groq-Posts (JS-Syntax geprüft).

## Experimentell / Beobachtung

- `oh-scheduler` — **SHADOW-Modus**: erfasst Start/Ende-Ereignisse, steuert
  noch nichts. Bewusst noch nicht aktiv geschaltet.
- `agent-parallel-guard` — Implementierung am 2026-11-30 nach Verlust der
  Originaldateien **rekonstruiert**; Interface passt, Langzeitvalidierung offen.

## Geplant / nicht verifiziert / offen

- Externe **Alarmierung** bei Wächter-Eingriffen (Push an Gerät) — offen.
- Langzeit-Stabilitätsdaten der rekonstruierten Guards über mehrere Tage — offen.
- Details der SHADOW-Scheduler-Auswertung (Nutzung der erfassten Daten zur
  Steuerung) — Planung.
- Vollständige Reverse-Migrations-/Notfall-Dokumentation der Gesamtplattform
  (nur Teilbereiche belegt).

## Nicht enthalten (bewusst)

- Keine Firmware/Projekte aus dem ESP32-Bereich werden hier geführt.
- Keine Chat-Verläufe, keine DB-Dumps, keine Secrets.