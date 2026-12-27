"""
Classes or Structs:
    TeleportEffect: Effect step that moves the caster to the aimed tile at once.

Purpose:
    This module lets wind casters ride the wind to a tile they can see.
    It is the escape and repositioning tool of the wind school.
    The targeting rules make sure the aimed tile is free before the spell is cast.

Description:
    TeleportEffect implements the BaseSpellEffect Strategy and moves the caster to the centre.
    An EntityTeleportedEvent tells the magic feedback Observer to flash both tiles.
    Sight is refreshed through SpellHarm so the new surroundings are seen at once.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


class TeleportEffect(BaseSpellEffect):
    key = "teleport"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        caster, world = ctx.caster, ctx.world
        x, y = ctx.center
        if world.blocker_at(x, y) is not None or not world.game_map.walkable[x, y]:
            return
        start = caster.position.point
        caster.position.move_to(x, y)
        ctx.events.append(EntityTeleportedEvent(caster.eid, *start))
        self._harm.moved(world, caster)
