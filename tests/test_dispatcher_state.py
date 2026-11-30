"""Tests für das Dispatcher-Zustandsmodell (isolierte, reine Logik)."""

import time

from dispatcher_state import DispatcherStateMachine


def test_done_event_wird_pending():
    m = DispatcherStateMachine()
    ev = m.add_done_event("agent_done", "conv-1")
    assert ev.status == "PENDING" and ev.event_id == 1
    assert m.pending(now=0.0) == [ev]


def test_erfolgreiche_verarbeitung_acked():
    m = DispatcherStateMachine()
    ev = m.add_done_event("agent_done", "conv-1")
    m.start_processing(ev)
    m.ack(ev, lat_s=1.5)
    assert ev.status == "DONE" and ev.last_error is None
    assert m.pending(now=9999.0) == []


def test_fehler_mit_backoff_und_attempts_dekrement():
    m = DispatcherStateMachine()
    ev = m.add_done_event("agent_done", "conv-1")
    m.start_processing(ev)          # attempts -> 1
    m.fail(ev, "resume blocked", now=100.0)
    assert ev.status == "FAILED"
    assert ev.last_error == "resume blocked"
    assert ev.retry_before > 100.0
    assert ev.attempts == 0          # dekrementiert (kein Endlos-Punktestand)


def test_failed_wird_nach_backoff_wieder_aufgegriffen():
    m = DispatcherStateMachine()
    ev = m.add_done_event("agent_done", "conv-1")
    m.start_processing(ev)
    m.fail(ev, "boom", now=0.0)
    assert len(m.pending(now=1.0)) == 0          # Backoff greift
    assert len(m.pending(now=ev.retry_before + 1)) == 1  # danach wieder pending


def test_cleanup_alter_events():
    m = DispatcherStateMachine()
    ev = m.add_done_event("agent_done", "conv-1")
    m.ack(ev)
    ev.created_at = 0.0
    assert m.cleanup_old(ttl_s=100.0, now=1000.0) == 1
    assert len(m._events) == 0