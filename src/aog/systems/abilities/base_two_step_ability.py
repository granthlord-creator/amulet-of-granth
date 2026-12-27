"""
Classes or Structs:
    BaseTwoStepAbility: Strategy interface of abilities that need an enemy and then a place.

Purpose:
    This module lets the player choose both parts of an ability such as Throw.
    The game used to pick the enemy by itself, which often was the wrong one.
    With a single enemy in reach there is nothing to choose, so the first step is skipped.

Description:
    BaseTwoStepAbility extends BaseTargetedAbility with a source, the tile of the chosen enemy.
    Without a source, preview answers the first click, and preview_from answers the second.
    AbilityRegistry refuses to use the ability while must_choose is still true.
"""

from __future__ import annotations

from abc import abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.targeting.target_preview import TargetPreview


class BaseTwoStepAbility(BaseTargetedAbility):
    @staticmethod
    def source_preview(world: World, player: Entity, tile: Point) -> TargetPreview:
        """Whether the enemy on this tile can be chosen first."""
        if any(m.position.point == tile for m in AbilityTargeting.adjacent(world, player)):
            return TargetPreview(area=(tile,), valid=True)
        return TargetPreview(reason="Choose an enemy next to you")

    @staticmethod
    def must_choose(world: World, player: Entity, source: Point | None) -> bool:
        """Whether the player still has to say which enemy is meant."""
        return source is None and len(AbilityTargeting.adjacent(world, player)) > 1

    @abstractmethod
    def finished(self, world: World, source: Point) -> bool:
        """Whether choosing this enemy already says everything."""

    @abstractmethod
    def auto_tile_from(self, world: World, player: Entity, source: Point | None) -> Point | None:
        """The quick choice of a place for the chosen enemy."""

    @abstractmethod
    def preview_from(
        self, world: World, player: Entity, tile: Point, source: Point | None
    ) -> TargetPreview:
        """What the ability would do to the chosen enemy at this tile."""

    @abstractmethod
    def activate_from(
        self,
        world: World,
        player: Entity,
        events: list[BaseEvent],
        tile: Point,
        source: Point | None,
    ) -> int:
        """Perform the ability on the chosen enemy and return its time cost."""

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        if self.must_choose(world, player, None):
            return super().auto_tile(world, player)
        return self.auto_tile_from(world, player, None)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if self.must_choose(world, player, None):
            return self.source_preview(world, player, tile)
        return self.preview_from(world, player, tile, None)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        return self.activate_from(world, player, events, tile, None)
