"""
Classes or Structs:
    TaskHandle: Wrapper around a Future that the main loop polls each frame.

Purpose:
    This module gives callers a small, safe view of a submitted job.
    The main loop must never block on a worker, so it polls instead of waiting.
    The handle also lets its owner cancel work whose result has gone stale.

Description:
    TaskHandle wraps a concurrent.futures Future together with its CancellationToken.
    The is_done and result methods read the future without blocking when it is finished.
    Calling cancel sets the token and also cancels the future if it has not started.
"""

from __future__ import annotations

from concurrent.futures import Future
from typing import Generic, TypeVar

from aog.concurrency.cancellation_token import CancellationToken

T = TypeVar("T")


class TaskHandle(Generic[T]):
    """Non-blocking view of a job submitted to the TaskRunner."""

    def __init__(self, future: Future[T], token: CancellationToken) -> None:
        self._future = future
        self._token = token

    def is_done(self) -> bool:
        return self._future.done()

    def result(self) -> T:
        """The job's result; re-raises the job's exception if it failed."""
        return self._future.result()

    def wait(self, timeout: float | None = None) -> T:
        return self._future.result(timeout=timeout)

    def cancel(self) -> None:
        self._token.cancel()
        self._future.cancel()

    def is_cancelled(self) -> bool:
        return self._token.is_cancelled()
