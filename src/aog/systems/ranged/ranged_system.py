"""
Classes or Structs:
    RangedSystem: Fires the equipped bow or crossbow with the ammunition in the ammo slot.

Purpose:
    This module turns the player's default attack into an aimed shot when a launcher is ready.
    Bows and crossbows differ in speed, power and shots per volley, and ammunition adds effects.
    Arrows and bolts fly as projectiles, so they take time to arrive and can miss.

Description:
    RangedSystem satisfies TargetingProviderProtocol so the targeting overlay can preview shots.
    It registers its arrow and bolt payload Strategies with the shared PayloadRegistry.
    Fire returns the time cost of the shot, which the FireRangedCommand spends.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview

FIRE_SLOT = "fire"


class RangedSystem:
    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        projectiles: ProjectileSystem,
        afflictions: AfflictionSystem,
    ) -> None:
        self._content = content
        self._combat = combat
        self._stats = stats
        self._projectiles = projectiles
        self._afflictions = afflictions

    def fire_label(self, player: Entity) -> str | None:
        """The hotbar label such as Fire Bow when a launcher and ammo are ready, else None."""
        return None

    def unavailable(self, world: World, player: Entity, tile: Point | None = None) -> str | None:
        return "No ranged weapon" if self.fire_label(player) is None else None

    def preview(self, world: World, player: Entity, key: str, tile: Point) -> TargetPreview:
        return TargetPreview(reason=self.unavailable(world, player, tile) or "")

    def fire(
        self, world: World, player: Entity, tile: Point, events: list[BaseEvent]
    ) -> int | None:
        """Shoot at tile and return the time cost, or None when the shot is not possible."""
        return None
