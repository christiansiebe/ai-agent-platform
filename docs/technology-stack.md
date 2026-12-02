# Technologien und Abhängigkeiten

## Kern

| Technologie | Rolle | Status |
|---|---|---|
| Python 3 (ARM-Architektur) | gesamte Orchestrierung, Agents, Werkzeuge | produktiv |
| systemd (Units, Timer) | Dienst-/Timer-Steuerung, Watchdogs | produktiv |
| OpenHands agent-server | Agent-Runtime (parallele Konversationen, Port 8000) | produktiv |
| OpenHands SDK | Conversations-/Events-API (REST/WebSocket) | produktiv |
| SQLite | Zustands-DBs (dispatcher, coordinator, commander, scheduler) | produktiv |
| nginx | Reverse-Proxy für Chat-UI, Dashboard, Keydrop | produktiv |
| Groq-API | Befehls-KI / Kommandant (strukturierte JSON-Antworten) | produktiv |
| DeepSeek (managed, via Proxy) | Agenten-Arbeitsmodell der laufenden Chats | produktiv |

## Orchestrierung / Betrieb

- `groq-koordinator` (Timer, Skript) — Koordination/Befehls-Erkennung
- `continuous-dispatcher` — ereignisgesteuerte Folgearbeit
- `produktionserhalt-daemon` — Production Keeper
- `oh-scheduler` — SHADOW-Erfassung (experimentell)
- `oh-verifier`, `oh-broker`, `oh-channel`, `oh-reaper`, `oh-dashboard`
- `system-health-watch`, `groq-koordinator-guard`, `board-guard`, `eff-control`
- `work_watchdog` / `commander_watchdog` — Zustellung/Verifikation & Rückfallebene
- `dev_mandate` / `backlog_manager` — Goal-Engine & Projektsteuerung

## LLM-Infrastruktur (lokal)

- `groq-shim` (Port 8899) — lokaler OpenAI-kompatibler Endpoint → Groq; entfernt
  inkompatible Parameter (`prompt_cache_key`) und umgeht den Cloudflare-TLS-Block
  (curl statt urllib-Fingerprint). **produktiv**
- `keydrop` — LAN-Ablagepunkt für einen LLM-Key (nur loopback + Allowlist,
  staged, nicht automatisch aktiviert). **produktiv**
- `openhands-keybroker` (Port 12099) — stellt LLM-Schlüssel für die Runtime bereit. **produktiv**

## Nachbarsysteme (gleicher Host, getrennte Plattform)

Home Assistant (Container), Mosquitto (MQTT), AdGuard Home (DNS),
Docker/containerd, xpra. Diese sind **nicht** Teil der Agentenplattform —
sie treten nur als Ziel von read-only Analysen auf (Sensoren lesen etc.).

## Speicher

- Micro-SD `/` (System) + SSD `/mnt/ssd` (ext4; Arbeitsdaten, DBs, Koordination,
  Backups). Die Koordinations- und Systemdaten liegen unter `/mnt/ssd/coordinator/`.

## Abhängigkeits-Hinweis

Keine kostenpflichtigen Dienste oder neuen Konten wurden für diese Doku angelegt;
alle aufgeführten Dienste existierten bereits im Betrieb (Stand 2026-11-30).