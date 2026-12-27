"""
Classes or Structs:
    ZoneEffect: Effect step that lays a lingering ground zone over the spell's area.

Purpose:
    This module creates zones such as Fetid Hands, Pyre and Blizzard.
    The zone keeps acting on enemies inside it for several turns after the cast.
    Its per-turn steps are nested inside the zone step in spells json.

Description:
    ZoneEffect implements the BaseSpellEffect Strategy on top of ZoneSystem.create.
    The zone stores the spell key and the caster's spell scale so later ticks hit equally hard.
    The SpellZoneEffect Strategy registered under ZONE_EFFECT resolves each tick.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.spells.constants import ZONE_EFFECT
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.zones.zone_system import ZoneSystem


class ZoneEffect(BaseSpellEffect):
    key = "zone"

    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        tiles = ctx.area or (ctx.center,)
        self._zones.create(
            ctx.world,
            ctx.caster,
            ZONE_EFFECT,
            tiles,
            spec.num("turns", 4),
            ctx.events,
            power=ctx.scale,
            color=ctx.template.color,
            data={"spell": ctx.template.key, "x": ctx.center[0], "y": ctx.center[1]},
        )
