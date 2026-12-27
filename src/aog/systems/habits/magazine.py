"""
Classes or Structs:
    Magazine: Counts the bolts left in a repeating crossbow.

Purpose:
    This module gives the repeating crossbow its rhythm of quick shots and a pause.
    An empty crossbow spends a turn on reloading instead of shooting.
    It also reloads by itself when the hero does something else for two turns.

Description:
    Magazine is stateless and keeps the used bolts and the end of the last shot in the stamps.
    RangedSystem asks it before every normal shot, and the hotbar shows the bolts that are left.
    Shots of abilities don't use the magazine, so they take the crossbow's average time.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.constants import TICK
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.habits.constants import BOLTS_USED, RELOAD_AFTER, SHOT_END
from aog.systems.traits.modifiers import Modifiers


class Magazine:
    @staticmethod
    def left(world: World, player: Entity, mods: Modifiers) -> int | None:
        """Bolts that are ready, or None for a weapon without a magazine."""
        size = mods.get(mk.MAGAZINE)
        if not size:
            return None
        stamps = player.status.stamps
        if world.time - stamps.get(SHOT_END, 0) >= RELOAD_AFTER * TICK:
            return size
        return max(0, size - stamps.get(BOLTS_USED, 0))

    @classmethod
    def shoot(cls, world: World, player: Entity, mods: Modifiers, cost: int) -> None:
        """Note a shot that takes this much time."""
        left = cls.left(world, player, mods)
        if left is not None:
            stamps = player.status.stamps
            stamps[BOLTS_USED] = mods.get(mk.MAGAZINE) - left + 1
            stamps[SHOT_END] = world.time + cost

    @staticmethod
    def reload(world: World, player: Entity) -> None:
        player.status.stamps[BOLTS_USED] = 0
        world.log("You reload.")

    @staticmethod
    def trick_time(mods: Modifiers, usual: int) -> int:
        """The time of an ability's shot, which has the pause already in it."""
        size = mods.get(mk.MAGAZINE)
        return usual * (size + 1) // size if size else usual
