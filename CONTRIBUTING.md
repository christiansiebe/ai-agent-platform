# Mitwirken (Contributing)

Dieses Repository dokumentiert eine **laufende, betriebsspezifische
KI-Agentenplattform**. Es ist keine typische Open-Source-Codebasis für Dritte.
Bevor du Änderungen einreichst, beachte:

## Grundsätze

1. **Nur Belegtes.** Schreibe keine Aussagen, die nicht durch eine belegbare
   Quelle (Code, Lauf, Log, messbares Ergebnis) gestützt werden. Jede
   Statuskennzeichnung (produktiv/getestet/experimentell/geplant/nicht
   verifiziert) muss nachvollziehbar sein.
2. **Keine Secrets.** Keine Tokens, Keys, Passwörter, privaten IP-Adressen,
   privaten Hostnamen, Chat-Verläufe, vollständigen Datenbanken oder Logs.
3. **Keine Firmware/Projekte aus anderen Repositories** (insbesondere keine
   ESP32-IR-Inhalte) hier hineinkopieren.
4. **KI-generierter Code ehrlich kennzeichnen.** Wenn beispielhafte Snippets
   von einem KI-Agenten erzeugt wurden, ist das im Kontext zu vermerken.

## Ablauf

1. Issue/Absicht beschreiben (was, warum, welcher Beleg).
2. Branch erstellen, Änderungen in sinnvollen, kleinen Commits.
3. Vor jedem Commit lokal die Prüfungen aus `tests/` und den Secret-Scan laufen
   lassen (siehe [docs/testing.md](docs/testing.md)).
4. Pull Request mit Bezug auf die Belegquelle (Pfad/Log) öffnen.

## Definition of Done

- [ ] Jede neue technische Aussage hat einen Nachweis.
- [ ] Keine Secrets / privaten Daten enthalten.
- [ ] `tests/` und Secret-Scan grün.
- [ ] Statuskennzeichnungen stimmen mit dem Dokument überein.