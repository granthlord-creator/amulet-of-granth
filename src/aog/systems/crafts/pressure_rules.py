"""
Classes or Structs:
    PressureRules: Finds out whom a pressured enemy attacks instead of the hero.

Purpose:
    This module turns one enemy of a crowd against the rest of it.
    The struck enemy goes for its nearest ally as long as the pressure lasts.
    A boss never does, and neither does an enemy without an ally nearby.

Description:
    PressureRules is stateless and reads the pressured condition of a monster.
    The ally has to be within a few tiles and in sight, so nobody runs off to another room.
    TurnedAi does the walking and hitting, and TimeSystem asks how long the action takes.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.crafts.constants import PRESSURE_REACH, PRESSURED
from aog.world.line_of_fire import LineOfFire


class PressureRules:
    @staticmethod
    def ally(world: World, monster: Entity) -> Entity | None:
        """The friend that this enemy attacks right now, or None when it behaves as usual."""
        buffs = monster.status.buffs
        if PRESSURED not in buffs or "fear" in buffs:
            return None
        if BossRules.is_boss(monster) or BoneRules.is_pile(monster):
            return None
        start, near = monster.position.point, []
        for other in world.monsters():
            distance = other.position.distance_to(monster.position)
            if other is monster or distance > PRESSURE_REACH or BoneRules.is_pile(other):
                continue
            spot = other.position.point
            if distance <= 1 or LineOfFire.clear_shot(
                world.game_map, start, spot, PRESSURE_REACH
            ):
                near.append((distance, other.eid, other))
        return min(near, key=lambda entry: entry[:2])[2] if near else None
