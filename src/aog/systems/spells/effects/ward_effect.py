"""
Classes or Structs:
    WardEffect: Spell step that gives the caster a shield absorbing damage.

Purpose:
    This module lets protective spells soak damage instead of healing it afterwards.
    Mountain Heart uses it to cover the caster in living rock.
    The same shield rules serve the paladin's Aegis, so both feel alike.

Description:
    WardEffect is a BaseSpellEffect Strategy registered under the key ward.
    The spell's power is scaled like damage and handed to GuardRules with the turn count.
    Monsters have no shield rules, so the step does nothing for them.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.traits.guard_rules import GuardRules


class WardEffect(BaseSpellEffect):
    key = "ward"

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        if ctx.caster.is_player:
            amount = ctx.scaled(spec.num("power"))
            GuardRules.raise_ward(ctx.caster, amount, spec.num("turns", 10), ctx.events)
