"""
Classes or Structs:
    EchoJob: Job that returns its own key, or fails when told to.

Purpose:
    This module checks that audio renders run one after another.
    The next track must be able to jump the queue when the player reaches a new floor.
    One broken render must not silence everything behind it.

Description:
    The tests drive a real TaskRunner and poll the queue the way the main loop does.
    Each finished job reports its key, which shows the order of the work.
    A time limit keeps a stuck queue from hanging the test run.
"""

from __future__ import annotations

import time

from aog.audio.render_queue import AudioRenderQueue
from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.concurrency.task_runner import TaskRunner


class EchoJob(BaseJob[str]):
    def __init__(self, name: str, fails: bool = False) -> None:
        self._name = name
        self._fails = fails

    @property
    def key(self) -> str:
        return self._name

    def run(self, token: CancellationToken) -> str:
        if self._fails:
            raise RuntimeError(self._name)
        return self._name


def drain(queue: AudioRenderQueue, count: int) -> list[str]:
    done: list[str] = []
    end = time.monotonic() + 5
    while len(done) < count and time.monotonic() < end:
        result = queue.poll()
        if result is not None:
            done.append(result)
        time.sleep(0.001)
    return done


def test_wanted_job_jumps_ahead_and_failures_are_skipped() -> None:
    runner = TaskRunner()
    essential = [EchoJob("a"), EchoJob("sounds")]
    jobs = [EchoJob("bad", fails=True), EchoJob("b"), EchoJob("c")]
    queue = AudioRenderQueue(runner, essential, jobs)
    queue.prioritize("c")
    queue.prioritize("unknown")
    assert drain(queue, 4) == ["a", "sounds", "c", "b"]
    assert queue.poll() is None
    runner.shutdown()
