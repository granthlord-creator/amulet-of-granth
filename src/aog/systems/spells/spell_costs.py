"""
Classes or Structs:
    SpellCosts: Prices spells in mana or blood and charges the caster.

Purpose:
    This module holds the rule that most spells cost mana while blood spells cost health.
    The hotbar shows these prices, and casting refuses when the caster cannot pay.
    A blood price is a share of maximum health, and it can never kill the caster.

Description:
    SpellCosts reads maximum health through StatsSystem and mana through ManaSystem.
    The blood price honours the blood cost modifier that warlock traits already use.
    Monsters pay nothing, because their cooldowns alone limit how often they cast.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.spell_template import SpellTemplate
from aog.ecs.entity import Entity
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.stats_system import StatsSystem


class SpellCosts:
    def __init__(self, stats: StatsSystem, mana: ManaSystem) -> None:
        self._stats = stats
        self.mana = mana

    def blood_cost(self, caster: Entity, template: SpellTemplate) -> int:
        if not template.hp_cost or not caster.is_player:
            return 0
        stats = self._stats.derive(caster)
        cost = stats.max_hp * template.hp_cost * stats.mods.pct(mk.BLOOD_COST_PCT) / 100
        return max(1, round(cost))

    def label(self, caster: Entity, template: SpellTemplate) -> str:
        if template.hp_cost:
            return f"{self.blood_cost(caster, template)} HP"
        return f"{template.mana} mana" if template.mana else "free"

    def problem(self, caster: Entity, template: SpellTemplate) -> str | None:
        if not caster.is_player:
            return None
        if template.hp_cost and caster.health.hp <= self.blood_cost(caster, template):
            return "Not enough blood"
        if template.mana and self.mana.current(caster) < template.mana:
            return "Not enough mana"
        return None

    def pay(self, caster: Entity, template: SpellTemplate) -> int:
        """Charge the caster and return the health spent."""
        if not caster.is_player:
            return 0
        blood = self.blood_cost(caster, template)
        caster.health.hp -= blood
        self.mana.spend(caster, template.mana)
        return blood
