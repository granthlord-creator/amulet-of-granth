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
    It also knows its place in the journal and the waiting Echo, so a save can start from it.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.ecs.echo_turn import EchoTurn
from aog.ecs.world import World


@dataclass(frozen=True, slots=True)
class WorldMemento:
    snapshot: World
    position: int = 0
    recording: tuple[EchoTurn, ...] = ()

    @classmethod
    def capture(
        cls, world: World, position: int = 0, recording: tuple[EchoTurn, ...] = ()
    ) -> WorldMemento:
        return cls(world.clone(), position, recording)

    def restore(self) -> World:
        return self.snapshot
