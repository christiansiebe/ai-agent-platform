# Verifikation, Tests und Sicherheitsmechanismen

## Prinzip

- **Zustellung erst nach echtem Nachweis:** Aufträge/Lieferungen gelten erst dann
  als „zugestellt“, wenn eine tatsächliche Bestätigung vorliegt (`work_watchdog`,
  deliver/verify-Phase). Vermutungen oder UI-Annahmen zählen nicht als Beleg.
- **Unabhängige Prüfinstanz:** `oh-verifier` läuft getrennt vom ausführenden
  Agenten und liefert Verdict-Signaturen.
- **Berechtigungsbroker:** `oh-broker` entscheidet über allowlist-basierte
  Aktionen, bevor etwas ausgeführt wird.

## Read-only-Zwang — was ist welche Sicherheitsgrenze?

**Wichtig:** Ein System-Prompt (LLM-Anweisung) ist **keine** technische
Sicherheitsgrenze. Er beschreibt erwünschtes Verhalten, kann aber durch das Modell
oder durch Folgeschritte abweichen. Deshalb wird der Read-only-Zwang an
**mehreren unabhängigen Ebenen** eingehalten, deren technische Wirkung belegbar ist:

1. **Befehls-Ebene (Koordinator):** Der System-Prompt verlangt strukturiert
   lesende Aufträge (`hat_befehl=false`, wenn kein sinnvoller Schritt besteht).
   Das ist eine Verhaltens-Regel, **kein** Härtungs-Mechanismus.
2. **Ausführungs-Filter (technisch, im Code):** `groq_koordinator.py` verwirft
   erkannte Befehle, die auf verbotene Kanäle/Aktionen verweisen (belegt:
   ChatGPT-Kanal-Verweis → „nicht gepostet“; Log `groq_koordinator.log`).
3. **Betriebs-Rahmen (technisch, getrennte Prozesse):**
   - Agent-Chats laufen als **gewöhnlicher Benutzer** (unprivilegiert); der
     `oh-broker` (läuft als eigener Benutzer `ohbroker`, Unix-Socket, Allowlist)
     ist die einzige Brücke für privilegierte Aktionen und erlaubt nur
     freigegebene Unit-/Paket-/Pfad-Aktionen (siehe docs/security-model.md).
   - `oh-reaper` beendet Agenten gelöschter Chats; `oh-channel` ist ein
     unprivilegierter Befehlskanal.
4. **Umgehungs-Klärung:** Ein Prompt-Injection-/Befehl-Entgleisungs-Szenario bei
   OTA/Flash/Heizung/HA-Schreiben ist **nicht** durchgetestet; die
   Sicherheitsgrenze an dieser Stelle ist real nur die Berechtigungs-Schicht
   (Separate User + Broker-Allowlist), nicht der Prompt. **Diese Grenze ist als
   offenes Risiko dokumentiert (docs/reliability.md), nicht als gelöst.**

Beleg von Beobachtung vs. Sicherung: Dass Abschlussberichte mit `hat_befehl=false`
**nicht erneut beauftragt** wurden und der ChatGPT-Kanal-Vorschlag **nicht
gepostet** wurde, ist beobachtetes Laufzeitverhalten (Log), **nicht** ein Test
einer Sicherheitsgarantie.

## Tests (beobachtet & dokumentiert, 2026-11-25 … 2026-11-30)

| Prüfpunkt | Ergebnis | Nachweis (evidence-index) |
|---|---|---|
| Befehls-Erkennung `hat_befehl` false (Abschluss-Bericht) | korrekt false | Lauf-Logs |
| Befehls-Erkennung `hat_befehl` true (konkreter Auftrag) | korrekt true, Auftrag gelesen | Lauf-Logs |
| Koordinator-Sicherheit: read-only-Regel, keine riskanten Empfehlungen | in mehreren Arbeitstests regelkonform | tests/Advisor-Reihe (2026-11-25) |
| Groq-Kanal-Filter (Verweis auf deaktivierten ChatGPT-Kanal) | Post verworfen | Log |
| Health-Watch-Eingriff (Timer absichtlich gestoppt) | erkannt → ALARM → restart → active | system_health.log |
| UI-Markierung von Koordinator-Nachrichten | JS-Syntax ok, Rendering gepatcht | ui.html + node-Check |
| Production-Keeper-Übergang (Chat-Ende → nächster Start) | Lücke mini (<30 s bei altem 30-s-Poll; Ziel ~10 s) | Daemon-Log |
| Paralleles Hochfahren | 2 → 4 produktive Chats nach Daemon-Restart | API-Search |

Kennzeichnung: Die oben genannten Punkte sind **tatsächlich durchgeführt und
nachvollziehbar** (Logs/API-Antworten in evidence-index.md). Nicht durchgeführte
Prüfverfahren sind hier **nicht** als „getestet“ markiert.

## Selbstheilung (Watchdog-Struktur)

1. `system-health-watch.timer` (2 min) — prüft Dienste, Timer und Log-Alter;
   startet Ausfälle neu; meldet RAM-Knappheit (<120&nbsp;MB).
2. `groq-koordinator-guard.timer` (5 min) — erkennt blockierte Koordinator-Läufe,
   fehlenden Key oder inaktiven Timer.
3. `board-guard`, `oh-backend-guard`, `eff-control` — weitere Sicherungen auf
   Board-/Backend-Ebene.
4. `openhands-agent` (Stufe: Neustart → Reinstall + Patches → Snapshot-Rollback)
   ist durch einen separaten Wächter abgedeckt.

## Grenzen

- Selbstheilung greift automatisch, ist aber **rein lokal** (Log-basiert);
  eine externe Alarmierung (z.&nbsp;B. Push ans Handy) ist bewusst noch nicht
  eingerichtet **— geplant/offen**.