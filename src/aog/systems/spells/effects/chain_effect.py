"""
Classes or Structs:
    ChainEffect: Effect step that jumps from the victim to nearby enemies, weaker on each jump.

Purpose:
    This module gives the lightning school its signature chaining strikes.
    Each jump picks the nearest enemy not yet struck, so lightning spreads through a crowd.
    Duo spells add rider steps, such as poison or chill, to every jump.

Description:
    ChainEffect implements the BaseSpellEffect Strategy using SpellHarm for damage.
    Candidates are sorted by distance and then entity id, which keeps chains deterministic.
    Rider steps run through the context's nested runner, which is the SpellExecutor.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.spell_struck_event import SpellStruckEvent
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm

CHAIN_ELEMENT = "storm"


class ChainEffect(BaseSpellEffect):
    key = "chain"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        power = spec.num("power")
        falloff = spec.num("falloff", 80)
        radius = spec.num("radius", 3)
        current = target
        for _ in range(spec.num("jumps", 1)):
            nxt = self._next(ctx, current, radius)
            if nxt is None:
                return
            ctx.hits.append(nxt.eid)
            ctx.events.append(SpellStruckEvent(ctx.caster.eid, ctx.template.key, nxt.eid))
            ctx.events.append(ElementProcTriggeredEvent(nxt.eid, CHAIN_ELEMENT))
            if ctx.touch is not None:
                ctx.touch(ctx, nxt)
            ctx.last_dealt = self._harm.damage(ctx, nxt, ctx.scaled(power))
            if spec.effects and ctx.nested is not None and nxt.alive:
                ctx.nested(ctx, nxt, spec.effects)
            power = max(1, power * falloff // 100)
            current = nxt

    def _next(self, ctx: SpellContext, current: Entity, radius: int) -> Entity | None:
        candidates = [
            e
            for e in self._harm.enemies(ctx.world, ctx.caster)
            if e.alive
            and e.eid not in ctx.hits
            and e.position.distance_to(current.position) <= radius
        ]
        if not candidates:
            return None
        return min(candidates, key=lambda e: (e.position.distance_to(current.position), e.eid))
