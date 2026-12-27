"""
Classes or Structs:
    BaseMeleeAbility: Abstract ability that is aimed at one enemy next to the hero.

Purpose:
    This module holds the aiming that heavy single blows have in common.
    The player picks any enemy in reach, and the quick key takes the one that is hurt the most.
    New melee abilities only have to say what the blow does.

Description:
    BaseMeleeAbility extends BaseTargetedAbility and fills in preview, auto_tile and unavailable.
    Only enemies that the hero can see are accepted.
    Subclasses implement activate and can trust that the tile holds an enemy.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.targeting.target_preview import TargetPreview


class BaseMeleeAbility(BaseTargetedAbility):
    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy next to you"

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        foes = AbilityTargeting.adjacent(world, player)
        if not foes:
            return None
        return min(foes, key=lambda m: (m.health.hp, m.eid)).position.point

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if AbilityTargeting.adjacent_at(world, player, tile) is None:
            return TargetPreview(reason="Choose an enemy next to you")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)
