# Tests & Prüfskripte

Diese Tests laufen **ohne** Abhängigkeit vom Odroid, von privaten APIs oder
kostenpflichtigen Diensten — auf jedem normalen Python-Umfeld (stark Fokus auf
GitHub-Runner; siehe [.github/workflows/ci.yml](../.github/workflows/ci.yml)).

## Reproduzierbar (pytest)

Die Test-Harnesses unter `examples/` bilden die **tatsächlichen
Schnittstellen** der realen Komponenten ab (Verdict-/Broker-/Koordinator-
Vertrag, Dispatcher-State, Ressourcen-Logik), sind aber **keine Kopien** des
Produktivcodes und enthalten keine Betriebsdetails.

```bash
python3 -m pytest tests/ -q
```

| Testdatei | Deckt ab (repräsentativ) |
|---|---|
| `test_koordinator_contract.py` | JSON-Vertrag, Kanal-Filter, noop-Cooldown, Berichts-Hash |
| `test_verifier_model.py` | Verdict-Validierung, HMAC-Signatur, Replay-/Zeitfenster-Schutz |
| `test_broker_model.py` | Allowlist, 403-Ablehnungen, nonce-Pflicht/-Replay |
| `test_dispatcher_state.py` | Event-Statusübergänge, Backoff, ACK, TTL |
| `test_resource_model.py` | RAM/PSI-Zustand, acquire-Entscheidung, Run-Limit-Format |

## Weitere Checks (Standalone)

```bash
python3 tests/linkcheck.py   # alle relativen Markdown-Links vorhanden
python3 tests/secretscan.py  # keine Secret-/Privatdaten-Muster
```

## Ehrlicher Hinweis

- Diese tests verifizieren **Modelle repräsentativer Schnittstellen**, NICHT
  den realen Produktionscode (der nicht veröffentlicht ist).
- Beobachtetes Feldverhalten und nicht durchgeführte Prüfungen stehen in
  [docs/testing.md](../docs/testing.md).