# Agenten und Zuständigkeiten

## Rollen-Typen

Die Plattform unterscheidet **System-Rollen** (Betriebs-Komponenten, keine
Chat-Konversationen) und **Themen-Agenten** (Chat-Konversationen mit eigenem
Bearbeitungsauftrag).

### System-Rollen

| Rolle | Komponente | Zuständigkeit | Status |
|---|---|---|---|
| Koordinator / Befehls-KI | `groq-koordinator.timer` + Groq-API | bewertet Berichte, erteilt read-only Folgeaufträge zurück an den Ursprungs-Chat | produktiv |
| Dispatcher | `continuous-dispatcher.service` | startet sofort die nächste ausführbare Aufgabe nach Abschluss | produktiv |
| Production Keeper | `produktionserhalt-daemon.service` | hält (zeitgesteuert) mindestens einen Chat produktiv | produktiv (zeitgesteuert) |
| Scheduler | `oh-scheduler.service` | erfasst alle Start/Ende-Ereignisse; **SHADOW** (beobachtet nur, steuert nichts) | experimentell (SHADOW) |
| Verifier | `oh-verifier` (`/opt/ohverifier`) | Prüfinstanz mit **belegter technischer Trennung**: eigener Benutzer `ohverify`, eigener Schlüssel (0600), eigener Unix-Socket, HMAC-Signatur über Verdict, nonce-/Zeitfenster-Schutz | produktiv (Mechanik im Code belegt; Feld-Einsatz siehe testing.md) |
| Berechtigungsbroker | `oh-broker` (`/opt/ohbroker`) | entscheidet über Allowlist-Aktionen | produktiv |
| Befehlskanal | `oh-channel` | unprivilegierter, allowlist-basierter Befehlskanal | produktiv |
| Reaper | `oh-reaper.service` | beendet Agenten, deren Chat gelöscht wurde | produktiv |
| Health-Watch | `system-health-watch.timer` | 2-min-Kontrolle, selbstheilend | produktiv |
| Koordinator-Guard | `groq-koordinator-guard.timer` | erkennt blockierte/hängende Koordinator-Läufe | produktiv |
| Ressourcen-Guard | `agent-parallel-guard.service` | begrenzt parallele Chats anhand RAM/PSI | produktiv |
| LLM-Shim | `groq-shim.service` (`:8899`) | OpenAI-kompatibler Endpoint → Groq, entfernt inkompatible Parameter | produktiv |
| Dashboard | `oh-dashboard.service` | read-only Live-Anzeige der Orchestrierung | produktiv |

### Themen-Agenten (beispielhaft, beobachtet am 2026-11-30)

Jeder Themen-Agent ist eine OpenHands-Konversation mit eigenem Titel/Auftrag und
arbeitet **read-only**. Beobachtete Themen (Titeln, keine Inhalte):

- Energie-/Wirtschaftlichkeitsrecherchen (z.&nbsp;B. Speicher-Amortisation,
  Auswirkung reduzierter Verdichter-Stufen auf die COP)
- Home-Automation-Analysen (Preis-Automation, Heizungs-Startverhalten)
- Speicher-/Systemdiagnose (Speicherdruck-Untersuchung, Ursachen & Korrektur)
- Geräte-Erreichbarkeit (Diagnose nicht erreichbarer Geräte)
- Prüf-/Verifikationsintegrations-Themen (dauerhafter Verifikations-Inject)

**Zuständigkeits-Prinzip:** ein Chat = ein Thema. Folgeaufträge gehen zurück an
den Ursprungs-Chat; ein neuer Chat entsteht nur für ein wirklich anderes Thema.

## Automatisierte Folgearbeit

Sobald ein Themen-Agent einen Abschluss-Bericht hinterlässt:

1. Koordinator bewertet (Groq) → wenn sinnvoller nächster **read-only** Schritt
   existiert, wird dieser an den Chat gepostet.
2. Dispatcher startet die nächste ausstehende Aufgabe (falls vorhanden).
3. Production Keeper springt nur ein, wenn **kein** produktiver Chat läuft.

Damit ist die Arbeit **ereignisgesteuert** und nicht von Warte-Timern abhängig.