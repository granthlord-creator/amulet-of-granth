"""
Classes or Structs:
    None

Purpose:
    This module tests that peeking the future works from a worker thread.
    The interface must never wait, so the first request returns nothing while the job runs.
    The finished preview must equal the synchronous one, so threads never change results.

Description:
    Tests use a real TaskRunner and poll the PeekService until the preview arrives.
    The background result is compared with Timeline.peek computed on the test thread.
    A new turn must make the service start a fresh simulation.
"""

from __future__ import annotations

import time

from aog.concurrency.task_runner import TaskRunner
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.peek_service import PeekService


def _wait_for(service, timeline):
    for _ in range(500):
        preview = service.latest(timeline)
        if preview is not None:
            return preview
        time.sleep(0.01)
    raise AssertionError("peek never finished")


def test_background_peek_matches_synchronous_peek(kit):
    runner = TaskRunner()
    try:
        tl = kit.timeline(21)
        kit.play(tl, 20)
        service = PeekService(runner, FutureSimulator(kit.rules))
        preview = _wait_for(service, tl)
        assert preview == tl.peek()
        kit.step(tl, "wait")
        assert _wait_for(service, tl).revision == tl.revision
    finally:
        runner.shutdown()
