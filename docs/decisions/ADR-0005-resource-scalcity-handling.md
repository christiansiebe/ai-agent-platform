# ADR-0005: Behandlung von Ressourcenknappheit

- **Status:** Akzeptiert
- **Datum:** laufender Betrieb; Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten (Guard rekonstruiert)

## Kontext

Der Host hat nur **3,7&nbsp;GB RAM**; mehrere parallele LLM-Agent-Chats können
den Speicher erschöpfen (beobachteter OOM-Druck), was Chats, Home Assistant und
die Heizungsregelung mitreißen kann. Zusätzlich läuft das System von einer
schleißempfindlichen Micro-SD.

## Entscheidung

**Dynamische Parallelitätsbegrenzung** statt fester Zählung:

- `agent-parallel-guard` misst RAM (`/proc/meminfo`, `MemAvailable`) und PSI
  (`/proc/pressure/memory`, `/proc/pressure/cpu`) und leitet daraus eine
  Laufzeitgrenze ab (state.json + `/run/agent-run-limit.current`).
- `produktionserhalt-daemon` hält (zeitgesteuert) mindestens einen produktiven
  Chat; Zielwert `MAX_PARALLEL` (Standard 4) mit schrittweisem Hochfahren
  (max. 2 Starts je Runde) und 10-Minuten-Abstand je Chat.
- **Betriebsregel:** keine schweren Builds auf dem Board; große Dateien auf SSD
  (`/mnt/ssd`, ext4), nie nach `/tmp`.

## Konsequenzen

- **Vorteil:** Plattform bleibt unter Last nutzbar statt OOM-Ausfall;
  Ressourcen werden laufzeitnah begrenzt.
- **Nachteil:** Implementierung der Original-Guard-Datei ging bei einer
  Plattenmigration verloren und wurde **rekonstruiert** (2026-11-30) — eine
  mehrteilige Langzeitvalidierung steht noch aus (docs/status.md,
  docs/reliability.md).
- **Nachweis:** `/run/agent-run-limit.current` (`limit=14 in_use=1 psi=0.0
  avail=…`), Production-Keeper-Laufprotokoll (2→4 Chats nach Neustart).