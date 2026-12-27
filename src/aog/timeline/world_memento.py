"""
Classes or Structs:
    WorldMemento: Frozen snapshot of the whole world taken before a turn.

Purpose:
    This module captures the state a command can be undone back to.
    Rewinding a turn means restoring the world exactly as it was before that turn.
    Snapshots share the immutable maps and content, so they stay cheap.

Description:
    WorldMemento implements the Memento pattern around a deep copy of the World.
    The capture class method clones the world and the restore method hands that clone back.
    A memento is restored at most once, when the timeline rewinds past its turn.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.ecs.world import World


@dataclass(frozen=True, slots=True)
class WorldMemento:
    snapshot: World

    @classmethod
    def capture(cls, world: World) -> WorldMemento:
        return cls(world.clone())

    def restore(self) -> World:
        return self.snapshot
