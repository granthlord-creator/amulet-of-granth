"""
Classes or Structs:
    CryptVisitFactory: Builds a Timeline that starts in the Crypts, right after Grumhold.

Purpose:
    This module opens the Crypts to a visitor who has not played the Dungeon.
    The hero has the level and the gear that somebody would have at that point.
    Grumhold is dead behind them, so even the way back up is as it should be.

Description:
    CryptVisitFactory is a Factory around the normal WorldFactory and the shared GameRules.
    It kills Grumhold by the normal rules, dresses the ReadyHero and enters the next floor.
    The world depends only on the seed and the hero, so a worker thread may build it.
"""

from __future__ import annotations

from aog.content.ready_hero import ReadyHero
from aog.ecs.debug_flags import DebugFlags
from aog.ecs.message_log import MessageLog
from aog.ecs.world import World
from aog.factories.world_factory import WorldFactory
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import Timeline

GRUMHOLD_FLOOR = 15


class CryptVisitFactory:
    def __init__(self, rules: GameRules) -> None:
        self._rules = rules
        self._worlds = WorldFactory(
            rules.content, rules.stats, rules.floors, rules.abilities.keys, rules.setup
        )

    def create(self, seed: int, hero: ReadyHero) -> Timeline:
        rules = self._rules
        world = self._worlds.create(seed, hero.class_key, hero.race_key)
        world.debug = DebugFlags()
        rules.floors.enter(world, GRUMHOLD_FLOOR)
        for boss in [m for m in world.monsters() if BossRules.is_boss(m)]:
            rules.afflictions.harm(world, world.player, boss, boss.health.hp, [])
        world.messages = MessageLog()
        self._raise(world, hero)
        self._dress(world, hero)
        rules.floors.enter(world, GRUMHOLD_FLOOR + 1)
        world.player.health.hp = rules.stats.max_hp(world.player)
        world.player.mana.current = rules.mana.max_mana(world.player)
        return Timeline(rules, world, hero.choice)

    def _raise(self, world: World, hero: ReadyHero) -> None:
        """One attribute point for each level after the first, already spent."""
        progression = world.player.progression
        assert progression is not None
        progression.level = 1 + sum(hero.level_ups.values())
        progression.xp = self._rules.content.progression.xp_table[progression.level]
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
        cells, stacks = player.inventory.cells, self._rules.ranged.stacks
        cells[:] = [None] * len(cells)
        for key in hero.bag:
            stacks.stow(cells, key)
            world.identification.learn(key)
        for key in hero.spells:
            player.spellbook.learn(key)
