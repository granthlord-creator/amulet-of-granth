"""
Classes or Structs:
    NumberJob: Test job that returns its number, or fails for a negative one.

Purpose:
    This module checks the executor that replaces threads in the web version.
    Jobs must wait for their turn, so loading screens can show before the work starts.
    No save may be lost when the game closes.

Description:
    The tests drive a TaskRunner on a CooperativeExecutor by hand, as the web loop does.
    They cover order, failures, cancelled jobs and shutdown.
    No threads or windows are involved.
"""

from __future__ import annotations

import pytest

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.concurrency.cooperative_executor import CooperativeExecutor
from aog.concurrency.task_runner import TaskRunner


class NumberJob(BaseJob[int]):
    def __init__(self, number: int) -> None:
        self._number = number

    @property
    def key(self) -> str:
        return f"number-{self._number}"

    def run(self, token: CancellationToken) -> int:
        if self._number < 0:
            raise ValueError("negative")
        return self._number


def test_one_job_runs_per_call_in_order():
    executor = CooperativeExecutor()
    runner = TaskRunner(executor=executor)
    first, second = runner.submit(NumberJob(1)), runner.submit(NumberJob(2))
    assert not first.is_done()
    assert executor.run_next()
    assert first.is_done() and first.result() == 1 and not second.is_done()
    assert executor.run_next() and second.result() == 2
    assert not executor.run_next()


def test_a_failed_job_reports_its_error_and_a_cancelled_one_is_skipped():
    executor = CooperativeExecutor()
    runner = TaskRunner(executor=executor)
    bad, stale, good = (runner.submit(NumberJob(n)) for n in (-1, 5, 6))
    stale.cancel()
    assert executor.run_next()
    with pytest.raises(ValueError):
        bad.result()
    assert executor.run_next()
    assert good.result() == 6


def test_shutdown_finishes_waiting_jobs():
    runner = TaskRunner(executor=CooperativeExecutor())
    handle = runner.submit(NumberJob(7))
    runner.shutdown(wait=True)
    assert handle.result() == 7
    with pytest.raises(RuntimeError):
        runner.submit(NumberJob(8))
