"""
Classes or Structs:
    KunaiPayload: What a thrown Kunai does when it hits somebody.

Purpose:
    This module resolves the Rogue's throwing knives.
    A Kunai hits like a light arrow, and from the shadows it counts as a backstab.
    The knives return by themselves, so nothing is left on the floor.

Description:
    KunaiPayload is a projectile Strategy registered with the PayloadRegistry.
    Its power was fixed when it was thrown, from the weapon and Dexterity of that moment.
    MissileStrike resolves the hit, exactly as it does for arrows.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.systems.crafts.constants import KUNAI_PAYLOAD
from aog.systems.projectiles.base_projectile_payload import BaseProjectilePayload
from aog.systems.ranged.missile_strike import MissileStrike


class KunaiPayload(BaseProjectilePayload):
    key = KUNAI_PAYLOAD

    def __init__(self, missiles: MissileStrike) -> None:
        self._missiles = missiles

    def on_hit(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        thrower = world.actor(projectile.owner_eid) or world.player
        if not world.hero.alive or not target.alive:
            return
        self._missiles.hit(world, thrower, target, projectile.power, 0, "Kunai", events)
        self._missiles.finish(world, thrower, target, events)
