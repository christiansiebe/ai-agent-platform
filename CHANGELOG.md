# Changelog

Alle wesentlichen Änderungen an diesem Repository werden hier dokumentiert.
Format angelehnt an [Keep a Changelog](https://keepachangelog.com/).
Datumsangaben beziehen sich auf die System-/Erfassungszeit.

## [Unreleased]

- CI-Testumgebung (GitHub Actions) und isolierte Test-Harnesses (geplant in
  dieser Working-Session).

## [0.1.0] – 2026-11-30

Erste öffentliche Veröffentlichung dieser Dokumentation.

### Added

- README mit Projektbeschreibung, Architekturübersicht und Statuskennzeichnung.
- `docs/`: Architektur, Agenten, Orchestrierung, Verifikation, Ressourcen,
  Technologie-Stack, Status, Evidence-Index.
- `architecture/`: bereinigte Architekturübersicht.
- Korrekte Beschreibung des Dateisystems (SSD = **ext4**).

### Changed

- Präzisierung „System-Prompt = Verhaltensregel, keine technische
  Sicherheitsgrenze“ in der Read-only-Dokumentation.
- Verifier- und Broker-Darstellung auf belegte technische Trennungsmerkmale
  korrigiert (eigener User, Keys, Unix-Socket, HMAC, nonce-Schutz).

### Transparency

- Dieses Repository enthält **keinen** Produktivcode, keine Secrets, keine
  Chat-Verläufe und keine Logdumps. Veröffentlichte Beispiele sind isolierte
  Repräsentationen der realen Schnittstellen.