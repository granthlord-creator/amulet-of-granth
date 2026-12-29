"""
Classes or Structs:
    RewindNudge: Remembers whether the last turn hurt enough to suggest a rewind.

Purpose:
    This module reminds players of the rewind at the moment it would help.
    Without a reminder, many forget it and only think of it once it is too late.
    Health that the hero gives away for blood magic never counts, because that is a choice.

Description:
    The watch method notes the health and wounds before a turn, and judge compares them afterwards.
    A turn is heavy when others took at least a quarter of the hero's full health.
    It only reads the world on the main thread, so replays and saves never notice it.
"""

from __future__ import annotations

from aog.ecs.world import World
from aog.ecs.wound import Wound
from aog.systems.wound_rules import YOURSELF

HEAVY_PCT = 25


class RewindNudge:
    def __init__(self) -> None:
        self.active = False
        self._health = 0
        self._known: list[Wound] = []

    def watch(self, world: World) -> None:
        self._health = world.player.health.hp
        self._known = list(world.wounds.wounds)

    def judge(self, world: World, max_health: int) -> None:
        """Decide after a turn; healing during the same turn makes up for a hit."""
        known = {id(wound) for wound in self._known}
        taken = sum(
            wound.amount
            for wound in world.wounds.wounds
            if id(wound) not in known and wound.source != YOURSELF
        )
        lost = min(taken, self._health - world.player.health.hp)
        self.active = lost * 100 >= max_health * HEAVY_PCT

    def clear(self) -> None:
        self.active = False
