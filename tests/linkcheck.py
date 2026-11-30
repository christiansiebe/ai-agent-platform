#!/usr/bin/env python3
"""Markdown-Link-Check (nur relative Dateiverweise).

Prüft, dass alle relativen Links `[text](ziel)` in Markdown-Dateien auf
vorhandene Dateien im Repository verweisen. Externe Links (http/https),
E-Mail und reine Sprunganker (#...) werden ignoriert (CI ohne Netz).

Nutzung:  python3 tests/linkcheck.py      (Exit 0 = ok)
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def iter_markdown():
    return sorted(ROOT.rglob("*.md"))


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


def main() -> int:
    errors = check()
    if errors:
        print("KAPUTTE VERWEISE:")
        for e in errors:
            print(" -", e)
        return 1
    print(f"OK: {len(list(iter_markdown()))} Markdown-Dateien, alle relativen Links vorhanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())