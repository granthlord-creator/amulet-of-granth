"""
Classes or Structs:
    CraneStyle: Turns a dodge into a free step or a free hit.

Purpose:
    This module lets a Monk who was not hit move on before anybody else can.
    The gift waits until it is used, but there is never more than one.
    It comes once per turn, so a crowd doesn't give a whole row of free hits.

Description:
    CraneStyle is stateless and gives the hero a waiting buff.
    CombatSystem calls it whenever a blow missed the hero without the help of a shield.
    MoveCommand and PaceTraits spend the buff.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import CRANE
from aog.systems.traits.modifiers import Modifiers


class CraneStyle:
    @staticmethod
    def dodged(world: World, player: Entity, mods: Modifiers) -> None:
        craft = player.craft
        if craft is None or not mods.has(mk.CRANE_STYLE) or craft.crane_tick == world.ticks:
            return
        craft.crane_tick = world.ticks
        player.status.buffs[CRANE] = 1
