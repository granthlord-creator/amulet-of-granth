"""
Classes or Structs:
    PeekService: Keeps an up-to-date future preview by running simulations in the background.

Purpose:
    This module gives the interface a peek preview without ever blocking a frame.
    It starts a new simulation whenever the timeline changes and caches the finished result.
    Previews for an outdated revision are cancelled or discarded.

Description:
    PeekService copies the live world on the main thread and submits a FutureSimulationJob to the
    TaskRunner.
    The latest method polls the pending TaskHandle and returns the newest preview matching the
    revision.
    Only the main thread calls it, so its fields need no lock.
"""

from __future__ import annotations

import logging

from aog.concurrency.task_handle import TaskHandle
from aog.concurrency.task_runner import TaskRunner
from aog.timeline.future_preview import FuturePreview
from aog.timeline.future_simulation_job import FutureSimulationJob
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.timeline import Timeline

logger = logging.getLogger(__name__)


class PeekService:
    def __init__(self, runner: TaskRunner, simulator: FutureSimulator) -> None:
        self._runner = runner
        self._simulator = simulator
        self._pending: TaskHandle[FuturePreview] | None = None
        self._pending_key: tuple[int, int] | None = None
        self._ready: FuturePreview | None = None

    def latest(self, timeline: Timeline) -> FuturePreview | None:
        """The preview for the timeline's current revision, or None while it is computing."""
        key = (timeline.revision, timeline.peek_turns)
        if self._ready is not None and (self._ready.revision, self._ready.turns) == key:
            return self._ready
        if self._pending is not None and self._pending_key == key:
            if not self._pending.is_done():
                return None
            self._ready, self._pending = self._pending.result(), None
            return self._ready
        self._start(timeline, key)
        return None

    def _start(self, timeline: Timeline, key: tuple[int, int]) -> None:
        if self._pending is not None:
            self._pending.cancel()
        job = FutureSimulationJob(self._simulator, timeline.future_world(), key[1], key[0])
        self._pending, self._pending_key = self._runner.submit(job), key
