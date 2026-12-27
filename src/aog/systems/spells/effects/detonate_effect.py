"""
Classes or Structs:
    DetonateEffect: Effect step that makes every lingering harm on a target strike at once.

Purpose:
    This module gives the poison school a finisher for enemies already dying slowly.
    All remaining damage over time is added up, multiplied and dealt in one burst.
    The lingering effects are used up, so the burst trades time for certainty.

Description:
    DetonateEffect implements the BaseSpellEffect Strategy reading StatusComponent.dots.
    The total is power times turns left for each effect, multiplied by the pct parameter.
    Damage goes through SpellHarm, so experience and kill effects apply as usual.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.afflictions.poison_rules import PoisonRules
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


class DetonateEffect(BaseSpellEffect):
    key = "detonate"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        dots = target.status.dots
        harms = [(kind, power, turns) for kind, (power, turns, *_) in dots.items()]
        harms.append(("poison", target.status.poison, target.status.poison_turns))
        total = sum(PoisonRules.felt(target, kind, power) * turns for kind, power, turns in harms)
        if total <= 0:
            if ctx.caster.is_player:
                ctx.world.log(f"Nothing festers in the {target.name}.")
            return
        dots.clear()
        target.status.clear_poison()
        ctx.last_dealt += self._harm.damage(ctx, target, total * spec.num("pct", 100) // 100)
