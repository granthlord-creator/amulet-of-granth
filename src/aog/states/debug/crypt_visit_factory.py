"""
Classes or Structs:
    CryptVisitFactory: Builds a Timeline that starts in the Crypts, right after Grumhold.

Purpose:
    This module opens the Crypts to a visitor who has not played the Dungeon.
    The hero has the level and the gear that somebody would have at that point.
    Grumhold is dead behind them, so even the way back up is as it should be.

Description:
    CryptVisitFactory is a Factory around the normal WorldFactory and the shared GameRules.
    It kills Grumhold by the normal rules, prepares the hero with ReadyHeroDresser and goes down.
    The world depends only on the seed and the hero, so a worker thread may build it.
"""

from __future__ import annotations

from aog.content.ready_hero import ReadyHero
from aog.ecs.debug_flags import DebugFlags
from aog.ecs.message_log import MessageLog
from aog.ecs.world import World
from aog.factories.ready_hero_dresser import ReadyHeroDresser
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
        self._dresser = ReadyHeroDresser(rules.content, rules.ranged.stacks)

    def create(self, seed: int, hero: ReadyHero) -> Timeline:
        rules = self._rules
        world = self._worlds.create(seed, hero.class_key, hero.race_key)
        world.debug = DebugFlags()
        rules.floors.enter(world, GRUMHOLD_FLOOR)
        for boss in [m for m in world.monsters() if BossRules.is_boss(m)]:
            rules.afflictions.harm(world, world.player, boss, boss.health.hp, [])
        world.messages = MessageLog()
        self._dresser.prepare(world, hero)
        rules.floors.enter(world, GRUMHOLD_FLOOR + 1)
        world.player.health.hp = rules.stats.max_hp(world.player)
        world.player.mana.current = rules.mana.max_mana(world.player)
        return Timeline(rules, world, hero.choice)
