# Nachweise — konkrete Befehle, Pfade, Messergebnisse

Diese Liste dokumentiert die **tatsächlich durchgeführten** Prüfschritte zur
Erfassung am **2026-11-30** (sowie belegte Beobachtungen aus dem Betrieb).
Es werden keine Secrets, Log-Dumps oder DB-Inhalte aufgenommen — nur Belege.

## 1. Dienste-Status (systemd)

Kommando: `systemctl is-active <unit>` bzw. `systemctl list-units`

Beobachtet (20:12):
```
continuous-dispatcher.service          active
groq-koordinator.timer                 active
system-health-watch.timer              active
groq-koordinator-guard.timer           active
oh-broker / oh-channel / oh-verifier   active
oh-reaper / oh-dashboard               active
groq-shim / groqdrop                   active
agent-parallel-guard / board-guard / eff-control   active
openhands-agent / agent-ui             active
produktionserhalt-daemon               inactive   (nach 15:00 korrekt)
```

## 2. Netzwerk-/Port-Nachweis

Kommando: `ss -tlnp`

```
:8123   Home Assistant (Nachbarsystem)
:8000   agent-server (Loopback)
:8790   Chat-UI (Loopback)
:1883   Mosquitto (Loopback)
:12099  openhands-keybroker (Loopback)
:8899   groq-shim (Loopback)
:53     AdGuard Home (Nachbarsystem)
```

## 3. Run-Slot-Limit / Ressourcen

Kommando: `cat /run/agent-run-limit.current`

```
limit=14 in_use=1 psi=0.0 avail=1293 dyn_max=14
```

Kommando: `free -m` → 3,7&nbsp;GB RAM; zu Erfassungszeit mehrere hundert MB frei.

## 4. Health-Watch-Eingriff (Selbstheilung)

In dieser Erfassung durchgeführt:
```
systemctl stop groq-koordinator-guard.timer     → inactive
python3 /usr/local/sbin/system_health_watch.py  → [ALARM] ... INACTIVE -> restart
systemctl is-active groq-koordinator-guard.timer → active
```
Log: `/mnt/ssd/coordinator/system_health.log` (14:08:10).

## 5. Production Keeper / Parallelität

Beobachtet (13:49–14:01):
```
produktionserhalt_daemon: Wartungsrunde gepostet ok=True  (Chat läuft)
API-Search: produktiv running 2 → 4 (nach Daemon-Restart, ~40 s)
```
Übergang ohne Dauerlücke (Ziel-Poll 10 s), Log:
`/mnt/ssd/coordinator/produktionserhalt.log`.

## 6. Koordinator (Groq)

Belegte Läufe im Log (`/mnt/ssd/coordinator/groq_koordinator.log`):
- Abschluss-Berichte → `kein Folgeauftrag (hat_befehl=false)` — nicht erneut beauftragt.
- Konkreter nächster Schritt → `gepostet ok=True: [Vom Groq-Koordinator] …`.
- ChatGPT-Kanal-Verweis → `Befehl verweist auf ChatGPT-Kanal - nicht gepostet`.

## 7. UI-Markierung

`/root/agent-ui/ui.html`: Bestimmt Koordinator-Nachrichten (Präfix
`[Vom Groq-Koordinator]`/`[Produktionsbetrieb]`) und rendert sie als
„🤖 Groq-Koord“ mit eigener Farbklasse. Syntaxcheck:
```
node … script-Bloecke ok: 1 fehler: 0
```

## 8. Wichtige Dateipfade (für Reproduktion, ohne Inhalte)

| Komponente | Pfad |
|---|---|
| Koordinator | `/usr/local/sbin/groq_koordinator.py` |
| Dispatcher | `/usr/local/sbin/continuous_dispatcher.py` |
| Production Keeper | `/usr/local/sbin/produktionserhalt_daemon.py` |
| Health-Watch | `/usr/local/sbin/system_health_watch.py` |
| Scheduler (SHADOW) | `/usr/local/sbin/oh_scheduler.py` |
| Dashboard | `/usr/local/sbin/oh_dashboard.py` |
| Verifier | `/opt/ohverifier/verifier.py` |
| Broker | `/opt/ohbroker/broker.py` |
| Ressourcen-Guard | `/mnt/ssd/agent-parallel-bench/guard/guard.py` |
| LLM-Shim | `/usr/local/sbin/groq_shim.py` |
| Keydrop | `/usr/local/sbin/keydrop.py` |
| Zustellung/Verify | `/usr/local/sbin/work_watchdog.py`, `commander_watchdog.py` |
| Goal-Engine/Backlog | `dev_mandate.py`, `backlog_manager.py` (Konfig unter `/mnt/ssd/coordinator/`) |

## 9. Reproduzierbare Nachweise (in diesem Repository)

Die folgenden Nachweise sind **im Repo jederzeit reproduzierbar** (kein Zugriff
auf das Originalsystem nötig) und werden in CI ausgeführt:

| Prüfung | Befehl | Ergebnis (2026-11-30) |
|---|---|---|
| Test-Suite (Referenzmodelle + Security-Negativtests) | `python3 tests/runtests.py` | 85/85 ok |
| Markdown-Verweise | `python3 tests/linkcheck.py` | OK (alle relativen Links vorhanden) |
| Secret-/Datenschutz-Scan | `python3 tests/secretscan.py` | OK (keine Funde) |
| Mermaid-Syntax | CI-Job `mermaid` | siehe GitHub-Actions |

Isolierte Schnittstellen-Repräsentationen: `examples/` (Verdict-/Broker-/
Koordinator-Vertrag, Dispatcher-State, Ressourcen-Logik).
Technische Detailnachweise A–F: `docs/technical-evidence/`.

## Hinweis zur Reproduzierbarkeit

Die Messwerte sind Momentaufnahmen. Zeitstempel beziehen sich auf den
Erfassungstag 2026-11-30; Logs rotieren und ältere Einträge können fehlen.