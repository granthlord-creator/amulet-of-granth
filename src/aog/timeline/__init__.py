"""
Classes or Structs:
    None

Purpose:
    This package implements the game's time magic, rewinding turns and peeking into the future.
    It relies on the simulation being deterministic, so the same commands always give the same
    world.
    It also fingerprints worlds so tests can prove that guarantee.

Description:
    Timeline records executed commands with a WorldMemento taken before every timed one.
    FutureSimulator replays waits on a copy, and PeekService runs it on a worker thread.
    The module re-exports the timeline, the simulator and the preview types.
"""

from __future__ import annotations

from aog.timeline.future_preview import FuturePreview, PeekFrame
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.peek_service import PeekService
from aog.timeline.timeline import Timeline
from aog.timeline.world_fingerprint import WorldFingerprint
from aog.timeline.world_memento import WorldMemento

__all__ = [
    "FuturePreview",
    "FutureSimulator",
    "PeekFrame",
    "PeekService",
    "Timeline",
    "WorldFingerprint",
    "WorldMemento",
]
