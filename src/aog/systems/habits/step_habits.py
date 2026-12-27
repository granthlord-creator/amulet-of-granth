"""
Classes or Structs:
    StepHabits: Makes the first steps after a shot with a shortbow quicker.

Purpose:
    This module lets an archer with a shortbow shoot and move.
    The steps after a shot take half the time, and a Fleeting bow sometimes makes one free.
    That is what the smallest bow has instead of power.

Description:
    StepHabits is stateless and keeps the quick steps as a waiting buff of the hero.
    RangedSystem arms it after a normal shot, and MoveCommand asks for the time of a step.
    The turn of the last free step is remembered in the stamps.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.habits.constants import FLEET_REST, FLEET_STAMP, QUICK_FEET
from aog.systems.traits.modifiers import Modifiers


class StepHabits:
    @staticmethod
    def shot(player: Entity, mods: Modifiers) -> None:
        if mods.has(mk.QUICK_FEET):
            player.status.buffs[QUICK_FEET] = mods.get(mk.QUICK_FEET)

    @staticmethod
    def step_time(world: World, player: Entity, mods: Modifiers, usual: int) -> int:
        """The time of this step; asking uses a quick step up."""
        status = player.status
        steps = status.buffs.pop(QUICK_FEET, 0)
        if not steps or not mods.has(mk.QUICK_FEET):
            return usual
        if steps > 1:
            status.buffs[QUICK_FEET] = steps - 1
        rested = world.ticks - status.stamps.get(FLEET_STAMP, -FLEET_REST) >= FLEET_REST
        if mods.has(mk.FLEETING) and rested:
            status.stamps[FLEET_STAMP] = world.ticks
            return 0
        return max(1, usual // 2)
