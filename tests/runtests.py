#!/usr/bin/env python3
"""Dependency-freier Test-Runner für lokale Läufe ohne pytest/pip.

CI nutzt pytest (`python3 -m pytest tests/ -q`); auf Systemen ohne pytest
(oder ohne pip) können die identischen Testfunktionen hiermit ausgeführt werden:

    python3 tests/runtests.py            # Exit 0 = alle Tests bestanden
"""
from __future__ import annotations

import importlib
import pathlib
import sys
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))  # conftest-Pendant


def discover(root: pathlib.Path) -> list:
    return sorted(p for p in root.glob("test_*.py") if p.is_file())


def main() -> int:
    total = failed = 0
    for mod_path in discover(pathlib.Path(__file__).parent):
        mod = importlib.import_module(mod_path.stem)
        for name in sorted(dir(mod)):
            if not name.startswith("test_"):
                continue
            fn = getattr(mod, name)
            if not callable(fn):
                continue
            total += 1
            try:
                fn()
            except Exception:  # noqa: BLE001
                failed += 1
                print(f"FEHLER: {mod_path.stem}.{name}")
                traceback.print_exc()
    if failed:
        print(f"\n{total - failed}/{total} Tests ok, {failed} fehlgeschlagen.")
        return 1
    print(f"\nOK: {total} Tests bestanden (ohne pytest).")
    return 0


if __name__ == "__main__":
    sys.exit(main())