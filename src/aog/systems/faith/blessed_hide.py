"""
Classes or Structs:
    BlessedHide: Softens blows for those whose god protects them.

Purpose:
    This module carries the gifts of Aldren, Ulla and Gorrum that protect the hero.
    Candlelight stops a terrible blow, Thick Skin grows with every scar and Temper counts blows.
    Both are limited to one fight, so they never add up over a floor.

Description:
    BlessedHide is asked by GuardTraits, which every blow, arrow and spell passes through.
    It reads the gift from the hero's modifiers and its charge from the FaithComponent.
    FaithSystem clears the charges when the fight is over.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.derived_stats import DerivedStats
from aog.systems.faith.constants import (
    CANDLE_PART,
    MAX_SCARS,
    SCAR_PART,
    SCAR_PCT,
    TEMPER,
    TEMPER_MAX,
)


class BlessedHide:
    @staticmethod
    def soften(world: World, player: Entity, damage: float, stats: DerivedStats) -> float:
        """What is left of a blow after the gift of the hero's god."""
        faith = player.faith
        if faith is None:
            return damage
        if TEMPER in player.status.buffs:
            faith.tempered = min(TEMPER_MAX, faith.tempered + 1)
        if stats.mods.has(mk.THICK_SKIN):
            damage *= (100 - SCAR_PCT * faith.scars) / 100
            if damage * SCAR_PART > stats.max_hp and faith.scars < MAX_SCARS:
                faith.scars += 1
                world.log(f"Your skin thickens. ({SCAR_PCT * faith.scars}% less damage)")
        heavy = damage * CANDLE_PART > stats.max_hp
        candles = stats.mods.get(mk.CANDLELIGHT) + stats.mods.get(mk.NIGHT_LAMP)
        if heavy and stats.mods.has(mk.CANDLELIGHT) and faith.candles < candles:
            faith.candles += 1
            world.log("Candlelight flares up between you and the blow.")
            damage = max(1, stats.max_hp // CANDLE_PART)
        return damage
