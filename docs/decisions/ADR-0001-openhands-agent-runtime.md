# ADR-0001: OpenHands als Agent-Runtime

- **Status:** Akzeptiert
- **Datum:** laufender Betrieb; Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten

## Kontext

Für die Plattform werden **parallele, autonome Agent-Konversationen** mit einer
programmatischen API (Start/Stop, Events, Berichte) benötigt. Eine
Eigenimplementierung einer Agent-Runtime wäre außerhalb des 3,7-GB-RAM-Boards
nicht sinnvoll.

## Entscheidung

Einsatz von **OpenHands agent-server** (Python) auf Port 8000 mit parallelen
Conversations: pro Thema ein Chat; Zugriff über die Conversations-/Events-API.

## Konsequenzen

- **Vorteil:** erwachsene Laufzeit; REST/WebSocket; Aktivitätssichtbarkeit für
  Dispatcher/Scheduler nutzbar.
- **Nachteil:** extern gepflegte Basis → Update-/Patch-Kadenz und eine
  Patch-Kultur (Cache-, Event-Search-, `localfs`-Patches) entstehen als
  Betriebsaufwand.
- **Nachweis:** `openhands-agent.service` (Port 8000); Multi-Chat-Betrieb
  beobachtet (docs/evidence-index.md).

## Beziehung

Basis für ADR-0002 (parallele Themen-Chats) und ADR-0003 (getrennte
Koordination/Ausführung).