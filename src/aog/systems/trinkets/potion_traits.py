"""
Classes or Structs:
    PotionTraits: What worn belts add to every potion a hero drinks.

Purpose:
    This module gives belts a job of their own.
    Thrifty saves potions, Cleansing cures with each of them, and Fortifying turns them to shields.
    They work with every potion, so even a bad one can be worth drinking.

Description:
    PotionTraits is a small rule Service over the StatsSystem, called by ItemUseSystem.
    Cleansing acts before the potion, so a poisonous one still does its harm.
    The die for Thrifty is only rolled for heroes who wear it.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.gear_traits.constants import TIPSY
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules
from aog.systems.trinkets.constants import FORTIFY_TURNS


class PotionTraits:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def is_saved(self, world: World, player: Entity) -> bool:
        chance = self._stats.modifiers.of(player).get(mk.THRIFTY)
        if chance <= 0 or world.rng.random() * 100 >= chance:
            return False
        world.log("You leave enough in the bottle for another time.")
        return True

    def before(self, player: Entity) -> None:
        if self._stats.modifiers.of(player).has(mk.CLEANSING):
            player.status.clear_poison()
            player.status.dots.pop("venom", None)
            player.status.dots.pop("blood", None)
            player.status.clear_bleed()

    def after(self, player: Entity, events: list[BaseEvent]) -> None:
        share = self._stats.modifiers.of(player).get(mk.FORTIFYING)
        if share:
            amount = max(1, self._stats.max_hp(player) * share // 100)
            GuardRules.raise_ward(player, amount, FORTIFY_TURNS, events)
        tipsy = self._stats.modifiers.of(player).get(mk.TIPSY)
        if tipsy:
            player.status.buffs[TIPSY] = tipsy

    def wants_more(self, world: World, player: Entity) -> bool:
        """Whether a Greedy belt takes a second potion."""
        chance = self._stats.modifiers.of(player).get(mk.GREEDY)
        return chance > 0 and world.rng.random() * 100 < chance
