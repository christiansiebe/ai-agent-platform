# Roadmap

Stand: 2026-11-30. Alle Punkte sind **geplant/offen**, keine Zusagen. Priorisierte
Reihenfolge nach Risiko/Wert.

## Kurzfristig (niedrig hängende, hohe Sicherheit)

- [ ] **Externe Alarmierung** bei Watchdog-Eingriffen (Push/WEBHOOK aus
  `system-health-watch` bzw. den Guard-Skripten).
- [ ] **Langzeit-Sammlung** von `agent-parallel-guard`-Daten (state.json,
  PSI/RAM über Tage) zum Nachweis der rekonstruierten Stabilisierung.
- [ ] Health-Check des agent-server gegen Timeouts robust machen (kurzer
  Socket- statt Vollresponse-Test), um Fehlalarme unter RAM-Druck zu vermeiden.

## Mittelfristig (Verifikation & Härtung)

- [~] **Umgehungs-Test-Suite** für Broker-Allowlist (Pfad-Traversal,
  Commando-Injection, nonce-Replay) und Verifier (Feld-Malformation).
  **Teil erledigt 2026-11-30:** Negativtests gegen die Referenzmodelle
  (`tests/test_security_*.py`, 49 Fälle). **Offen:** Angriffstest gegen die
  produktiven Endpunkte/nonce-Speicher (nur mit Freigabe und isoliert).
- [ ] **Prompt-Injection-Abwehrfall** für OTA/Heizung/HA-Schreiben definieren und
  durchgetestet in einer isolierten Testumgebung praktisch nachweisen.
- [ ] `net.port_open` im Broker entweder **echt implementieren** oder als
  experimentell klar deklarieren und entfernen (derzeit Dry-Run).

## Längerfristig (Produkt-/Wiederverwendbarkeits-Niveau)

- [ ] **Reproduzierbares Bereitstellungs-(Deployment-)Modul** für Dritte
  (Ansible/Terraform/Compose) — macht die Plattform außerhalb des Einzel-Boards
  nutzbar.
- [ ] Scheduler vom SHADOW- in einen Steuerungs-Modus überführen (auf Basis der
  erfassten Start-/Ende-Daten), falls Datenlage das stützt.
- [ ] Konvergenz-Konzept „Laptop ↔ Odroid“ aus dem Goal-Mandat dokumentieren
  (bidirektionaler Abgleich der besten Eigenschaften beider Hosts).
- [ ] Öffentliche API-/Contract-Spezifikation für Koordinator-/Verifier-/Broker-
  Interfaces als maschinenlesbare Schemas.