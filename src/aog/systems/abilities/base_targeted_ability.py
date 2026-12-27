"""
Classes or Structs:
    BaseTargetedAbility: Abstract ability that has to be aimed at a tile.

Purpose:
    This module defines the abilities that ask the player where to use them.
    Bombs, Kunai, curses and throws are aimed with the mouse, like spells.
    The Space key picks a sensible tile, so nobody has to aim by hand.

Description:
    BaseTargetedAbility extends BaseAbility with a preview that also says whether a tile is fine.
    The AimController draws the preview, and UseAbilityCommand refuses an invalid tile.
    The auto_tile method returns the tile for the quick key, or None when there is no target.
"""

from __future__ import annotations

from abc import abstractmethod

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.facts.fact_text import FactText
from aog.systems.targeting.target_preview import TargetPreview


class BaseTargetedAbility(BaseAbility):
    targeted = True
    max_range: int = 1

    def reach_text(self, player: Entity) -> str:
        return FactText.tiles(self.max_range)

    @abstractmethod
    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        """What aiming at this tile would do; an invalid preview carries the reason."""

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        target = AbilityTargeting.nearest_visible(world, player, self.max_range)
        return None if target is None else target.position.point

    def unavailable(self, world: World, player: Entity) -> str | None:
        if AbilityTargeting.nearest_visible(world, player, self.max_range):
            return None
        return "No enemy in sight"
