"""
Classes or Structs:
    DrainEffect: Effect step that heals the caster for a share of the damage just dealt.

Purpose:
    This module is how blood spells gain life back from what they spend.
    The heal follows the damage the earlier steps dealt to this very victim.
    A drained enemy that dies still pays out, so finishing blows are rewarded.

Description:
    DrainEffect implements the BaseSpellEffect Strategy reading SpellContext.last_dealt.
    The pct parameter is the share of that damage returned as healing.
    Healing goes through SpellHarm, so players and monster casters both heal correctly.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


class DrainEffect(BaseSpellEffect):
    key = "drain"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        amount = ctx.last_dealt * spec.num("pct", 50) // 100
        if amount > 0:
            self._harm.heal(ctx.world, ctx.caster, amount, ctx.events)
