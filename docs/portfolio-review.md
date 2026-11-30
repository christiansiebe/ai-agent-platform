# Portfolio- und Projektqualitäts-Review (Arbeitspaket E)

Stand: 2026-11-30. Selbsteinschätzung aus der Perspektive eines
AI-Platform-Engineering-Teams und eines technischen Recruiters. Bewertung
stützt sich ausschließlich auf Belege im Repo und auf gegenverifizierte
Systemzustände am Referenzsystem.

## Beurteilte Dimensionen (Kurznoten)

| Dimension | Note | Begründung (Beleg) |
|---|---|---|
| Technische Glaubwürdigkeit | stark | Reale Systemzustände belegt (docs/evidence-index.md), keine erfundenen Claims; „belegt vs. beobachtet vs. offen“ durchgängig getrennt |
| Architekturqualität | stark | Klare Trennung Koordination (Groq) ↔ Ausführung (Agent), Verifier/Broker getrennt; 7 Diagramme + ADR-0001..0007 |
| Sicherheitskonzept | gut, mit Lücken | Verifier/Broker als echte Benutzer-/Prozessgrenzen; 49 Negativtests gegen die Referenzmodelle belegen die Mechanismen; **offen:** Angriffstest gegen die produktiven Verifier-/Broker-Endpunkte, Prompt-Injection-Nachweis, `net.port_open` dry-run (roadmap) |
| Testbarkeit | gut | 85 Tests (49 davon Security-Negativtests gegen die Referenzmodelle) + dependency-freier Runner; CI grün; **offen:** Angriffstest gegen die produktiven Komponenten |
| Reproduzierbarkeit | gut | Klon + Testlauf verifiziert (siehe reproduzierbarkeits-Nachweis in Paket C); KEINE externen Geheimnisse nötig |
| Observability | mittel | Dashboard, Log-Dateien benannt; kein Instrumentierungs-/Metrik-Konzept öffentlich dokumentiert |
| Zuverlässigkeit | gut | Watchdog-Stufen, Busy/Idle-Logik, Wiederholungs-Schutz dokumentiert; Guard-Reihe noch Langzeit offen |
| Dokumentationsqualität | sehr gut | Strukturiert, entscheidungsbasiert (ADRs), ehrliche Trennung real/Gesamt; deutschsprachig (Zielpublikum beachten) |
| Technische Entscheidungen | sehr gut | ADR-Format mit Kontext/Entscheidung/Konsequenz/Nachweis |

## Stärken (hervorhebenswert)

1. **Belegkultur:** Jede Kernaussage zeigt Belegort (Datei, Log, Befehl). Das ist
   bei KI-Plattform-Portfolios selten und ein starkes Recruiting-Signal.
2. **Echte Sicherheitstrennung:** Verifier/Broker laufen unter eigenen
   Dienst-Usern mit Unix-Socket-Berechtigungen; der Broker erzwingt Allowlist
   und nonce-Schutz — technisch, nicht per Prompt.
3. **Ehrliche Grenzziehung:** „Produktiv vs. Referenzmodell vs. geplant vs.
   offen“ wird explizit gemacht (docs/implementation-status.md); System-Prompt
   wird klar NICHT als Sicherheitsgrenze verkauft.
4. **Reproduzierbarkeit ohne Secrets:** Klon + `python3 tests/runtests.py`
   laufen ohne Token, Netz oder Odroid.

## Konkrete Verbesserungen (priorisiert)

- **P1 — Security-Negativtests gegen die Referenzmodelle** — **erledigt**
  (Commit `c6aca64`): 49 reproduzierbare Negativtests (Allowlist/HMAC/nonce/Pfad/
  Injection/Port) laufen in CI gegen die `examples/`-Referenzmodelle.
  **Weiter offen:** Angriffstest gegen die **produktiven** Verifier-/Broker-
  Endpunkte am Referenzsystem — der Roadmap-Punkt „Umgehungs-Tests“ ist damit
  nur teilweise erledigt.
- **P1 — `implementation-status.md` pflegen** und im README verlinken (klares
  Signal: „wir wissen, was real ist“).
- **P2 — Observability-Abschnitt**: Ein kompakter docs/observability.md, der
  Log-Pfade, Dashboard und künftige Metriken beschreibt.
- **P2 — Englische Kurzfassung** des READMEs (Zielpublikum international);
  Header-Daten in Tabellen neutral (Datumsspalte).
- **P3 — Kennzahlen** („3× Failover selbsterholt, 0 verlorene Aufträge in
  Beobachtungsfenster X“) nur mit belegten Zeiträumen ergänzen — bewusst
  konservativ bleiben.

## Umgang mit dieser Datei

Bewertungen sind Momentaufnahmen; Verbesserungen wandern als TaskItems in die
Basispflege. Keine Noten „verifizieren“ — sie sind Qualitätsurteile.