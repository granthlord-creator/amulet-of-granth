"""
Classes or Structs:
    None

Purpose:
    This package holds every helper the game uses to run work in the background.
    Other packages reuse these helpers instead of creating raw threads.
    It keeps the rule that workers compute and the main thread applies in one place.

Description:
    The module re-exports the task runner, task handles, jobs and cancellation tokens.
    It also re-exports the result queue and the seeded random number helper.
    All of these are thread-safe and hold no game state of their own.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.concurrency.result_queue import ResultQueue
from aog.concurrency.seeded_rng import derive_rng
from aog.concurrency.task_handle import TaskHandle
from aog.concurrency.task_runner import TaskRunner

__all__ = [
    "BaseJob",
    "CancellationToken",
    "ResultQueue",
    "TaskHandle",
    "TaskRunner",
    "derive_rng",
]
