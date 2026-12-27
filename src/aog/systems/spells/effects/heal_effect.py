"""
Classes or Structs:
    HealEffect: Effect step that heals the caster, either once or once per victim struck.

Purpose:
    This module restores the caster's health from spells such as Mountain Heart.
    Blood spells such as Exsanguinate heal a little for every enemy they strike.
    One class covers both uses because only the trigger differs.

Description:
    HealEffect implements the BaseSpellEffect Strategy and is registered as heal and heal_caster.
    The heal type scales its power with spell scale, while heal_caster scales its flat amount.
    Healing goes through SpellHarm so player maximum health and monster maximum health apply.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


class HealEffect(BaseSpellEffect):
    def __init__(self, harm: SpellHarm, key: str, field_name: str) -> None:
        self._harm = harm
        self.key = key
        self._field = field_name

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        amount = ctx.scaled(spec.num(self._field))
        self._harm.heal(ctx.world, ctx.caster, amount, ctx.events)
