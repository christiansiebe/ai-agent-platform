#!/usr/bin/env python3
"""Secret-/Datenschutz-Scan für das Repository.

Prüft alle textuell getrackten Dateien auf bekannte Secret-/Datenschutz-Muster.
Exit 0 = sauber, Exit 1 = Funde. Es werden NUR Muster erkannt, keine Werte
ausgegeben.

Nutzung:  python3 tests/secretscan.py
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Häufige Secret-/Privatdaten-Muster (bewusst konservativ).
PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("fine-grained-token", re.compile(r"github_pat_[A-Za-z0-9_]{20,}", re.I)),
    ("ghp-token", re.compile(r"\bghp_[A-Za-z0-9]{36,}\b")),
    ("gho/ghu-token", re.compile(r"\bgh[ou]_[A-Za-z0-9]{36,}\b")),
    ("ssh-private", re.compile(r"-----BEGIN (OPENSSH|RSA|EC|DSA) PRIVATE KEY-----")),
    ("ssh-pub", re.compile(r"\bssh-(rsa|ed25519|ecdsa) [A-Za-z0-9+/=]{40,}")),
    ("authorization", re.compile(r"(Authorization|Bearer)\s*:\s*\S{12,}", re.I)),
    ("api-key", re.compile(r"(api[_-]?key|apikey|secret)\s*[=:]\s*[\"']?[A-Za-z0-9._-]{12,}", re.I)),
    ("aws-access", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("openai-key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("priv-ip", re.compile(r"\b(192\.168\.|10\.\d{1,3}\.|\b172\.(1[6-9]|2\d|3[01])\.)")),
    ("chat-id", re.compile(r"\b[0-9a-f]{32}\b")),
]
SKIP_SUFFIXES = (".mmd",)  # Diagramme enthalten syntaktisch ähnliche IDs/Hex-Werte
SKIP_FILES = {"tests/secretscan.py"}


def scan() -> list[str]:
    findings: list[str] = []
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(".git/"):
            continue
        if f.suffix.lower() in SKIP_SUFFIXES or rel in SKIP_FILES:
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for name, rx in PATTERNS:
            if rx.search(text):
                findings.append(f"{rel}: Muster {name}")
    return findings


def main() -> int:
    findings = scan()
    if findings:
        print("SECRET-/DATENSCHUTZ-FUNDE (Datei + Muster, ohne Werte):")
        for x in findings:
            print(" -", x)
        print("Bitte Inhalte prüfen und entfernen, bevor du committest.")
        return 1
    print("OK: keine Secret-/Privatdaten-Muster gefunden.")
    return 0


if __name__ == "__main__":
    sys.exit(main())