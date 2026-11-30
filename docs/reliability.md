# Zuverlässigkeit (Reliability) & Fehlerbehandlung

Der Anspruch dieses Projekts ist: **Ausfälle erkennen und stabil daraus
erholen — ohne Endlos-Schleifen und ohne manuelles Eingreifen.** Der Belegstand
wird ehrlich getrennt (mechanisch im Code belegt vs. beobachtet vs. nicht
verifiziert).

## 1. Watchdog-Stufen (Produktivbetrieb, 2026-11-30)

| Stufe | Komponente | Takt | Prüft | Eingriff |
|---|---|---|---|---|
| Health-Watch | `system-health-watch.timer` | 2 min | Dienst-aktivität, Timer, Log-Alter, RAM | start/restart; RAM-Warnung |
| Koordinator-Guard | `groq-koordinator-guard.timer` | 5 min | Koordinator-Timer, Log-Alter >15 min, Key | Koordinator-Lauf neu starten |
| Agent-Runtime | dedizierter agent-Guard | — | :8000 / agent-server | Neustart → Reinstall+Patches → Snapshot-Rollback |
| Reaper | `oh-reaper.service` | 60 s (grace 5) | Chats gelöschter Agenten | beendet laufende Agenten |

**Belegt durch Eingriff-Test (2026-11-30, 14:08):** absichtlich gestoppter Timer
wurde vom Health-Watch erkannt (`[ALARM] … INACTIVE -> restart`) und wieder
gestartet (system_health.log). → docs/evidence-index.md

## 2. Neustart-Loop-Schutz (belegt im Code)

- **Dispatcher-Verarbeitung:** Events werden bei Fehler auf `FAILED` gesetzt und
  erst nach `retry_before` (exponentieller Backoff: `RETRY_BACKOFF` bis
  `MAX_BACKOFF`) erneut aufgegriffen; `attempts` wird beim Fehler dekrementiert,
  damit kein schneller Lauf in eine Endlosschleife springt.
- **Koordinator-Wiederaufnahme:** `resume_cooldown` (Default 120 s) verhindert
  Doppel-Post, solange der Koordinator noch nicht auf `running` gewechselt ist.
- **Koordinator noop-Cooldown:** Chats mit `hat_befehl=false` werden eine
  Abkühlzeit lang nicht erneut angefragt (keine Quota-/Prompt-Verschwendung).
- **Reaper-Grace:** beendet erst nach Grace-Periode.

## 3. Leerlauf-Erkennung als Fehler-Kandidat

Der Dispatcher meldet ein `idle_with_work`-Signal, wenn Arbeit (QUEUED) existiert,
aber weder ein Job gestartet noch der Koordinator weitergeführt wurde und der
Koordinator auch nicht selbst läuft. Das ist ein **Diagnose-Signal**, kein
selbstständiger Eingriff (der Commander-Watchdog bleibt unabhängige
Rückfallebene).

## 4. Rekonstruierte Komponente (Achtung)

`agent-parallel-guard` wurde am **2026-11-30 nach Verlust der Originaldateien
rekonstruiert** (Guard-Interface kompatibel). Es ist **nicht** als
„vollständig stabil über Langzeit“ belegt; es fehlen mehrteilige Langzeitdaten.
→ docs/status.md, docs/roadmap.md

## 5. Beobachtete vs. verifizierte Stabilität

| Faktor | Beobachtet (Feld) | Mechanisch belegt (Code) | Eigener Test im Repo |
|---|---|---|---|
| Backoff/Cooldown verhindert Schleifen | — | ja | möglich via tests/ (isoliert) |
| Eingriff Health-Watch funktioniert | ja (14:08, Log) | ja | nein (benötigt systemd) |
| Guard verhindert OOM-Kaskade | ein Fall (RAM-Druck) | teils | nein |
| Kein Doppel-Post durch Cooldown | ja (Log) | ja | ja (tests/ mockbar) |

## 6. Offene Risiken

1. **Kein automatischer externer Alarm** bei Watchdog-Eingriff (geplant).
2. **Langzeitvalidierung des rekonstruierten Guards** fehlt.
3. **Kein eigener Umgehungs-/Härtungstest** von Broker/Verifier/Injection.
4. Health-Check des agent-server nutzt die Such-API; unter starkem RAM-Druck
   kann eine langsame HTTP-Antwort als „Ausfall“ fehlinterpretiert werden
   (beobachtet; bewusst konservativ, ohne automatischen Neustart bei Timeout).
5. Der System-Prompt ist keine Sicherheitsgarantie (docs/security-model.md).