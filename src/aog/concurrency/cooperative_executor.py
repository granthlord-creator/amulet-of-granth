"""
Classes or Structs:
    CooperativeExecutor: Executor that runs its jobs between frames instead of on threads.

Purpose:
    This module lets the game run where threads do not exist, such as in a web browser.
    Jobs still wait in line and finish later, so every loading screen works unchanged.
    One job runs per call, so the picture can refresh between two jobs.

Description:
    CooperativeExecutor is an Adapter with the concurrent.futures Executor interface.
    The main loop calls run_next once per frame, and shutdown runs whatever is still waiting.
    Everything happens on the main thread, so it needs no locks.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
from concurrent.futures import Executor, Future
from typing import Any


class CooperativeExecutor(Executor):
    def __init__(self) -> None:
        self._waiting: deque[tuple[Future[Any], Callable[[], Any]]] = deque()
        self._closed = False

    def submit(self, fn: Callable[..., Any], /, *args: Any, **kwargs: Any) -> Future[Any]:
        if self._closed:
            raise RuntimeError("cannot submit a job after shutdown")
        future: Future[Any] = Future()
        self._waiting.append((future, lambda: fn(*args, **kwargs)))
        return future

    def run_next(self) -> bool:
        """Run the oldest waiting job that was not cancelled; False when there was none."""
        while self._waiting:
            future, work = self._waiting.popleft()
            if not future.set_running_or_notify_cancel():
                continue
            try:
                future.set_result(work())
            except Exception as error:
                future.set_exception(error)
            return True
        return False

    def shutdown(self, wait: bool = True, *, cancel_futures: bool = False) -> None:
        self._closed = True
        if cancel_futures:
            for future, _ in self._waiting:
                future.cancel()
        while self.run_next():
            pass
