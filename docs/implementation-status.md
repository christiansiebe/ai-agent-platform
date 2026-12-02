# Implementierungs-Reifegrad (Arbeitspaket D)

Stand: 2026-11-30. Diese Übersicht trennt **konsequent**, was am Referenzsystem
produktiv läuft, was als isoliertes Referenzmodell im Repo liegt, was nur
dokumentiert bzw. geplant ist und was (noch) nicht verifiziert ist.

Wichtige Einordnung vorab: Dieses Repository enthält **keinen Produktivcode**.
Es ist die Portfolio-/Betriebsdokumentation eines realen
KI-Agenten-Orchestrierungssystems (dedizierter Server) **plus** isolierte
Referenzmodelle seiner Sicherheits- und Vertragsgrenzen (Ordner `examples/`).
Der Produktivcode lebt auf dem Referenzsystem; seine Existenz wird in
`docs/technical-evidence/` und `docs/evidence-index.md` belegt.

## Status-Kategorien

| Kategorie | Bedeutung | Beleg |
|---|---|---|
| 1 · Produktiv | Läuft real am Referenzsystem; Code **dort**, nicht im Repo | systemd + Dateipfad |
| 2 · Referenzmodell | Isolierte Nachbildung im Repo (`examples/`), getestet | `tests/test_*.py` |
| 3 · Dokumentiert | Repo beschreibt sie; kein Code (im Repo) vorhanden | docs/… |
| 4 · Geplant | Auf der Roadmap, noch nicht umgesetzt | docs/roadmap.md |
| 5 · Nicht verifiziert | Vorhanden, aber Beleg/Langzeitvalidierung offen | docs/… |

## Matrix

| Komponente | Status | Nachweis (am 2026-11-30 verifiziert) |
|---|---|---|
| Groq-Koordinator (`groq_koordinator.py`) | 1 · Produktiv | `/usr/local/sbin/` + `groq-koordinator.timer` active; Vertrags-Harness als 2 |
| Continuous-Dispatcher (`continuous_dispatcher.py`) | 1 · Produktiv | `/usr/local/sbin/` + `continuous-dispatcher.service` active |
| Production Keeper (`produktionserhalt_daemon.py`) | 1 · Produktiv | `/usr/local/sbin/` + Daemon (nach 15:00 korrekt inactive) |
| Scheduler (SHADOW, `oh_scheduler.py`) | 1· Produktiv (SHADOW) | `/usr/local/sbin/`; passiv beobachtend |
| System-Health-Watch (`system_health_watch.py`) | 1 · Produktiv | `/usr/local/sbin/` + Timer active |
| Koordinator-Guard (`groq_koordinator_guard.sh`) | 1 · Produktiv | `/usr/local/sbin/` + Timer active |
| Watchdogs (`work_watchdog.py`, `commander_watchdog.py`) | 1 · Produktiv | `/usr/local/sbin/` |
| Goal-Engine / Backlog (`dev_mandate.py`, `backlog_manager.py`) | 1 · Produktiv | `/usr/local/sbin/` |
| LLM-Shim / Keydrop (`groq_shim.py`, `keydrop.py`) | 1 · Produktiv | `/usr/local/sbin/` + Dienste active |
| Dashboard (`oh_dashboard.py`) | 1 · Produktiv | `/usr/local/sbin/` + Dienst active |
| Verifier (`/opt/ohverifier/verifier.py`) | 1 · Produktiv **und** 2 | eigener User `ohverify`, HMAC; Referenzmodell `examples/verifier_harness.py` |
| Broker (`/opt/ohbroker/broker.py`) | 1 · Produktiv **und** 2 | eigener User `ohbroker`, Allowlist; Referenzmodell `examples/broker_harness.py` |
| Ressourcen-Guard (`guard.py`) | 5 · Nicht verifiziert | rekonstruiert; Langzeit-Beleg über mehrere Tage offen (roadmap) |
| Koordinator-Vertrag (JSON, Filter, Cooldown) | 2 · Referenzmodell | `examples/koordinator_contract.py` → `tests/test_koordinator_contract.py` |
| Dispatcher-State-Modell | 2 · Referenzmodell | `examples/dispatcher_state.py` → `tests/test_dispatcher_state.py` |
| Ressourcen-Modell | 2 · Referenzmodell | `examples/resource_model.py` → `tests/test_resource_model.py` |
| Security-Negativtest-Suite | 2 · Referenzmodell | 49 Fälle in `tests/test_security_*.py` gegen die `examples/`-Harnesses (Commit `c6aca64`); Produktiv-Angriffstest offen (siehe testing.md Punkt C) |
| `net.port_open` im Broker | 5 · Experimentell | Dry-Run, deklariert; Roadmap: echte Implementierung oder Entfernen |
| Externe Alarmierung der Watchdogs | 4 · Geplant | roadmap.md (kurzfristig) |
| Umgehungs-/Härtungstests (Umgebung gesamt) | teils 2/5 | Referenzmodell-Anteil erledigt (49 Negativtests); Angriffstest gegen produktive Komponenten offen (roadmap.md) |

## Regeln für diese Datei

- Keine Zeile vorauseilend auf 1 setzen. Genau dann auf „1 · Produktiv“, wenn
  Datei + aktiver Dienst am Referenzsystem **nachgewiesen**.
- Neue Komponenten eintragen; keine Platzhalter.
- Änderungen an dieser Matrix sind Bestandteil der Integrationsprüfung.