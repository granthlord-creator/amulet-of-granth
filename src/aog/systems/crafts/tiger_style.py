"""
Classes or Structs:
    TigerStyle: Makes each hit in a row on the same enemy a little harder.

Purpose:
    This module rewards a Monk who stays on one enemy until it falls.
    That is their answer to a single heavy enemy that nobody can throw.
    Hitting someone else or letting go for two turns starts the count again.

Description:
    TigerStyle is stateless and keeps its count in the hero's CraftComponent.
    OutgoingDamageRules reads the bonus, and CombatSystem counts every melee hit.
    The plates above the health bar show the same number.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import TIGER_CAP_PCT, TIGER_MEMORY, TIGER_STEP_PCT
from aog.systems.traits.modifiers import Modifiers


class TigerStyle:
    @staticmethod
    def pct(world: World, player: Entity, mods: Modifiers) -> int:
        """Percent of extra damage for the next hit on the same enemy."""
        craft = player.craft
        if craft is None or not mods.has(mk.TIGER_STYLE):
            return 0
        if world.ticks - craft.tiger_tick > TIGER_MEMORY:
            return 0
        return min(TIGER_CAP_PCT, craft.tiger_hits * TIGER_STEP_PCT)

    @classmethod
    def factor(cls, world: World, player: Entity, target: Entity, mods: Modifiers) -> float:
        craft = player.craft
        if craft is None or craft.tiger_foe != target.eid:
            return 1.0
        return 1 + cls.pct(world, player, mods) / 100

    @staticmethod
    def count(world: World, player: Entity, target: Entity, mods: Modifiers) -> None:
        """Note a hit that has just landed."""
        craft = player.craft
        if craft is None or not mods.has(mk.TIGER_STYLE):
            return
        late = world.ticks - craft.tiger_tick > TIGER_MEMORY
        fresh = late or craft.tiger_foe != target.eid
        craft.tiger_hits = 1 if fresh else craft.tiger_hits + 1
        craft.tiger_foe, craft.tiger_tick = target.eid, world.ticks
