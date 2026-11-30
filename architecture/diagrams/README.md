# Architektur-Diagramme (Mermaid)

Die Diagramme bilden die **tatsächlich erfassten Implementierungen** ab
(Quellcode-Analyse 2026-11-30, Stand der Komponenten in docs/status.md).
Sie werden in CI auf Mermaid-Syntax geprüft (docs/testing.md).

| # | Datei | Inhalt |
|---|---|---|
| 1 | [01-architecture-overview.mmd](01-architecture-overview.mmd) | Gesamtarchitektur: Zugang, Agent-Runtime, Orchestrierung, Verifikation, Ressourcen |
| 2 | [02-agent-lifecycle.mmd](02-agent-lifecycle.mmd) | Agenten-Lebenszyklus (created → running → finished/paused → Koordination) |
| 3 | [03-dispatcher-workflow.mmd](03-dispatcher-workflow.mmd) | Auftragsverteilung und Dispatcher (Event-Queue, verify, scan_and_plan, ACK/Backoff) |
| 4 | [04-verification-process.mmd](04-verification-process.mmd) | Verifikationsprozess (Feld-/nonce-/Zeitfenster-Prüfung → Verdict → Signatur) |
| 5 | [05-security-model.mmd](05-security-model.mmd) | Berechtigungs- und Sicherheitsmodell (Broker-Allowlist, getrennte Prozesse) |
| 6 | [06-resource-control.mmd](06-resource-control.mmd) | Ressourcensteuerung (RAM/PSI → Run-Limit → Slot-Vergabe → Keeper) |
| 7 | [07-recovery.mmd](07-recovery.mmd) | Fehlererkennung und Recovery (Health-Watch, Selbstheilung, Schleifenschutz) |

## Hinweise

- Render-Tool: z.&nbsp;B. [mermaid.live](https://mermaid.live) oder
  `npx @mermaid-js/mermaid-cli -i <file>.mmd -o out.<png|svg>`.
- Die Diagramme sind bewusst schlicht gehalten (nur Standard-Mermaid-Syntax),
  damit sie mit dem CI-Syntax-Check und vielen Renderern kompatibel sind.
- **Kein Produktivcode-Abgleich**: Die Diagramme sind eine Projektions-Doku;
  Abweichungen zur Laufzeit sind daher immer in docs/status.md und
  docs/evidence-index.md zuerst zu prüfen.

## Einbindung in Markdown

```mermaid
flowchart LR
  A["Beispiel"] --> B["Verweis auf die .mmd-Datei als Quelle"]
```
Für die Repo-Einbindung werden die `.mmd`-Dateien verlinkt (siehe oben), nicht
per Copy-Paste eingebettet — so bleibt eine einzige Quelle.