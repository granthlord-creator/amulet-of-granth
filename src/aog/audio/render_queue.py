"""
Classes or Structs:
    AudioRenderQueue: Feeds audio render jobs to the TaskRunner one at a time.

Purpose:
    This module stops the long audio renders from taking every background worker.
    One worker always stays free for loading, saving and peeking into the future.
    The music the player needs next can jump ahead of other music, but never ahead of sound effects.

Description:
    AudioRenderQueue is a small job queue that submits the next BaseJob once the last one is done.
    The poll method never blocks, and a failed job is logged and skipped.
    It is used on the main thread by the AudioService, while the jobs run on worker threads.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Any

from aog.concurrency.base_job import BaseJob
from aog.concurrency.task_handle import TaskHandle
from aog.concurrency.task_runner import TaskRunner

logger = logging.getLogger(__name__)


class AudioRenderQueue:
    def __init__(
        self,
        runner: TaskRunner,
        essential: Iterable[BaseJob[Any]],
        jobs: Iterable[BaseJob[Any]],
    ) -> None:
        self._runner = runner
        self._essential = list(essential)
        self._waiting = list(jobs)
        self._running: BaseJob[Any] | None = None
        self._handle: TaskHandle[Any] | None = None
        self._submit_next()

    def prioritize(self, key: str) -> None:
        """Run the job with this key next, once the essential jobs are done."""
        self._waiting.sort(key=lambda job: job.key != key)

    def poll(self) -> Any | None:
        """The result of a job that just finished, or None while there is nothing new."""
        if self._handle is None or not self._handle.is_done():
            return None
        handle, job = self._handle, self._running
        self._submit_next()
        try:
            return handle.result()
        except Exception:
            logger.exception("audio job %s failed", job.key if job else "?")
            return None

    def cancel(self) -> None:
        self._essential.clear()
        self._waiting.clear()
        if self._handle is not None:
            self._handle.cancel()

    def _submit_next(self) -> None:
        line = self._essential or self._waiting
        self._running = line.pop(0) if line else None
        self._handle = self._runner.submit(self._running) if self._running else None
