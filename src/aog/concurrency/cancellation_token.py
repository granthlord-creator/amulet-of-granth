"""
Classes or Structs:
    CancellationToken: Thread-safe flag a job checks to stop early.

Purpose:
    This module lets the main thread tell a running job that its result is no longer wanted.
    A peek simulation becomes stale the moment the player acts again.
    Stopping such work early saves time on the worker pool.

Description:
    CancellationToken wraps a threading Event that is set by cancel.
    Jobs call is_cancelled inside loops and return early when it is true.
    Cancellation is cooperative, so a job is never interrupted in the middle of a step.
"""

from __future__ import annotations

import threading


class CancellationToken:
    """Cooperative cancellation flag shared by a job and its owner."""

    def __init__(self) -> None:
        self._event = threading.Event()

    def cancel(self) -> None:
        self._event.set()

    def is_cancelled(self) -> bool:
        return self._event.is_set()
