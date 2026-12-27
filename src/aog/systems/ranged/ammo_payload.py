"""
Classes or Structs:
    AmmoPayload: Projectile payload Strategy for arrows and crossbow bolts.

Purpose:
    This module tells the projectile engine what an arrow or bolt does when it arrives.
    A hit hurts the creature, and wherever the missile stops it may explode or be recovered.
    One class serves both arrows and bolts under separate payload keys.

Description:
    AmmoPayload implements BaseProjectilePayload and is registered by RangedSystem at start-up.
    on_hit hands the strike to RangedHitResolver, and on_end runs landing effects and recovery.
    It keeps no state of its own, because everything it needs travels in the Projectile data.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.systems.habits.shot_habits import ShotHabits
from aog.systems.projectiles.base_projectile_payload import BaseProjectilePayload
from aog.systems.ranged.ammo_effects import AmmoEffects
from aog.systems.ranged.ammo_recovery import AmmoRecovery
from aog.systems.ranged.ranged_hit_resolver import RangedHitResolver
from aog.systems.ranged.trick_shot import TrickHandler

ARROW_PAYLOAD = "ammo_arrow"
BOLT_PAYLOAD = "ammo_bolt"


class AmmoPayload(BaseProjectilePayload):
    def __init__(
        self,
        key: str,
        content: ContentRegistry,
        resolver: RangedHitResolver,
        effects: AmmoEffects,
        recovery: AmmoRecovery,
        tricks: dict[str, TrickHandler],
    ) -> None:
        self.key = key
        self._content = content
        self._resolver = resolver
        self._effects = effects
        self._recovery = recovery
        self._tricks = tricks

    def on_hit(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        if self._resolver.strike(world, projectile, target, events):
            trick = self._tricks.get(str(projectile.data.get("trick", "")))
            if trick is not None and projectile.hit_eids == [target.eid]:
                trick(world, projectile, target, events)

    def on_end(
        self, world: World, projectile: Projectile, point: Point, events: list[BaseEvent]
    ) -> None:
        ammo_key = str(projectile.data.get("ammo", ""))
        if not ammo_key or ItemKey.base_of(ammo_key) not in self._content.items:
            return
        shooter = world.actor(projectile.owner_eid) or world.player
        ammo = self._content.item(ammo_key)
        self._effects.on_land(world, shooter, ShotHabits.sharpen(ammo, projectile), point, events)
        if not shooter.is_echo:  # an Echo's arrows are not real, so they can't be picked up
            sure = bool(projectile.data.get("returning"))
            twice = bool(ammo.ammo_effect and projectile.data.get(mk.THOROUGH))
            self._recovery.roll(world, ammo_key, point, sure, 2 if twice else 1)
