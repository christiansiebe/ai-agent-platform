# Ressourcen-Management: RAM, CPU, parallele Agenten, Limits

## Hardware & Limits (beobachtet 2026-11-30)

- **dedizierter Server** (ARM-Architektur), **3,7&nbsp;GB RAM**, zram-Swap.
- Micro-SD (`/`) = System; SSD (`/mnt/ssd`, ext4) = Arbeitsdaten. Große Dateien
  gehören auf die SSD, nie nach `/tmp` (tmpfs = RAM).
- **Run-Slot-Limit** des agent-server (beobachtet im Laufzeit-File):
  `limit=14`, dynamisch reduziert durch den Ressourcen-Guard anhand RAM/PSI
  (`psi=0.0`, `avail=1293` MB zu einem beobachteten Zeitpunkt).

## Dynamische Parallelität

`agent-parallel-guard` (Rekonstruktions-Stand 2026-11-30) begrenzt die Zahl
gleichzeitig laufender Agent-Konversationen anhand **lokaler Ressourcen**
(RAM, PSI) und der agent-server-API. Es schreibt periodisch:

- `state.json`
- `/run/agent-run-limit.current` (z.&nbsp;B. `limit=14`)

Interface-Kompatibilität mit `oh_coordinator` und `commander_watchdog`
(Erwartungsformat von `guardctl.py acquire`).

Status: **produktiv** im Betrieb; Implementierung am 2026-11-30 nach Verlust der
Originaldateien bei einer Plattenmigration **rekonstruiert** (siehe status.md).

## Production Keeper (Zielwert)

`produktionserhalt-daemon` hält (zeitgesteuert, „bis 15:00“-Regel) mindestens
einen Chat produktiv; Zielwert `MAX_PARALLEL` (Default 4). Verhalten:

- Poll-Intervall ~10&nbsp;s; schrittweises Hochfahren (max. 2 Starts je Runde),
  um RAM-Sprünge zu vermeiden.
- Chats werden im Round-Robin beauftragt (älteste zuerst), ein Chat frühestens
  alle 10&nbsp;min erneut mit einer Stand-Verifikation.
- Der eigene Chat der Kontroll-Sitzung zählt nicht als „produktiv“.

Messung (2026-11-30): nach Daemon-Neustart stieg die Anzahl produktiver Chats
von 2 auf 4 innerhalb ~40&nbsp;s (belegt, evidence-index.md).

## Betriebsregeln (für Agenten im Betrieb)

- **Nie auf dem Odroid kompilieren** (keine schweren Builds auf SD/RAM-System);
  Builds laufen in CI bzw. auf Build-Workern.
- **Keine schweren Parallel-Builds**; große Anfragen vermeiden.
- **RAM ist der Engpass** (~3,7&nbsp;GB); die Parallelität wird über den
  Guard und den Production-Keeper bewusst klein gehalten.

## CPU

- Arm-SoC; CPU-/Frequenz-/Spannungs-Themen werden über eigene Guards/Controller
  behandelt (`cpu-freq-guard.sh`, Board-Guards). Detailmesswerte gehören nicht
  in dieses Repository (nur Leitsätze).