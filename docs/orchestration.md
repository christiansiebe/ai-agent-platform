# Orchestrierung: Dispatcher, Commander, Goal Engine und Projektsteuerung

## Dispatcher (Continuous-Work-Dispatcher)

`continuous-dispatcher.service` (Skript `/usr/local/sbin/continuous_dispatcher.py`)

Ereignisgesteuerter Dispatcher: **nach einem Agenten-/Koordinator-Abschluss sofort
die nächste ausführbare Aufgabe aus den bestehenden Aufgabenquellen starten** —
ohne künstliche Timer-Verzögerung. Er integriert vorhandene Mechanismen statt
eine neue Aufgabenverwaltung aufzubauen:

- Zustellung/Verifikation über `work_watchdog` (scan_and_plan / verify_phase / deliver)
- Koordinator-Wiederaufnahme über einen eigenen kompakten Pfad (gleiche
  Lease-Prämissen wie `commander_watchdog`)
- Der Commander-Watchdog-Timer bleibt als **unabhängige Rückfallebene** bestehen.

Status: **produktiv** (aktiv im Dienst, beobachtet).

## Commander & Commander-Watchdog

- `commander_watchdog.py` + SQLite `commander.db` — überwacht Commander-Leases und
  arbeitet als Rückfallebene, falls die automatische Koordination aussetzt.
- `work_watchdog.py` — zuständig für Scan/Plan, Verifikation und Zustellung
  (deliver) von Aufträgen; bildet die „Zustellung erst nach echtem Nachweis“-Regel ab.
- `oh-scheduler` (SHADOW) — beobachtet **nur** alle Start-/Ende-Ereignisse über
  die agent-server-API; schreibt nichts in die Laufzeit-Steuerung und blockiert
  keinen Startversuch. Status: **experimentell** (SHADOW-Modus als Erfassung,
  noch keine Steuerung).

## Goal Engine & Projektsteuerung (Backlog/Mandat)

Die Projektsteuerung liegt in `coordinator/` (Konfigurations-/Status-Daten):

- `dev_mandate.{py,json}` — dauerhaftes Entwicklungs-Mandat mit Zielen
  (beobachtet: „Dauerhafte autonome Weiterentwicklung“, Goal „Bidirektionale
  Konvergenz der Agenten-Hosts“, Status aktiv). Status: **produktiv/aktive Steuerung**.
- `backlog_manager.py` + `backlog_ledger.json` — Arbeits-Backlog (beobachtet:
  45 Einträge). Status: **produktiv**.
- `coordinator.db`, `dispatcher.db`, `commander.db` — SQLite-Zustände der
  jeweiligen Komponenten (keine Inhalte hier dokumentiert).
- `groq_koordinator.py` + State-Datei + Log — der Groq-Koordinator (Befehls-KI)
  mit Watchlist-/Aktivitätslogik.

> **Hinweis Datenschutz:** In diesem Repository werden keine DB-Inhalte,
> Log-Auszüge oder Daten aus Chat-Verläufen veröffentlicht — nur die
> **Architektur und der Zweck** dieser Komponenten.

## Befehls-Erkennung (Kommandant)

Der Groq-Koordinator sendet Agenten-Berichte an eine Groq-Instanz mit striktem
System-Prompt:

- **Nur read-only** Aufträge (keine produktiven Änderungen, keine Neustarts,
  keine Installationen, kein OTA/Flash, kein Schreiben an Heizung/HA).
- Antwort als striktes JSON `{hat_befehl, befehl, ziel, begruendung}`.
- `hat_befehl=false`, wenn der Bericht ein Abschluss ist oder kein sinnvoller
  nächster Schritt existiert.
- Berichte werden nur bei **verändertem Berichts-Hash** erneut bewertet
  (keine Wiederholungs-Runden, keine Quota-Verschwendung).

Status: **produktiv, getestet** (siehe verification.md).

## High-Level Ablauf

```
Agent-Bericht → [Groq-Koordinator] → hat_befehl=true?
   ├─ ja, read-only → Post an Ursprungs-Chat (run) → Chat arbeitet weiter
   └─ nein → Bericht-Hash merken, keine erneute Koordination
Beim nächsten Abschluss → [Dispatcher] → nächste QUEUED-Aufgabe sofort
Wenn lange keiner läuft → [Production Keeper] → nächster wartender Chat
```