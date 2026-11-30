"""Tests für das Ressourcen-Modell (isolierte, reine Logik)."""

from resource_model import acquire, run_limit_line, zustand


def test_zustand_normal_warning_critical():
    assert zustand(800.0, 10.0, 2, 14) == "normal"
    assert zustand(450.0, 10.0, 2, 14) == "warning"
    assert zustand(300.0, 10.0, 2, 14) == "critical"


def test_zustand_hard_bei_limit_oder_ramknapp():
    assert zustand(800.0, 10.0, 14, 14) == "hard"
    assert zustand(80.0, 10.0, 2, 14) == "hard"          # unter min_avail
    assert zustand(800.0, 80.0, 2, 14) == "psi_drossel"  # PSI-Drossel


def test_acquire_slot_frei():
    ok, reason = acquire(800.0, 2, 14)
    assert ok is True


def test_acquire_hard_limit():
    ok, reason = acquire(800.0, 14, 14)
    assert ok is False and "hard-limit" in reason


def test_acquire_ram_knapp():
    ok, reason = acquire(80.0, 2, 14)
    assert ok is False and "RAM zu knapp" in reason


def test_run_limit_format():
    line = run_limit_line(14, 1, 4, 0.0, 1293.0)
    assert "limit=14" in line and "in_use=1" in line and "avail=1293" in line