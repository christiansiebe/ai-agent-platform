# ADR-0006: Kontrolle von Fehlern und Wiederholungen

- **Status:** Akzeptiert
- **Datum:** laufender Betrieb; Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten

## Kontext

LLM-Aufträge schlagen fehl (Timeout, API-Ausfall, Modell antwortet ungültig,
Agenten-Hänger). Naive Wiederholung (sofortiger erneuter Post) erzeugt
Quota-Schleifen, Doppel-Aufträge und Log-Flut. Aus früheren Läufen wurde gelernt:
ein Zähl-Bug führte dazu, dass Chats nach einigen Runden dauerhaft „Zyklus-Limit“
meldeten und **stehen blieben**.

## Entscheidung

**Ereignisgesteuerte Verarbeitung mit persistenter Queue und Backoff:**

- Dispatcher: Ereignis-Queue (`PENDING → PROCESSING → DONE/FAILED`), ACK mit
  Latenz-Protokoll, exponentielle Backoff-Begrenzung (`RETRY_BACKOFF`,
  `MAX_BACKOFF`), TTL-Cleanup.
- Koordinator: **noop-Cooldown** (keine erneute Anfrage bei `hat_befehl=false`),
  **resume-Cooldown** (120&nbsp;s) gegen Doppel-Post.
- **Keine Schutzschleifen**: `attempts` wird beim Fehler dekrementiert,
  `retry_before` setzt die nächste gültige Wiederholungszeit.

## Konsequenzen

- **Vorteil:** kontrollierte Wiederholung; keine Dauerblockade; keine
  Doppel-Posts; Log beherrschbar.
- **Nachteil:** Zustandslogik (Queue, Cooldowns) muss gepflegt und getestet
  werden.
- **Nachweis:** Code-Mechanik (continuous_dispatcher.py); Lauf-Logs (kein
  Zyklus-Limit mehr nach Fix 2026-11-25); Retry-Kontrollmodell in
  `tests/test_dispatcher_state.py`.