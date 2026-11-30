# ADR-0002: Parallele Themen-Chats statt eines Monolithen

- **Status:** Akzeptiert
- **Datum:** laufender Betrieb; Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten

## Kontext

Ein einzelner Chat pro Thema hat den Nachteil, dass unabhängige Themen
(Analysen, Recherchen, Diagnosen) aufeinander warten und ein Fehler/Stau in
einem Chat alle anderen blockiert. Zusätzlich müssen Ressourcen (3,7&nbsp;GB RAM)
begrenzt werden.

## Entscheidung

**Mehrere themenbezogene Agent-Chats parallel**, mit der Regel „ein Chat = ein
Thema“. Folgeaufträge gehen zurück an den Ursprungs-Chat (kein unkontrollierter
Chat-Wildwuchs). Die **Anzahl** paralleler Chats wird von einem Ressourcen-Guard
und einem Production-Keeper begrenzt.

## Konsequenzen

- **Vorteil:** Ausfälle/Fehler isoliert; Durchsatz parallel; Wiederanlauf
  einzelner Chats möglich.
- **Nachteil:** Koordination von Folgeaufträgen und Slot-Verwaltung nötig
  (ADR-0003, ADR-0005); eine Kontroll-Sitzung wird von der Produktiv-Zählung
  ausgenommen, um Verzerrung zu vermeiden.
- **Nachweis:** `continuous-dispatcher` (mehrere Chats), Production-Keeper-/
  Guard-Konfiguration; beobachtet 4 parallele produktive Chats (2026-11-30).