# ADR-0003: Getrennte Koordination und Ausführung

- **Status:** Akzeptiert
- **Datum:** 2026-11 (Befehls-KI-Umstellung); Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten

## Kontext

Nach der Entscheidung, den externen ChatGPT-Kanal zu deaktivieren, sollte eine
**eigene Koordinationsinstanz** laufen, die Agenten-Berichte bewertet und
Folgeaufträge erteilt. Die ausführenden Agenten-Chats nutzen ein eigenes
Arbeitsmodell. Bewertung und Ausführung mussten entkoppelt werden, damit eine
zentrale Steuerung existiert, ohne dass jeder Agent seine eigene Folgearbeit
selbst beurteilt.

## Entscheidung

**Koordinator-Instanz** (Groq-Kommandant, `groq_koordinator.py`) ist von den
Ausführungs-Chats getrennt:

- Koordinator liest `agent_final_response` aus den Chats.
- Er sendet den Bericht an eine Groq-Instanz mit striktem JSON-Vertrag
  (`hat_befehl/befehl/ziel/begruendung`).
- Er postet Folgebefehle **read-only** an genau den Ursprungs-Chat
  (Quell-Routing), nie an andere Chats.

## Konsequenzen

- **Vorteil:** zentrale Steuerung; Bewertungs-Logik austauschbar; Ausführungs-
  Chats bleiben themenfokussiert.
- **Nachteil:** Single-Point of Failure Koordinator → unabhängige Rückfallebene
  (`commander_watchdog`), noop-Cooldown gegen Quota-Loop.
- **Nachweis:** `groq-koordinator.timer`, JSON-Vertrag im Code; beobachtete
  `hat_befehl`-Läufe (docs/evidence-index.md).