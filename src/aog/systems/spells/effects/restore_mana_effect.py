"""
Classes or Structs:
    RestoreManaEffect: Effect step that gives the caster mana back.

Purpose:
    This module lets blood magic turn health into mana.
    Blood Offering trades a share of life for a burst of mana for other schools.
    Monsters have no mana pool, so the step does nothing for them.

Description:
    RestoreManaEffect implements the BaseSpellEffect Strategy on top of the ManaSystem.
    The amount parameter is a flat number of mana points, not scaled by spell power.
    A log line reports how much mana actually returned.
"""

from __future__ import annotations

from aog.content.spell_effect_spec import SpellEffectSpec
from aog.ecs.entity import Entity
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.spell_context import SpellContext


class RestoreManaEffect(BaseSpellEffect):
    key = "restore_mana"

    def __init__(self, mana: ManaSystem) -> None:
        self._mana = mana

    def apply(self, ctx: SpellContext, target: Entity, spec: SpellEffectSpec) -> None:
        restored = self._mana.restore(ctx.caster, spec.num("amount"))
        if restored and ctx.caster.is_player:
            ctx.world.log(f"You gain {restored} mana.")
