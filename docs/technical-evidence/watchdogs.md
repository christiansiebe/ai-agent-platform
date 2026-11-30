# Technischer Nachweis F: Watchdogs und Recovery

Quellen (gelesen):
- `/usr/local/sbin/system_health_watch.py` (Health-Watch, Timer 2 min)
- `groq-koordinator-guard` (Timer 5 min) — Log-Alter/Key/Timer
- `oh-reaper.service` und weitere Wächter (board-guard, oh-backend-guard)
Stand: 2026-11-30.

## Fehlererkennung (belegt)

Health-Watch prüft pro Lauf:

- **Dienst aktiv?** `produktionserhalt-daemon`, `groq-koordinator.timer`,
  `groq-koordinator-guard.timer` → bei INACTIVE → start/restart.
- **agent-server erreichbar?** HTTP-Anfrage an die API; bei Fehler: ein
  externer Wächter (dedizierter agent-Guard) übernimmt den Neustart
  (Neustart → Reinstall+Patches → Snapshot-Rollback), Health-Watch meldet nur.
- **Koordinator-Lauf blockiert?** Log-Alter >15 min → Lauf stoppen + Timer neu.
- **Production-Keeper blockiert?** kein produktiver Chat + Log ohne Aktivität
  >15 min → Daemon neu starten.
- **RAM kritisch?** <120 MB → Warnung.

Der Koordinator-Guard ergänzt: Timer-Aktiv, Log-Alter, Groq-Key-Vorhandensein.

## Alarmierung

- Alle Abweichungen werden in `/mnt/ssd/coordinator/system_health.log` mit
  Level `ALARM`/`WARN`/`OK` geloggt (nur Abweichungen erzeugen ALARM-Einträge).
- **Externe Alarmierung (Push) ist noch nicht eingerichtet** (offen, roadmap.md).

## Wiederherstellung

- Idempotente Eingriffe: `systemctl start|restart` auf fest verdrahteten Units.
- Koordinator: `stop` des blockierten Laufs gefolgt von `restart` des Timers.
- Production Keeper: Neustart der Einheit.

## Vermeidung von Neustartschleifen

- **Kein automatischer Restart des agent-server durch den Health-Watch**:
  Timeouts werden gemeldet, aber nicht als sofortige Restart-Entscheidung
  genutzt (bei RAM-Druck kann eine langsame API-Antwort kein echter Ausfall
  sein — beobachtet; konservativ).
- Idempotente, fest benannte Units statt generischer `pkill`-Muster
  (kein Kollateralschaden auf andere Prozesse).
- Backoff/Cooldown in Dispatcher und Koordinator verhindern, dass fehlerhafte
  Zustände direkt erneut angestoßen werden (ADR-0006).

## Feld-Beleg

- Eingriff-Test 2026-11-30 14:08: gestoppter Timer → `[ALARM] … INACTIVE ->
  restart` → wieder `active` (system_health.log; docs/evidence-index.md).
- Koordinator-Log zeigt blockierte Läufe wurden per Guard erkannt.

## Kennzeichnung

- Erkennung/Eingriffe: **im Code belegt** + Eingriff-Feldtest beobachtet.
- Langzeit-/Last-Verhalten mehrerer Tage: **nicht verifiziert** (offen).
- Externe Alarmierung: **geplant** (roadmap.md).