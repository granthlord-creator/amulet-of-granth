"""
Classes or Structs:
    ElementBoltPayload: What happens when an Elemental Bolt hits an enemy.

Purpose:
    This module resolves the free attack of the Elementalist when it arrives.
    The bolt keeps the element it was fired with, even if the hero has switched since.
    Forked Bolt makes it hit a second enemy close to the first for half.

Description:
    One payload is registered for every element, so each bolt can look like its element.
    The damage was fixed when the bolt was fired.
    Both hits count together when the hero may switch elements.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.systems.elements.constants import BOLT_PAYLOAD, FORK_RANGE, FORK_SHARE
from aog.systems.elements.element_reactions import ElementReactions
from aog.systems.elements.element_strike import ElementStrike
from aog.systems.projectiles.base_projectile_payload import BaseProjectilePayload

NAME = "Elemental Bolt"


class ElementBoltPayload(BaseProjectilePayload):
    def __init__(self, element: str, strike: ElementStrike) -> None:
        self.key = BOLT_PAYLOAD + element
        self._element = element
        self._strike = strike

    def on_hit(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        hero = world.actor(projectile.owner_eid) or world.hero
        if not world.hero.alive or not target.alive:
            return
        second = None
        if self._strike.stats.modifiers.of(hero).has(mk.FORKED_BOLT):
            second = ElementReactions.nearest(world, target, FORK_RANGE)
        power = projectile.power
        touches = [self._strike.hit(world, hero, target, self._element, power, NAME, events)]
        if second is not None and second.alive:
            x, y = second.position.point
            events.append(
                ProjectileImpactedEvent(
                    projectile.pid, projectile.payload_key, x, y, second.eid, projectile.color
                )
            )
            half = max(1, power // FORK_SHARE)
            touches.append(self._strike.hit(world, hero, second, self._element, half, NAME, events))
        self._strike.settle(hero, touches)
