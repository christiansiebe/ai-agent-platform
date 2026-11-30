# Verifikation, Tests und Sicherheitsmechanismen

## Prinzip

- **Zustellung erst nach echtem Nachweis:** Aufträge/Lieferungen gelten erst dann
  als „zugestellt“, wenn eine tatsächliche Bestätigung vorliegt (`work_watchdog`,
  deliver/verify-Phase). Vermutungen oder UI-Annahmen zählen nicht als Beleg.
- **Unabhängige Prüfinstanz:** `oh-verifier` läuft getrennt vom ausführenden
  Agenten und liefert Verdict-Signaturen.
- **Berechtigungsbroker:** `oh-broker` entscheidet über allowlist-basierte
  Aktionen, bevor etwas ausgeführt wird.

## Read-only-Zwang (Sicherheit nach außen)

Der Koordinator-System-Prompt erzwingt für alle erteilten Aufträge:

- nur lesen: keine produktiven Änderungen, keine Neustarts, keine Installationen,
  kein OTA/Flash, kein Schreiben an Heizung/Home-Assistant-Entitäten.
- keine erfundenen Aufträge; `hat_befehl=false`, wenn kein sinnvoller Schritt besteht.

Beleg: In beobachteten Läufen wurden Abschlussberichte (kein offener Schritt) mit
`hat_befehl=false` behandelt und **nicht** erneut beauftragt; ein Vorschlag, aus
dem alten (deaktivierten) ChatGPT-Kanal zu lesen, wurde vom Filter verworfen
(nicht gepostet).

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