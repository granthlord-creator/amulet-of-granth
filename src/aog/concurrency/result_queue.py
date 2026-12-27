"""
Classes or Structs:
    ResultQueue: Thread-safe queue that the main loop drains a few items at a time.

Purpose:
    This module carries values from worker threads back to the main thread.
    The main thread must apply every change itself, so results wait here until it is ready.
    Draining in small batches keeps a frame from stalling when many results arrive.

Description:
    ResultQueue wraps queue.SimpleQueue, which is safe for many producers.
    The put method can be called from any thread.
    The drain method is called on the main thread and returns items in arrival order.
"""

from __future__ import annotations

import queue
from typing import Generic, TypeVar

T = TypeVar("T")


class ResultQueue(Generic[T]):
    """Many producers, one consumer that drains it every frame."""

    def __init__(self) -> None:
        self._queue: queue.SimpleQueue[T] = queue.SimpleQueue()

    def put(self, item: T) -> None:
        self._queue.put(item)

    def drain(self, max_items: int = 64) -> list[T]:
        items: list[T] = []
        while len(items) < max_items:
            try:
                items.append(self._queue.get_nowait())
            except queue.Empty:
                break
        return items
