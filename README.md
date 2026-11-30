# AI-Agent-Platform (Odroid N2+)

Autonome KI-Agentenplattform auf einem ARM-Server (Odroid N2+, 3,7&nbsp;GB RAM).
Mehrere OpenHands-Agent-Chats bearbeiten parallele Themen; eine lokale
Orchestrierung verteilt Arbeit, hält das System gesund und erzwingt read-only
Verhalten in Produktiv-Themen.

> **Dokumentationsstand:** erfasst am 2026-11-30 (lesend aufgenommen).
> Funktionen sind im Text als **produktiv / getestet / experimentell / geplant /
> nicht verifiziert** gekennzeichnet. Kein Code, keine Logs, keine Secrets.

## Funktionsumfang (Überblick)

- **Mehrere parallele Agent-Chats** (OpenHands agent-server auf Port 8000) mit
  themenspezifischen Zuständigkeiten.
- **Chat-UI** (Port 8790) hinter nginx; Koordinator-Nachrichten sind in jedem
  Chat als „🤖 Groq-Koord“ markiert.
- **Groq als Kommandant/Befehls-KI**: klassifiziert Agenten-Berichte und erteilt
  konkrete nächste read-only Aufträge zurück an den Ursprungs-Chat.
- **DeepSeek als Agenten-Arbeitsmodell** (Standardlauf der Chats).
- **Continuous Dispatcher**: startet die nächste ausführbare Aufgabe direkt nach
  einem Agenten-Abschluss (ereignisgesteuert, ohne Warte-Timer).
- **Production Keeper**: hält (zeitgesteuert) mindestens einen Chat produktiv
  am Laufen, mit begrenzter Parallellität.
- **Verifikation**: unabhängige Prüfinstanz (Verdict), Liefer-/Zustell-Nachweis
  bevor Aufträge als „zugestellt“ gelten.
- **Selbstheilung**: 2-min-Health-Watch und mehrere Wächter starten ausgefallene
  Dienste neu.
- **Ressourcen-Guard**: begrenzt parallele Chats anhand von RAM und PSI.

## Inhalt

| Datei | Inhalt |
|---|---|
| [README.md](README.md) | dies |
| [docs/architecture.md](docs/architecture.md) | Systemarchitektur und Datenflüsse |
| [docs/agents.md](docs/agents.md) | Agenten und Zuständigkeiten |
| [docs/orchestration.md](docs/orchestration.md) | Dispatcher, Commander, Goal Engine, Projektsteuerung |
| [docs/verification.md](docs/verification.md) | Verifikation, Tests, Sicherheitsmechanismen |
| [docs/resource-management.md](docs/resource-management.md) | RAM, CPU, parallele Agenten, Limits |
| [docs/technology-stack.md](docs/technology-stack.md) | Technologien und Abhängigkeiten |
| [docs/status.md](docs/status.md) | aktueller Entwicklungsstand |
| [docs/evidence-index.md](docs/evidence-index.md) | Nachweise mit Dateipfaden und Messergebnissen |
| [architecture/](architecture/) | bereinigte Architekturübersichten |

## Autorenschaft — KI vs. Betreiber

Diese Plattform ist ein echtes Betriebssystem. Große Teile der Implementierung
wurden **von autonomen KI-Agenten (OpenHands) erzeugt**, im Auftrag und unter
**Konzeption, Steuerung und Prüfung des Betreibers**. Der Betreiber entscheidet,
was umgesetzt wird und was in Produktion geht; nichts Wichtiges wird autonom
produktiv umgestellt. KI-generierte Bausteine sind im Text nicht gesondert
gekennzeichnet — sie sind der Regelfall; die Kennzeichnungen beziehen sich auf
den **Betriebsstatus einer Funktion** (produktiv/getestet/experimentell/…).

## Sicherheit & Datenschutz

- **Keine Secrets** in diesem Repository (Keys, Token, Passwörter, Chatverläufe).
- **Keine vollständigen Datenbanken oder Logs.**
- Interne Pfade dienen ausschließlich als Nachweis (docs/evidence-index.md).
- **Read-only-Prinzip**: die dokumentierte Orchestrierung erteilt ausschließlich
  lesende Aufträge; produktive Änderungen (Firmware-Flash, Heizungs-/HA-Schreiben)
  sind ausdrücklich verboten und werden in der Befehls-KI erzwungen.