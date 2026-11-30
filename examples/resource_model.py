"""Isolierte, repräsentative Repräsentation der Ressourcen-Logik.

Abbildung der tatsächlich implementierten Entscheidungslogik aus
`/mnt/ssd/agent-parallel-bench/guard/guard.py` (rekonstruiert 2026-11-30):
Zustand aus RAM/PSI, `acquire`-Entscheidung.

WICHTIG: Keine Kopie des Produktivcodes; keine /proc-Abhängigkeiten. Reine
Schwellen- und Entscheidungslogik für die Repo-Tests.
"""

from __future__ import annotations

WARNING_AVAIL_MB = 500.0
CRITICAL_AVAIL_MB = 350.0
PSI_MEM_SOME_HARD = 75.0


def zustand(avail_mb: float, psi_mem_some: float, running: int, hard_limit: int,
            min_avail_mb: float = 120.0) -> str:
    """Bildet den Ressourcen-Zustand so ab, wie der reale Guard entscheidet."""
    if running >= hard_limit or avail_mb < min_avail_mb:
        return "hard"
    if avail_mb < CRITICAL_AVAIL_MB:
        return "critical"
    if psi_mem_some > PSI_MEM_SOME_HARD:
        return "psi_drossel"
    if avail_mb < WARNING_AVAIL_MB:
        return "warning"
    return "normal"


def acquire(avail_mb: float, running: int, hard_limit: int, min_avail_mb: float = 120.0) -> tuple[bool, str]:
    """Slot-Entscheidung: `guardctl.py acquire`-Verhalten (Exit 0 / Fehlmeldung)."""
    if running >= hard_limit:
        return False, f"hard-limit erreicht ({running}/{hard_limit})"
    if avail_mb < min_avail_mb:
        return False, f"RAM zu knapp (avail {avail_mb:.0f}MB < {min_avail_mb:.0f}MB)"
    return True, "ok"


def run_limit_line(limit: int, running: int, auto_quota: int, psi_some: float,
                   avail_mb: float) -> str:
    """Format der realen Laufzeitdatei: `k=v`-Tokens (vom Koordinator parsiert)."""
    return (f"limit={limit} in_use={running} auto_quota={auto_quota} "
            f"psi={psi_some:.1f} avail={avail_mb:.0f}")