#!/usr/bin/env python3
"""Markdown-Link-Check (nur relative Dateiverweise).

Prüft, dass alle relativen Links `[text](ziel)` in Markdown-Dateien auf
vorhandene Dateien im Repository verweisen. Zusätzlich werden "Code-Referenzen"
in Backticks (`...`) geprüft, wenn sie wie relative Pfade aussehen — dadurch
werden konsistente Dateinamen auch dann abgesichert, wenn sie nicht als
Markdown-Link geschrieben sind (z. B. `tests/test_koordinator_model.py`).
Externe Links (http/https) und reine Sprunganker (#...) werden ignoriert.

Nutzung:  python3 tests/linkcheck.py      (Exit 0 = ok)
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
CODE_RE = re.compile(r"`([^`]+)`")
SUFFIXES = (".py", ".sh", ".yml", ".yaml", ".toml", ".json", ".mmd", ".md", ".txt")


def iter_markdown():
    return sorted(ROOT.rglob("*.md"))


def _strip_code_blocks(text: str) -> str:
    """Entfernt gefenced Code-Bloecke, damit deren Inhalt nicht als Referenz gilt."""
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def check() -> list[str]:
    errors: list[str] = []
    for f in iter_markdown():
        text = f.read_text(encoding="utf-8", errors="replace")
        for m in LINK_RE.finditer(text):
            target = m.group(1).split("#", 1)[0].strip()
            if not target:
                continue
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            target = target.strip("\"").strip("<>")
            if not target:
                continue
            p = (f.parent / target).resolve()
            if not p.exists():
                errors.append(f"{f.relative_to(ROOT)}: fehlender Link -> {target}")
    return errors


def check_code_refs() -> list[str]:
    """Prüft Backtick-Referenzen gegen das Repo, wenn sie eindeutig relativ sind.

    Konservativ: geprüft wird nur, wenn `ref` mit einem tatsächlich im Repo
    existierenden Verzeichnis beginnt und wie ein Dateipfad aussieht (keine
    Leerzeichen, keine Wildcards, kein absoluter/Systempfad). Damit werden echte
    Namens-Diskrepanzen (z. B. `tests/test_koordinator_model.py` vs. existierende
    Datei) gefunden, ohne Shell-Ausdrücke oder Systempfade als Fehler zu melden.
    """
    errors: list[str] = []
    for f in iter_markdown():
        text = _strip_code_blocks(f.read_text(encoding="utf-8", errors="replace"))
        for m in CODE_RE.finditer(text):
            ref = m.group(1).strip()
            if len(ref) > 200 or not ref:
                continue
            if "\n" in ref or "\t" in ref or " " in ref or "*" in ref or "?" in ref:
                continue
            if ref.startswith(("/", "~", ".", "@")):
                continue
            head = ref.split("/", 1)[0]
            if not (ROOT / head).exists():
                continue  # kein Repo-Präfix → unklar (z. B. Systemdatei)
            p = ROOT / ref
            if not p.exists():
                errors.append(f"{f.relative_to(ROOT)}: fehlende Codelang-Referenz -> {ref}")
    return errors


def main() -> int:
    errors = check() + check_code_refs()
    if errors:
        print("KAPUTTE VERWEISE:")
        for e in errors:
            print(" -", e)
        return 1
    md_count = len(list(iter_markdown()))
    print(f"OK: {md_count} Markdown-Dateien, alle relativen Links und Codelang-Referenzen vorhanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())