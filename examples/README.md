# Beispiele: isolierte Schnittstellen-Repräsentationen

Diese Dateien bilden die **tatsächlich implementierten Schnittstellen** der
Plattform als reine, dokumentierte Python-Funktionen ab. Sie werden von den
Tests in `tests/` direkt verwendet.

**Wichtig (Transparenz):** Es sind **keine Kopien des Produktivcodes** und
keine lauffähigen Betriebs-Komponenten. Sie dienen:
1. als **überprüfbare Dokumentation** der Vertrags-/Entscheidungslogik.
2. als **isolierter Test-Harness** (gemäß Auftrag: repräsentativer, isolierter
   Test-Harness, der die tatsächlichen Schnittstellen korrekt abbildet) —
   die Bewertung realer Systemkomponenten erfolgt weiterhin am Produktivsystem.

| Datei | Abgebildete Schnittstelle | Reale Quelle |
|---|---|---|
| `koordinator_contract.py` | JSON-Befehlsvertrag, Kanal-Filter, noop-Cooldown | `groq_koordinator.py` |
| `verifier_harness.py` | Verdict+HMAC, Feld-/Zeit-/Replay-Prüfung | `oh-verifier` |
| `broker_harness.py` | Allowlist, 403-Ablehnungen, nonce-Pflicht | `oh-broker` |
| `dispatcher_state.py` | Event-Queue-Statusübergänge, Backoff | `continuous_dispatcher.py` |
| `resource_model.py` | RAM/PSI-Zustand, acquire, Run-Limit-Format | `agent-parallel-guard` |

Die realen Komponenten laufen auf dem Originalsystem; deren reale Namen,
Pfade und Messwerte stehen ausschließlich in `docs/technical-evidence/` und
`docs/evidence-index.md` (keine Secrets).