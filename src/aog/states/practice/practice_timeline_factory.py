"""
Classes or Structs:
    PracticeTimelineFactory: Builds a Timeline that starts on the practice floor.

Purpose:
    This module gives the practice floor the same rules and Timeline as a real run.
    What a player learns there works the same way in the Dungeon.
    The practice Timeline is never handed to the save system.

Description:
    PracticeTimelineFactory is a Factory that stores two handmade floors before the hero enters.
    The second floor is only a landing, so taking the stairs never generates the Dungeon.
    The world depends only on the seed and the PracticePlan, so a worker thread may build it.
"""

from __future__ import annotations

import random

from aog.content.practice_plan import PracticePlan
from aog.ecs.entity import Entity
from aog.ecs.floor_state import FloorState
from aog.ecs.world import World
from aog.factories.appearance_shuffler import AppearanceShuffler
from aog.factories.player_factory import PlayerFactory
from aog.factories.ready_hero_dresser import ReadyHeroDresser
from aog.systems.game_rules import GameRules
from aog.timeline.timeline import Timeline
from aog.world.generators.practice_map_builder import PracticeMapBuilder

PRACTICE_FLOOR = 1
PRACTICE_NAME = "Practice"


class PracticeTimelineFactory:
    def __init__(self, rules: GameRules) -> None:
        self._rules = rules
        self._players = PlayerFactory(rules.content)
        self._appearances = AppearanceShuffler(rules.content)
        self._dresser = ReadyHeroDresser(rules.content, rules.ranged.stacks)

    def create(self, seed: int, plan: PracticePlan) -> Timeline:
        rules, hero = self._rules, plan.hero
        player = self._players.create(hero.class_key, hero.race_key)
        world = World(rules.content, seed, player)
        world.identification.appearance = self._appearances.shuffle(seed)
        world.cooldowns = {key: 0 for key in rules.abilities.keys}
        rules.setup.prepare(world)
        self._dresser.prepare(world, hero)
        rng, maps = random.Random(seed), PracticeMapBuilder()
        world.floors[PRACTICE_FLOOR] = FloorState(
            maps.build(plan.rows, rng), PRACTICE_NAME, self._monsters(plan), dict(plan.items)
        )
        world.floors[PRACTICE_FLOOR + 1] = FloorState(maps.landing(rng), PRACTICE_NAME)
        rules.floors.enter(world, PRACTICE_FLOOR)
        player.health.hp = rules.stats.max_hp(player)
        return Timeline(rules, world, hero.choice)

    def _monsters(self, plan: PracticePlan) -> list[Entity]:
        monsters = []
        for eid, spawn in enumerate(plan.spawns, start=1):
            monster = self._rules.monsters.create(spawn.kind, spawn.point, eid)
            assert monster.monster is not None
            monster.monster.pastime.kind = spawn.pastime
            monster.monster.pastime.facing = spawn.facing
            monsters.append(monster)
        return monsters
