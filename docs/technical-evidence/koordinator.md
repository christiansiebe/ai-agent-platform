# Technischer Nachweis B: Koordinator (Groq-Kommandant)

Quelle (gelesen): `/usr/local/sbin/groq_koordinator.py` (445 Zeilen),
Timer `groq-koordinator.timer`. Stand der Code-Analyse: 2026-11-30.

## Zweck

Bewertet Agenten-Berichte per Groq und erteilt **read-only** Folgeaufträge
zurück an den Ursprungs-Chat. Kein interner Kanal, keine externen Agenten.

## Befehls-Erkennung

- System-Prompt fordert striktes JSON
  `{hat_befehl: bool, befehl: str, ziel: str, begruendung: str}`.
  `hat_befehl=false`, wenn der Bericht final ist oder kein Sinn besteht.
- Groq-Antwort wird per `json.loads` geparst; bei **Parse-Fehler** wird
  sicher `hat_befehl=false` verwendet (kein Crash, kein unkontrollierter Post).

## Validierung & Kanal-Filter

- Nur Posts, wenn `hat_befehl` **und** `befehl` vorhanden.
- **Kanal-Filter (belegt):** Verweise auf den deaktivierten ChatGPT-Kanal
  (`"chatgpt"` im Befehl) führen zu **„nicht gepostet“**.
- **noop-Cooldown:** Chats mit `hat_befehl=false` werden eine Abkühlzeit lang
  nicht erneut angefragt — keine Quota-/Prompt-Verschwendung.
- Doppel-Koordination über **Berichts-Hash**: nur veränderte Berichte werden
  erneut bewertet (kein erneuter Lauf für denselben Abschluss).

## Übergabe an nachgelagerte Komponenten

- `post_run(port, cid, text)` postet den Befehl als User-Prompt mit `run=true`
  an **genau den Ursprungs-Chat** (Quell-Routing).
- Persistenz: State-Datei (`.groq_koordinator.json`) + Log; Lock gegen
  parallele Läufe.
- Betrieb: systemd-Timer; Zusatz-Guard (`groq-koordinator-guard`) erkennt
  hängende Läufe (Log-Alter >15 min) und stößt Selbstheilung an.

## Kennzeichnung

- Mechanismus (Parse, Filter, noop-Cooldown): **im Code belegt**.
- Feldverhalten: **beobachtet** (Läufe mit `hat_befehl=true/false`, Filter-
  Treffer; groq_koordinator.log).
- Reproduzierbar: Vertrags-/Filter-Modell als Test-Harness in
  `tests/test_koordinator_contract.py`.