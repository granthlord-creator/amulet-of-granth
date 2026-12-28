"""
Classes or Structs:
    SpellPayload: Projectile payload that resolves a spell missile when it hits or lands.

Purpose:
    This module is what happens when a Firebolt, Frost Bolt or Disintegrate beam arrives.
    Ordinary missiles strike the creature they hit, and beams strike every creature on the line.
    Exploding missiles such as Fireball instead burst over an area where they stop.

Description:
    SpellPayload implements the BaseProjectilePayload Strategy under the MISSILE_PAYLOAD key.
    The projectile's data names the spell, and its power field holds the caster's spell scale.
    Effects run through the SpellExecutor exactly like an instant spell would run them.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.systems.projectiles.base_projectile_payload import BaseProjectilePayload
from aog.systems.spells.constants import MISSILE_PAYLOAD
from aog.systems.spells.spell_executor import SpellExecutor
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.spells.spell_targeting import SpellTargeting
from aog.systems.webs.constants import FIRE_SCHOOL
from aog.systems.webs.web_rules import WebRules


class SpellPayload(BaseProjectilePayload):
    key = MISSILE_PAYLOAD

    def __init__(
        self, content: ContentRegistry, executor: SpellExecutor, targeting: SpellTargeting
    ) -> None:
        self._content = content
        self._executor = executor
        self._targeting = targeting

    def on_hit(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        found = self._resolve(world, projectile)
        if found is None or found[0].burst:
            return
        template, caster = found
        ctx = self._executor.context(
            world, caster, template, projectile.power, target.position.point, events,
            origin=projectile.origin,
        )
        ctx.hits.extend(projectile.hit_eids)
        self._executor.strike(ctx, target)
        mark = str(projectile.data.get("mark", ""))
        if mark and target.alive:
            self._executor.leave_marks(ctx, mark)

    def on_end(
        self, world: World, projectile: Projectile, point: Point, events: list[BaseEvent]
    ) -> None:
        found = self._resolve(world, projectile)
        if found is not None and FIRE_SCHOOL in found[0].schools:
            WebRules.burn(world, self._targeting.square(world, point, found[0].burst))
        if found is None or not found[0].burst:
            return
        template, caster = found
        area = self._targeting.square(world, point, template.burst)
        ctx = self._executor.context(
            world, caster, template, projectile.power, point, events, area, projectile.origin
        )
        for victim in SpellHarm.enemies(world, caster):
            if victim.alive and victim.position.point in area:
                self._executor.strike(ctx, victim)

    def _resolve(self, world: World, projectile: Projectile) -> tuple[SpellTemplate, Entity] | None:
        template = self._content.spells.get(str(projectile.data.get("spell", "")))
        caster = world.actor(projectile.owner_eid)
        if template is None or caster is None:
            return None
        return template, caster
