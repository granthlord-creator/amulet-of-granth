"""
Classes or Structs:
    BaseJob: Abstract unit of background work that returns one immutable result.

Purpose:
    This module defines what a background job looks like to the task runner.
    Jobs bundle their own inputs so they never reach into live game state.
    A shared base lets the runner treat map generation, saving and simulation alike.

Description:
    BaseJob is an abstract generic class with a key and a run method.
    The run method receives a CancellationToken it should check during long loops.
    Subclasses carry seeds or copied data and return frozen results.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from aog.concurrency.cancellation_token import CancellationToken

T = TypeVar("T")


class BaseJob(ABC, Generic[T]):
    """A pure piece of work that can run on a worker thread."""

    @property
    @abstractmethod
    def key(self) -> str:
        """A short name for logging and debugging."""

    @abstractmethod
    def run(self, token: CancellationToken) -> T:
        """Do the work and return an immutable result."""
