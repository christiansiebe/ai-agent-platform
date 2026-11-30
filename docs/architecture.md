# Systemarchitektur

Stand: 2026-11-30 (lesend erfasst). Der Host ist ein Odroid N2+ (ARM64,
aarch64), 3,7&nbsp;GB RAM, System auf Micro-SD, Arbeitsdaten/Backups auf NVMe-SSD
(btrfs, `/mnt/ssd`). Zwei Datenträger sind bewusst getrennt: SD = OS,
SSD = persistente Arbeitsdaten der Plattform.

## Schichten

```
                    ┌───────────────────────────────────────────────┐
  Zugang           │ nginx → /chat/ → Chat-UI (:8790)              │
                    │        → oh-dashboard (read-only, nginx)      │
                    └───────────────────────────────────────────────┘
                    ┌───────────────────────────────────────────────┐
  Agent-Runtime     │ openhands-agent.service  (agent-server :8000) │
                    │   → parallele Agent-Konversationen            │
                    │ oh-channel   (unprivilegierter Befehlskanal)  │
                    │ oh-reaper    (beendet Agenten gelöschter Chats)│
                    └───────────────────────────────────────────────┘
                    ┌───────────────────────────────────────────────┐
  Orchestrierung    │ continuous-dispatcher     (ereignisgesteuert) │
                    │ groq-koordinator.timer    (Befehls-KI ⋄ Groq) │
                    │ produktionserhalt-daemon  (min. 1 produktiv)  │
                    │ oh-scheduler (SHADOW, beobachtet NUR)         │
                    │ oh-dashboard (read-only Anzeige)              │
                    └───────────────────────────────────────────────┘
                    ┌───────────────────────────────────────────────┐
  Verifikation      │ oh-verifier   (unabhängige Prüfinstanz)        │
                    │ work_watchdog (Liefern & Verifizieren)         │
                    │ oh-backend-guard                               │
                    └───────────────────────────────────────────────┘
                    ┌───────────────────────────────────────────────┐
  Berechtigung/LLM  │ oh-broker (Allowlist-Aktionen)                │
                    │ keydrop   (LLM-Key, staged, nur LAN)          │
                    │ groq-shim (:8899, OpenAI-kompatibler Endpoint)│
                    │ openhands-keybroker (:12099)                  │
                    └───────────────────────────────────────────────┘
                    ┌───────────────────────────────────────────────┐
  Ressourcen/Watch  │ agent-parallel-guard (RAM/PSI → Run-Limit)    │
                    │ system-health-watch.timer     (2 min)         │
                    │ groq-koordinator-guard.timer  (5 min)         │
                    │ board-guard / eff-control / oh-backend-guard  │
                    └───────────────────────────────────────────────┘
```

## Datenflüsse

1. **Bericht → Befehl (Koordination).** Ein Agent-Chat beendet eine Runde und
   hinterlässt eine `agent_final_response`. Der Groq-Koordinator (Timer) liest
   diese Berichte und bewertet sie per Groq (strukturiertes JSON mit
   `hat_befehl`/`befehl`/`ziel`). Wenn ein konkreter, **read-only** Folgeauftrag
   nötig ist, wird er als neuer User-Prompt (`run=true`) an **denselben Chat**
   zurückgepostet (Quell-Routing). Abschlussberichte werden nicht re-koordiniert
   (Hash-Vergleich der Berichte).
2. **Dispatcher.** Nach einem Abschluss sucht `continuous-dispatcher` sofort die
   nächste ausführbare Aufgabe aus bestehenden Aufgabenquellen (work.db/coordinator.db
   im Status QUEUED, Koordinator-Aufgabenliste) und startet sie — ohne Warte-Timer.
3. **Production Keeper.** Ein Daemon prüft periodisch (Intervall ~10&nbsp;s), ob
   ausreichend produktive Chats laufen (Zielwert konfigurierbar). Wenn nicht,
   startet er den nächsten wartenden Chat mit einer read-only Stand-Verifikation.
4. **Verifikation.** `oh-verifier` (unabhängige Instanz) und `work_watchdog`
   prüfen Ergebnisse, bevor eine Lieferung als zugestellt gilt (Zustellnachweis).
5. **Selbstheilung.** Der 2-min-Health-Watch prüft Dienste, Timer und Log-Alter
   und startet Ausfälle neu; Zusatz-Wächter (koordinator-guard etc.) decken
   Einzelkomponenten ab.

## Grenzen dieser Dokumentation

- Enthält **keine** Secrets, keine vollständigen Daten aus Chat-Verläufen, keine
  Datenbank-Inhalte oder Logdumps.
- Nachbarsysteme auf demselben Host (Home Assistant, MQTT, AdGuard, Kamera-APIs)
  gehören **nicht** zur Agentenplattform und werden nur im Technology-Stack als
  Kontext erwähnt.