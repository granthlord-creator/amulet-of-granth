"""
Classes or Structs:
    LightChains: Keeps chained enemies on the Holy Ground they stand on.

Purpose:
    This module stops enemies from walking off a blessed floor.
    They may still fight and move about on it, but the edge is a wall for them.
    Once the ground is gone or has moved away, the chains hold nothing any more.

Description:
    LightChains is stateless and reads the chained condition of a monster.
    ChaseAi and FleeAi ask it before every single step.
    MonsterBrain skips the tricks of a chained monster that would only lead it away.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import CHAINED, HOLY_GROUNDS


class LightChains:
    @staticmethod
    def holds(world: World, monster: Entity, step: Point) -> bool:
        """Whether this step would take a chained monster off the ground."""
        if CHAINED not in monster.status.buffs:
            return False
        here = monster.position.point
        under = [z for z in world.zones if z.effect_key in HOLY_GROUNDS and z.covers(here)]
        return bool(under) and not any(z.covers(step) for z in under)
