"""
Classes or Structs:
    ClassBot: Plays a hero who fights, explores and uses every ability it has.

Purpose:
    These tests play real floors with heroes who have learned everything up to level 20.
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

SMOKE = ("smoke_bomb", "coated_kunai", "shadowstep", "unseen")
SPIKES = ("caltrops", "cruel_venom", "decoy", "spreading_venom")
WALLS = ("element_fire", "element_frost", "elemental_wall", "forked_bolt", "prime", "third_element")
WALLS += ("element_wind",)
CRYSTAL = ("element_lightning", "element_earth", "absorb", "quick_change", "conduit", "devotion")
MIST = ("leap", "red_mist", "rend", "old_wounds")
DUEL = ("skullsplitter", "come_and_die", "shrug_off", "grudge")
PULL = ("judgement", "wide_blessing", "chains_of_light", "crusade")
HEAL = ("lay_on_hands", "faithful_shield", "shield_of_faith", "sanctuary")
HOLY = ("holy_ground", "aegis", "lay_on_hands", "chains_of_light", "shield_of_faith")
SHOVE = ("empty_step", "rolling_stone", "pressure_point", "crane_style")
FISTS = ("hundred_palms", "still_water", "stone_breaker", "tiger_style")
BOMBER = ("tar_flask", "strong_mixture", "acid_flask", "toxic_clouds")
BRUTE = ("mutagen", "fine_distilling", "field_brew", "long_brew")
CROWD = ("crimson_veil", "shared_curse", "blood_terror", "inheritance")
DUELLIST = ("vein_rip", "heavy_curse", "share_wounds", "blood_price")
ARCHER = ("volley", "keen_falcon", "ricochet", "eagle_eye")
HUNTER = ("pinning_shot", "light_feet", "driving_shot", "skirmisher")
SELF = ("rampage", "blood_call", "shrug_off")
UNAIMED = (*SELF, "brace", "switch", "cleave", "poisoned_blade", "elemental_burst")
UNAIMED += ("absorb", "flowing_water", "mutagen", "distill", "field_brew", *HOLY)
UNAIMED += ("crimson_veil", "blood_terror", "share_wounds", "blood_harvest")
FIRST = ("weapon_throw", "rhythm", "execute", "zwerchhau")
SECOND = ("lunge", "sunder", "disarm", "follow_up")
REWIND_EVERY = 20
SWORD, SPARE = "rusty_sword", "rusty_greatsword"


@pytest.fixture(scope="module")
def quick_rules(kit):
    """The normal rules, but a handful of kills is enough for level 20."""
    curve = dataclasses.replace(kit.content.progression, max_level=20, xp_base=0.05).with_xp_table()
    return GameRules.build(dataclasses.replace(kit.content, progression=curve))


class ClassBot:
    def __init__(self, rules, class_key: str, picks: tuple[str, ...], seed: int) -> None:
        self.serializer = TimelineSerializer(rules)
        self.timeline = self.serializer.new_timeline(seed, class_key)
        self.rules, self.picks = rules, picks
        self.used: set[str] = set()
        self.seed, self.turns, self.echoes = seed, 0, 0
        self.explored = np.zeros_like(self.world.visible)

    @property
    def world(self):
        return self.timeline.world

    def do(self, *record) -> bool:
        return self.timeline.step(CommandFactory.from_record(list(record))) is not None

    def _pick(self, step) -> str:
        """The wanted talent; the two seeds try both columns of the Echo's upgrades."""
        if step.echo:
            return step.options[self.seed % 2].key
        return next(o.key for o in step.options if o.key in self.picks)

    def turn(self) -> None:
        self.turns += 1
        world = self.world
        self.explored |= world.visible
        if world.stat_points:
            self.do("stat", "vit")
        elif world.open_step is not None:
            assert self.do("talent", self._pick(world.open_step))
        elif self.turns % REWIND_EVERY == 0 and self.timeline.can_rewind():
            # Every now and then an Echo joins the fight.
            self.timeline.rewind(3)
            self.do("wait")
            self.echoes += 1
        elif not self._ability():
            self._walk()

    def _ability(self) -> bool:
        world, player, registry = self.world, self.world.player, self.rules.abilities
        if not AutoExploreStrategy.visible_monsters(world):
            return False
        for key in reversed(registry.for_player(player)):
            tile = registry.auto_tile(world, player, key) or ()
            if (tile or key in UNAIMED) and self.do("ability", key, *tile):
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


@pytest.mark.parametrize(
    "class_key, picks",
    [
        ("warrior", FIRST),
        ("warrior", SECOND),
        ("rogue", SMOKE),
        ("rogue", SPIKES),
        ("berserker", MIST),
        ("berserker", DUEL),
        ("paladin", PULL),
        ("paladin", HEAL),
        ("monk", SHOVE),
        ("monk", FISTS),
        ("alchemist", BOMBER),
        ("alchemist", BRUTE),
        ("blood_warlock", CROWD),
        ("blood_warlock", DUELLIST),
        ("ranger", ARCHER),
        ("ranger", HUNTER),
        ("elementalist", WALLS),
        ("elementalist", CRYSTAL),
    ],
)
def test_a_grown_hero_saves_and_rewinds_exactly(quick_rules, class_key, picks):
    used, echoes = set(), 0
    for seed in (2, 5):
        bot = ClassBot(quick_rules, class_key, picks, seed)
        owned = bot.weapons()
        for _ in range(260):
            if not bot.world.player.alive:
                break
            bot.turn()
            assert bot.weapons() == owned
        used |= bot.used
        echoes += bot.echoes
        text = bot.serializer.to_record(bot.timeline).to_json()
        loaded = bot.serializer.restore(SaveRecord.from_json(text))
        assert WorldFingerprint.of(loaded.world) == WorldFingerprint.of(bot.world)
    assert echoes
    first = next(key for key in picks if quick_rules.abilities.get(key) is not None)
    assert first in used  # early enemies die too fast for the later abilities
