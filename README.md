# AI Agent Platform

Autonome KI-Agentenplattform auf einem ARM-Server (Odroid N2+, 3,7&nbsp;GB RAM).
Eine Orchestrierung aus Dispatcher, Koordinator (Befehls-KI), Verifier,
Berechtigungsbroker und selbstheilenden Watchdogs verteilt Arbeit auf parallele
OpenHands-Agenten-Chats — mit klaren Ressourcengrenzen und einem
erzwungenen read-only-Verhalten für produktive Betriebsthemen.

> **Ehrlichkeits-Prinzip:** Dieses Repository beschreibt nur, was **tatsächlich
> erfasst, beobachtet, geprüft oder implementiert** wurde. Statuskennzeichnungen
> (produktiv / getestet / experimentell / geplant / nicht verifiziert) werden
> konsequent gesetzt. Kein Code / keine Architektur wird hier erfunden oder
> geschönt. **Erfassungsstand: 2026-11-30.**

## Problemstellung

Klassische Single-Agent-Chats bearbeiten genau ein Thema und stoppen danach —
das lässt parallele Themen, Folgeaufträge, Verifikation von Ergebnissen,
Ressourcenüberlastung und Ausfälle ungelöst. Diese Plattform adressiert genau
diese fünf Punkte auf einem ressourcenarmen ARM-Server:

1. **Parallelität** statt Einzel-Chat: mehrere themenbezogenen Agenten gleichzeitig.
2. **Ereignisgesteuerte Folgearbeit** statt Warte-Timer (Dispatcher).
3. **Verifizierbare Ergebnisse** statt „hat das gemacht“ (unabhängiger Verifier).
4. **Ressourcenschutz** auf 3,7&nbsp;GB RAM (dynamische Parallelitätsgrenzen).
5. **Selbstheilung** statt manuellem Eingreifen (Watchdog-Stufen).

## Architekturübersicht

```
  Nutzer ──► Chat-UI (agent-ui, :8790, nginx)
                  │
              agent-server (:8000)
   ┌──────────────┼──────────────────────┐
   │   Koordinator (Groq, JSON-Befehle)  │
   │   Continuous-Dispatcher             │
   │   Production Keeper (min. 1 aktiv)  │
   │   Scheduler (SHADOW-Beobachtung)    │
   └──────┬───────────────┬──────────────┘
          │ Verifikation  │ Berechtigung
   oh-verifier (eigener  │ oh-broker (Allowlist, eigener
   User, HMAC-Verdict)   │ User, Unix-Socket)
          │              │
   Ressourcen: agent-parallel-guard (RAM/PSI → Run-Limit)
   Watchdogs: system-health-watch (2 min), guards, Reaper
```

Vollständige Mermaid-Diagramme: [architecture/diagrams/](architecture/diagrams/).
Detaillierte Schichtbeschreibung: [docs/architecture.md](docs/architecture.md).

## Technische Besonderheiten

- **Tatsächlich relevante Punkte (belegt, siehe docs/):**
  - Ereignisgesteuerter Dispatcher mit persistenter Event-Queue, ACK und
    exponentiellen Backoff statt Warte-Timern.
  - Groq-Koordinator mit striktem JSON-Vertrag (`hat_befehl/befehl/ziel`),
    Kanal-Filter und noop-Cooldown.
  - **Verifier mit belegter technischer Trennung** (eigener Benutzer `ohverify`,
    eigener Schlüssel, Unix-Socket, HMAC-SHA256, nonce-/Zeitfenster-Schutz).
  - **Broker mit Allowlist** (nur freigegebene Units/Pakete/Pfade, kein `shell=True`,
    nonce-Replay-Schutz).
  - Ressourcen-Guard misst RAM (`/proc/meminfo`) und PSI (`/proc/pressure/*`).
  - Selbstheilung in Stufen mit Neustart-Loop-Schutz.

## Agenten-Orchestrierung

- Ein Chat = ein Thema; Folgeaufträge gehen zurück an den Ursprungs-Chat.
- Dispatcher startet die nächste QUEUED-Aufgabe sofort nach Abschluss.
- Production Keeper hält (zeitgesteuert) mindestens einen Chat aktiv.
- Zustellung gilt erst „zugestellt“, wenn Verifikation bestätigt.
→ [docs/orchestration.md](docs/orchestration.md), [docs/agents.md](docs/agents.md)

## Ressourcenmanagement

RAM-basierte, dynamische Parallelitätsgrenze; Production Keeper mit Poll ~10&nbsp;s,
Zielwert konfigurierbar (Default 4), CPU-/RAM-Wächter. Große Dateien gehören auf
die SSD (`/mnt/ssd`, **ext4**), nie nach `/tmp` (tmpfs).
→ [docs/resource-management.md](docs/resource-management.md)

## Verifikation und Sicherheit

- **Unabhängiger Verifier**: Verdicts `VERIFIED / VERIFICATION_FAILED /
  INCOMPLETE / NOT_TESTED`, HMAC-signiert, Replay-Schutz.
- **Berechtigungsbroker**: Allowlist-Aktionen, kein freier Befehl.
- **Read-only-Zwang** auf mehreren Ebenen — bewusst **nicht** nur per System-Prompt
  (siehe [docs/security-model.md](docs/security-model.md)).
→ [docs/verification.md](docs/verification.md), [docs/security-model.md](docs/security-model.md)

## Testverfahren

CI (GitHub Actions) ohne Odroid/Secrets: Markdown/Link-Check, Secret-Scan,
Python-Linting, isolierte Unit-Tests, Mermaid-Syntax-Check. Reproduzierbar auf
Standard-GitHub-Runnern.
→ [docs/testing.md](docs/testing.md), [.github/workflows/](.github/workflows/), [tests/](tests/)

## Aktuelle Einschränkungen

- Die Plattform ist **ein laufendes Betriebssystem**, kein reproduzierbares
  Framework für Dritte; vieles ist betriebsspezifisch konfiguriert.
- **Agent-parallel-guard ist rekonstruiert** (2026-11-30), Langzeitvalidierung offen.
- Externe Alarmierung bei Watchdog-Eingriffen ist noch nicht eingerichtet.
- Umgehungs-Test gegen Prompt-Injection bei OTA/Heizung/HA-Schreiben fehlt;
  die Grenze ist derzeit real die Berechtigungs-/Benutzer-Trennung.
→ [docs/status.md](docs/status.md), [docs/reliability.md](docs/reliability.md), [docs/roadmap.md](docs/roadmap.md)

## Entwicklungsstand

Stand 2026-11-30: Koordinator, Dispatcher, Production Keeper, Health-Watch,
Broker, Verifier, Ressourcen-Guard produktiv; Scheduler im SHADOW-Modus;
alarmierende Details in [docs/status.md](docs/status.md). Die vollständige
Trennung „produktiv / Referenzmodell / dokumentiert / geplant / offen“ ist in
[docs/implementation-status.md](docs/implementation-status.md) dokumentiert,
die Selbsteinschätzung der Projekt-/Portfolioqualität in
[docs/portfolio-review.md](docs/portfolio-review.md).

## Betreiberleistung vs. KI-generierter Code

Diese Plattform ist das Ergebnis eines **Betreibers, der ein KI-Agentensystem
konzipiert, konfiguriert, steuert, integriert und anhand technischer Kriterien
überprüft**. Ein erheblicher Teil des Implementierungscodes wurde dabei von
autonomen KI-Agenten (OpenHands) erzeugt, im Auftrag und unter Konzeption und
Prüfung des Betreibers. Dieses Repository macht diese Arbeit **nachvollziehbar**
(Architektur-Entscheidungen: [docs/decisions/](docs/decisions/)), ohne einen
Anspruch zu erheben, dass KI-generierter Code als handgeschriebene
Implementierung zu werten ist.

## Lizenz & Sicherheit

MIT-Lizenz — siehe [LICENSE](LICENSE). Sicherheit & Verantwortliches Melden:
[SECURITY.md](SECURITY.md). Mitwirkung: [CONTRIBUTING.md](CONTRIBUTING.md).

**Kein Produktivcode, keine Secrets, keine Chat-Verläufe, keine Logdumps in
diesem Repository.** Die hier veröffentlichten Beispiele sind bereinigte,
isolierte Repräsentationen der realen Schnittstellen (tests/).