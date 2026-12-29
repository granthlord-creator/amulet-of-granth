"""
Classes or Structs:
    TaskRunner: Owner of the worker thread pool that runs background jobs.

Purpose:
    This module is the only place in the game that creates worker threads.
    World generation, save files and future peeks all run through it.
    Keeping one pool makes shutdown simple and stops threads from leaking.

Description:
    TaskRunner wraps a ThreadPoolExecutor, or an injected Executor where threads do not exist.
    The submit method gives each job a fresh CancellationToken and returns a TaskHandle.
    The shutdown method waits for pending work, so a save in flight is finished before exit.
"""

from __future__ import annotations

import logging
from concurrent.futures import Executor, ThreadPoolExecutor
from typing import TypeVar

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.concurrency.task_handle import TaskHandle

logger = logging.getLogger(__name__)

T = TypeVar("T")


class TaskRunner:
    """Runs BaseJob objects on a small thread pool, or on the executor it is given."""

    def __init__(self, max_workers: int = 2, executor: Executor | None = None) -> None:
        self._executor = executor or ThreadPoolExecutor(
            max_workers=max_workers, thread_name_prefix="aog-worker"
        )

    def submit(self, job: BaseJob[T]) -> TaskHandle[T]:
        token = CancellationToken()
        logger.debug("submit job %s", job.key)
        future = self._executor.submit(job.run, token)
        return TaskHandle(future, token)

    def shutdown(self, wait: bool = True) -> None:
        self._executor.shutdown(wait=wait, cancel_futures=not wait)
