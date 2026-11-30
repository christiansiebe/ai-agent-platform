# ADR-0007: Tatsächliche Sicherheitsgrenzen

- **Status:** Akzeptiert (mit dokumentierten offenen Punkten)
- **Datum:** laufender Betrieb; Dokumentation 2026-11-30
- **Kennzeichnung:** Konzept/Steuerung durch Betreiber; Implementierung durch KI-Agenten

## Kontext

Der Betrieb erzwingt einen **read-only-Zwang** für produktive Themen. Eine
reine Verhaltens-Regel im LLM-System-Prompt ist keine technische Grenze.
Es braucht eine Architektur, in der ein entgleister Agent **real** keinen
privilegierten Zugriff erhält.

## Entscheidung

Mehrere unabhängige Ebenen, deren **tatsächliche** Wirkung im Code belegt ist:

1. **Benutzertrennung:** Verifier (`ohverify`) und Broker (`ohbroker`) laufen
   als eigene Benutzer, verweigern Start als root; Agenten sind unprivilegiert.
2. **Berechtigungsbroker mit Allowlist:** erlaubt ausschließlich freigegebene
   Units/Pakete/Pfade, **kein** `shell=True`; nonce-Replay-Schutz; alles wird
   protokolliert.
3. **Ausführungs-Filter im Koordinator:** Kanal-Filter (z.&nbsp;B. veralteter
   ChatGPT-Kanal) und read-only-Auftragskontrakt.
4. **Keine blinde Verlass-auf-Prompt:** die Grenze ist die `Berechtigungs-/
   Benutzer-Trennung`, nicht der Prompt.

## Konsequenzen

- **Vorteil:** reale, belegbare Grenze bei OTA-/Heizungs-/HA-Schreib-Szenarien
  durch Prozess-/Benutzertrennung.
- **Nachteil / offen:** **Umgehungs-Pfade der Allowlist wurden noch nicht
  systematisch durchgetestet** (Pfad-Traversal, Argument-Injection,
  nonce-Replay). Bis dahin gilt der Broker als Kontroll-Ebene, nicht als
  garantierte Sicherheitsgrenze (docs/security-model.md, docs/testing.md,
  docs/reliability.md).

## Beziehung

Liefert die technische Basis des read-only-Zwangs (docs/verification.md).