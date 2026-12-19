"""
Classes or Structs:
    DamageEffect: Effect step that deals scaled spell damage, with a bonus on chilled foes.

Purpose:
    This module is the main source of spell damage.
    Damage grows with the caster's spell scale, so Intelligence and level matter.
    Frost and fire spells such as Shatter deal extra damage to slowed or frozen targets.

Description:
    DamageEffect implements the BaseSpellEffect Strategy through the SpellHarm Facade.
    The chilled_bonus parameter is a percentage added when the target is slowed or frozen.
    The damage dealt is stored on the context so later drain steps can read it.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


class DamageEffect(BaseSpellEffect):
    key = "damage"

    def __init__(self, harm: SpellHarm) -> None:
        self._harm = harm

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        amount = ctx.scaled(spec.num("power"))
        bonus = spec.num("chilled_bonus")
        if bonus and self._harm.afflictions.is_chilled(target):
            amount = amount * (100 + bonus) // 100
        ctx.last_dealt += self._harm.damage(ctx, target, amount)
