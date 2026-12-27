"""
Classes or Structs:
    UndoSnapshotProtocol: Interface for a saved world state a command can be undone back to.

Purpose:
    This module lets commands support undo without importing the timeline package.
    The timeline depends on commands, so commands must not depend on the timeline.
    A Protocol in the commands layer breaks that cycle.

Description:
    UndoSnapshotProtocol is a typing Protocol with a single restore method returning a World.
    WorldMemento in aog.timeline satisfies it structurally.
    The timeline attaches a snapshot to each timed command after it executes.
"""

from __future__ import annotations

from typing import Protocol

from aog.ecs.world import World


class UndoSnapshotProtocol(Protocol):
    def restore(self) -> World:
        """The world as it was before the command ran."""
        ...
