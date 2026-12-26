"""
Classes or Structs:
    WarriorBot: Plays a Warrior who fights, explores and uses every ability it has.

Purpose:
    These tests play real floors with a Warrior who has learned everything up to level 20.
    Saving, loading and rewinding must give exactly the same hero, talents and weapons.
    No hurled weapon may ever vanish or appear twice on the way.

Description:
    The rules use a very cheap experience curve, so the first kills already reach level 20.
    The bot picks the wanted talents as soon as they are on offer, like a player would.
    Abilities aim with their own quick key, so the bot needs no tactics.
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.command_factory import CommandFactory
from aog.persistence.save_record import SaveRecord
from aog.persistence.timeline_serializer import TimelineSerializer
from aog.systems.game_rules import GameRules
from aog.timeline.world_fingerprint import WorldFingerprint

FIRST = ("weapon_throw", "rhythm", "execute", "zwerchhau")
SECOND = ("lunge", "sunder", "disarm", "follow_up")
SWORD, SPARE = "rusty_sword", "rusty_greatsword"


@pytest.fixture(scope="module")
def quick_rules(kit):
    """The normal rules, but a handful of kills is enough for level 20."""
    curve = dataclasses.replace(kit.content.progression, max_level=20, xp_base=0.05).with_xp_table()
    return GameRules.build(dataclasses.replace(kit.content, progression=curve))


class WarriorBot:
    def __init__(self, rules, picks: tuple[str, ...], seed: int) -> None:
        self.serializer = TimelineSerializer(rules)
        self.timeline = self.serializer.new_timeline(seed, "warrior")
        self.rules, self.picks = rules, picks
        self.used: set[str] = set()
        self.explored = np.zeros_like(self.world.visible)

    @property
    def world(self):
        return self.timeline.world

    def do(self, *record) -> bool:
        return self.timeline.step(CommandFactory.from_record(list(record))) is not None

    def turn(self) -> None:
        world = self.world
        self.explored |= world.visible
        if world.stat_points:
            self.do("stat", "vit")
        elif world.open_step is not None:
            assert self.do(
                "talent", next(o.key for o in world.open_step.options if o.key in self.picks)
            )
        elif not self._ability():
            self._walk()

    def _ability(self) -> bool:
        world, player, registry = self.world, self.world.player, self.rules.abilities
        if not AutoExploreStrategy.visible_monsters(world):
            return False
        for key in reversed(registry.for_player(player)):
            tile = registry.auto_tile(world, player, key) or ()
            if (tile or key in ("brace", "switch", "cleave")) and self.do("ability", key, *tile):
                self.used.add(key)
                return True
        return False

    def _walk(self) -> None:
        world = self.world
        decision = AutoAttackStrategy().decide(world)
        skip = {p for p, k in world.floor_items.items() if k not in (SWORD, SPARE)}
        decision = decision or AutoExploreStrategy().decide(world, self.explored, skip)
        if decision.is_stop or not self.do("move", *decision.direction):
            self.do("wait")

    def weapons(self) -> list[str]:
        """Every place where one of the two starting weapons can be."""
        gear, world = self.world.player.equipment, self.world
        found = [*gear.slots.values(), *gear.spare.values(), *world.player.inventory.cells]
        return sorted(k for k in [*found, *world.floor_items.values()] if k in (SWORD, SPARE))


@pytest.mark.parametrize("picks", [FIRST, SECOND])
def test_a_grown_warrior_saves_and_rewinds_exactly(quick_rules, picks):
    used: set[str] = set()
    for seed in (2, 5):
        bot = WarriorBot(quick_rules, picks, seed)
        owned = bot.weapons()
        for _ in range(260):
            if not bot.world.player.alive:
                break
            bot.turn()
            assert bot.weapons() == owned
        used |= bot.used
        text = bot.serializer.to_record(bot.timeline).to_json()
        loaded = bot.serializer.restore(SaveRecord.from_json(text))
        assert WorldFingerprint.of(loaded.world) == WorldFingerprint.of(bot.world)
    assert picks[0] in used  # early enemies die too fast for the later abilities
