"""
Classes or Structs:
    ReadyHeroDresser: Gives a new hero the level, gear, bag and spells of a ReadyHero.

Purpose:
    This module turns a freshly made hero into one who has already played for a while.
    A visit to the Crypts and the practice floor both start with such a hero.
    Sharing it keeps both kinds of hero built by the same rules.

Description:
    ReadyHeroDresser gets the content and the item stacks through its constructor.
    Every level after the first is one attribute point that is already spent.
    It only changes the given world, so a worker thread may use it on a world of its own.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.ready_hero import ReadyHero
from aog.ecs.world import World
from aog.systems.item_stacks import ItemStacks


class ReadyHeroDresser:
    def __init__(self, content: ContentRegistry, stacks: ItemStacks) -> None:
        self._content = content
        self._stacks = stacks

    def prepare(self, world: World, hero: ReadyHero) -> None:
        self._raise(world, hero)
        self._dress(world, hero)

    def _raise(self, world: World, hero: ReadyHero) -> None:
        """One attribute point for each level after the first, already spent."""
        progression = world.player.progression
        assert progression is not None
        progression.level = 1 + sum(hero.level_ups.values())
        progression.xp = self._content.progression.xp_table[progression.level]
        for table in (progression.stats, progression.level_ups):
            for stat, points in hero.level_ups.items():
                table[stat] = table.get(stat, 0) + points
        world.stat_points = 0
        world.perk_offers.clear()

    def _dress(self, world: World, hero: ReadyHero) -> None:
        player = world.player
        assert player.equipment is not None and player.inventory is not None
        assert player.spellbook is not None
        player.equipment.slots = dict(hero.gear)
        player.equipment.spare = dict(hero.spare)
        cells = player.inventory.cells
        cells[:] = [None] * len(cells)
        for key in hero.bag:
            self._stacks.stow(cells, key)
            world.identification.learn(key)
        for key in hero.spells:
            player.spellbook.learn(key)
