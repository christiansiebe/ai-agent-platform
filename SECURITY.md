# Sicherheit (Security)

## Verantwortliches Melden

Dieses Repository beschreibt eine private, laufende Plattform. Sicherheitsrelevante
Fundstellen (z.&nbsp;B. Schwächen in der Allowlist- oder Verifier-Beschreibung,
Probleme im Sicherheitsmodell) bitte **privat** melden und **keine** Details in
öffentlichen Issues veröffentlichen, solange die betroffene Stelle nicht
aktualisiert ist.

Kontaktweg: privater GitHub-Upload an den Eigentümer (Repository-Settings →
Security Advisories) oder direkte Nachricht an den Betreiber.

## Was hier gilt

- **Niemals Secrets in dieses Repository committen.** Keine Tokens, API-Keys,
  Passwörter, privaten Schlüssel, privaten IP-Adressen, privaten Hostnamen,
  Chat-Verläufe, vollständige Datenbanken oder Produktionslogs.
- Veröffentlichte Beispiele sind **isolierte Repräsentationen** der realen
  Schnittstellen; sie enthalten keine Verbindungsdaten zum realen System.
- Die **tatsächlichen** Sicherheitsgrenzen der Plattform stehen in
  [docs/security-model.md](docs/security-model.md) inkl. bekannter Grenzen
  (z.&nbsp;B. kein durchgetesteter Prompt-Injection-Abwehrfall für OTA/Heizung;
  heutige Grenze = Benutzer-/Berechtigungstrennung).

## Bekannte Grenzen (Stand 2026-11-30)

1. Ein LLM-System-Prompt ist **keine** technische Sicherheitsgrenze.
2. Der `oh-broker` erlaubt nur allowlistete Aktionen — Umgehungs-Pfade wurden
   bisher **nicht** systematisch durchgetestet (siehe docs/testing.md).
3. `net.port_open` im Broker ist derzeit ein **Dry-Run** (keine reale
   Regelanwendung) — als experimentell markiert.
4. Externe Alarmierung bei Watchdog-Eingriffen ist nicht eingerichtet.