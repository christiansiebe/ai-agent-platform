"""Isolierte, repräsentative Repräsentation der Dispatcher-Zustandslogik.

Abbildung der tatsächlich implementierten Logik aus
`/usr/local/sbin/continuous_dispatcher.py` (realer Betrieb, 2026-11-30):
Event-Queue mit `PENDING → PROCESSING → DONE/FAILED`, Backoff, ACK.

WICHTIG: Keine Kopie des Produktivcodes. Reine Zustandslogik ohne DB-/HTTP-
Abhängigkeiten, sodass die Repo-Tests ohne das Originalsystem laufen.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

RETRY_BACKOFF_S = 60
MAX_BACKOFF_S = 900


@dataclass
class DispatcherEvent:
    event_id: int
    kind: str
    conv_id: str
    status: str = "PENDING"
    attempts: int = 0
    last_error: str | None = None
    retry_before: float = 0.0
    created_at: float = field(default_factory=time.time)


class DispatcherStateMachine:
    """Pendant zur SQLite-Event-Queue des Dispatchers (nur Zustandslogik)."""

    def __init__(self):
        self._events = {}

    def add_done_event(self, kind: str, conv_id: str) -> DispatcherEvent:
        ev = DispatcherEvent(event_id=len(self._events) + 1, kind=kind, conv_id=conv_id)
        self._events[ev.event_id] = ev
        return ev

    def pending(self, now: float = None) -> list[DispatcherEvent]:
        now = now if now is not None else time.time()
        return [e for e in self._events.values()
                if e.status in ("PENDING", "FAILED") and now >= e.retry_before]

    def start_processing(self, ev: DispatcherEvent) -> None:
        ev.status = "PROCESSING"
        ev.attempts += 1

    def ack(self, ev: DispatcherEvent, lat_s: float = 0.0) -> None:
        ev.status = "DONE"
        ev.last_error = None
        ev.retry_before = 0.0
        self._latency = (ev.event_id, round(lat_s, 1))

    def fail(self, ev: DispatcherEvent, reason: str, now: float = None) -> None:
        """Fehlerpfad real: FAILED + Backoff + attempts wird DEKREMENTIERT
        (kein entwerteter Punktestand, verhindert Endlos-Loop)."""
        now = now if now is not None else time.time()
        ev.status = "FAILED"
        ev.last_error = reason[:200]
        ev.retry_before = now + min(RETRY_BACKOFF_S * (ev.attempts or 1), MAX_BACKOFF_S)
        if ev.attempts > 0:
            ev.attempts -= 1

    def cleanup_old(self, ttl_s: float = 3600.0, now: float = None) -> int:
        now = now if now is not None else time.time()
        old = [eid for eid, e in self._events.items()
               if e.status in ("DONE", "FAILED") and now - e.created_at > ttl_s]
        for eid in old:
            del self._events[eid]
        return len(old)