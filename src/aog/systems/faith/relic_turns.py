"""
Classes or Structs:
    RelicTurns: Lets the relics of the hero work after every action.

Purpose:
    This module carries the relics that look around instead of waiting for a blow.
    The Long Watch finds what hides, the Dented Medal helps in need and the Bookmark moves on.
    It also lets the crowd of Hroth rise when enough enemies have come.

Description:
    RelicTurns is owned by FaithSystem, which calls it when an action is over.
    It reads the modifiers of the hero, so nothing happens without the relic.
    Choices that look random are drawn from the seed of the run.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.systems.faith.constants import WATCH_RADIUS
from aog.systems.faith.last_gifts import LastGifts
from aog.systems.faith.relic_pace import RelicPace
from aog.systems.stats_system import StatsSystem


class RelicTurns:
    def __init__(self, stats: StatsSystem) -> None:
        self._modifiers = stats.modifiers

    def settle(self, world: World, foes: int, events: list[BaseEvent]) -> None:
        hero = world.hero
        if not hero.alive:
            return
        mods = self._modifiers.of(hero)
        LastGifts.ovation(world, mods, foes, events)
        if mods.has(mk.BOOKMARK):
            spells = tuple(hero.spellbook.memorized) if hero.spellbook is not None else ()
            RelicPace.mark(world, mods, self._modifiers.ability_keys(hero) + spells)
        if mods.has(mk.LONG_WATCH):
            self._watch(world)

    @staticmethod
    def _watch(world: World) -> None:
        """Whatever hides close to a Long Watch is seen."""
        for monster in world.monsters():
            near = monster.position.distance_to(world.hero.position) <= WATCH_RADIUS
            if near and world.lurking(monster) and world.is_visible(*monster.position.point):
                assert monster.monster is not None
                monster.monster.pastime.settle()
                world.log(f"Your watch ends the hiding of the {monster.name}.")

    def medal(self, world: World) -> None:
        """Ready the longest waiting ability of a hero who just fell below half."""
        if not self._modifiers.of(world.hero).has(mk.DENTED_MEDAL):
            return
        keys = self._modifiers.ability_keys(world.hero)
        key = max(keys, key=lambda k: world.cooldowns.get(k, 0), default="")
        if world.cooldowns.get(key, 0) > 0:
            world.cooldowns[key] = 0
            world.log("The medal grows warm. You have one more thing to show them.")
