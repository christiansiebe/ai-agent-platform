"""Negativtests: Resource-Guard — Verweigerung ohne freien Slot/Berechtigung.

Der Resource-Guard ist die Ressourcen-Schranke (RAM/PSI/Run-Limit): Er
bewilligt einen Run-Slot nur, wenn weder das harte Run-Limit
(Entitlement) noch der minimale RAM-Puffer verletzt ist. Diese Negativtests
belegen die Verweigerungsfälle (hard-limit, RAM-knapp, Notlage) und grenzen
ab, dass eine hohe RAM-Reserve allein KEINEN Slot über das Limit hinaus
verschafft. Läuft ohne Netz/root/Produktiv-Ressourcen.
"""

from resource_model import acquire, run_limit_line, zustand


def test_acquire_hard_limit_verweigert_den_slot():
    """running >= hard_limit -> Verweigerung, auch bei reichlich RAM."""
    ok, reason = acquire(avail_mb=5000.0, running=14, hard_limit=14)
    assert ok is False
    assert "hard-limit" in reason


def test_acquire_ram_knapp_verweigert_den_slot():
    """avail < min_avail -> Verweigerung, auch wenn Limit nicht erreicht."""
    ok, reason = acquire(avail_mb=100.0, running=2, hard_limit=14)
    assert ok is False
    assert "RAM zu knapp" in reason


def test_acquire_hard_limit_hat_vorrang_vor_ram():
    """Beide Bedrohungen zugleich -> harte Verweigerung meldet das Limit zuerst."""
    ok, reason = acquire(avail_mb=100.0, running=14, hard_limit=14)
    assert ok is False
    assert "hard-limit" in reason


def test_zustand_notlage_hart():
    assert zustand(avail_mb=80.0, psi_mem_some=0.0, running=2, hard_limit=14) == "hard"
    assert zustand(avail_mb=2000.0, psi_mem_some=0.0, running=14, hard_limit=14) == "hard"


def test_zustand_kein_slot_bei_psi_drossel_oder_warning():
    """Drossel-Stufen verhindern eine mechanische Vollauslastung."""
    assert zustand(avail_mb=800.0, psi_mem_some=90.0, running=2, hard_limit=14) == "psi_drossel"
    assert zustand(avail_mb=450.0, psi_mem_some=5.0, running=2, hard_limit=14) == "warning"


def test_run_limit_format_kein_zustands_leak():
    """Laufzeitdatei enthält nur k=v-Tokens ohne interne Struktur-/Pfad-Daten."""
    line = run_limit_line(limit=14, running=1, auto_quota=4, psi_some=12.5, avail_mb=1293.0)
    assert "/" not in line
    tokens = line.split()
    assert all("=" in t for t in tokens)
    assert any(t == "limit=14" for t in tokens)