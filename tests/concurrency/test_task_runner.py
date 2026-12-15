"""
Classes or Structs:
    EchoJob: Tiny job returning a value computed from its own seeded random stream.

Purpose:
    This module tests the TaskRunner that carries all background work.
    Jobs must return their results through a TaskHandle without blocking the caller.
    Seeded jobs must give the same answer whatever thread runs them.

Description:
    EchoJob draws a number from derive_rng so results depend only on its seed.
    Several jobs are submitted at once and waited on through their handles.
    The runner is shut down at the end so no worker threads leak.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.concurrency.seeded_rng import derive_rng
from aog.concurrency.task_runner import TaskRunner


class EchoJob(BaseJob[int]):
    def __init__(self, seed: int) -> None:
        self._seed = seed

    @property
    def key(self) -> str:
        return f"echo-{self._seed}"

    def run(self, token: CancellationToken) -> int:
        return derive_rng(self._seed, "echo").randrange(1_000_000)


def test_jobs_are_deterministic_across_threads():
    runner = TaskRunner(max_workers=4)
    try:
        first = [runner.submit(EchoJob(seed)) for seed in range(8)]
        second = [runner.submit(EchoJob(seed)) for seed in reversed(range(8))]
        assert [h.wait(5) for h in first] == [h.wait(5) for h in reversed(second)]
        assert all(handle.is_done() for handle in first)
    finally:
        runner.shutdown()
