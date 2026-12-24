"""
Classes or Structs:
    ConditionEffect: Effect step that puts a timed condition such as slowed or rooted on a target.

Purpose:
    This module lets spells hinder enemies without dealing damage.
    Roots, slows, stuns and hexes all share this one step with an optional chance.
    Conditions that land on the player are translated into the player's own debuffs.

Description:
    ConditionEffect implements the BaseSpellEffect Strategy on AfflictionSystem.apply_condition.
    A chance below one hundred rolls on the world's seeded random stream.
    The condition key and its turns come straight from the SpellEffectSpec.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext


class ConditionEffect(BaseSpellEffect):
    key = "condition"

    def __init__(self, afflictions: AfflictionSystem) -> None:
        self._afflictions = afflictions

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        chance = spec.num("chance", 100)
        if chance < 100 and ctx.world.rng.random() * 100 >= chance:
            return
        key = spec.text("key", "slowed")
        self._afflictions.apply_condition(target, key, spec.num("turns", 2), ctx.events)
