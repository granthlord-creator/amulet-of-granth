"""
Classes or Structs:
    WeaponReach: Finds the enemies the weapon in hand can strike without a step.

Purpose:
    This module lets the player strike with the full reach of a weapon and never walk by mistake.
    A spear reaches one tile farther than other weapons.
    The weapon key, the attack key and the aiming preview share this one answer.

Description:
    WeaponReach is a stateless query that asks HabitStrike about the eight directions.
    It implements the targeting provider protocol, so the player can choose among several enemies.
    The strike itself is a normal MoveCommand, so rewinding and all weapon habits work as usual.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.habits.habit_strike import HabitStrike
from aog.systems.targeting.target_preview import TargetPreview

STEPS = tuple((x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if (x, y) != (0, 0))
TOO_FAR = "Out of your weapon's reach"


class WeaponReach:
    def __init__(self, habits: HabitStrike) -> None:
        self._habits = habits

    def foes(self, world: World, player: Entity) -> list[Entity]:
        """Everyone in reach, the nearest first."""
        found = AbilityTargeting.adjacent(world, player)
        x, y = player.position.point
        for dx, dy in STEPS:
            far = self._habits.in_reach(world, player, (dx, dy))
            if far is not None and world.blocker_at(x + dx, y + dy) is None:
                found.append(far)
        return sorted(found, key=lambda m: (m.position.distance_to(player.position), m.eid))

    @staticmethod
    def step(player: Entity, tile: Point) -> Point:
        """The direction to walk in to strike an enemy that is in reach."""
        dx, dy = tile[0] - player.position.x, tile[1] - player.position.y
        return (dx > 0) - (dx < 0), (dy > 0) - (dy < 0)

    def preview(self, world: World, player: Entity, key: str, tile: Point) -> TargetPreview:
        if all(foe.position.point != tile for foe in self.foes(world, player)):
            return TargetPreview(reason=TOO_FAR)
        return TargetPreview(area=(tile,), valid=True)
