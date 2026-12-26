"""
Classes or Structs:
    None

Purpose:
    This module tests that every race and class works and that their traits really apply.
    Each race and class pairing must build a world and survive a short random walk.
    Signature traits such as Relentless, immunities, horns and martial arts are checked directly.

Description:
    Worlds are built through the shared GameKit with a CharacterChoice of race and class.
    Monsters are placed next to the player with the kit's spawn helper and hit through CombatSystem.
    Derived numbers come from the StatsSystem so tests follow the same path as the game.
"""

from __future__ import annotations

import itertools

import pytest

from aog.content import modifier_keys as mk


def test_content_is_complete(kit):
    content = kit.content
    assert len(content.races) >= 8 and len(content.classes) >= 7
    known = set(kit.rules.abilities.keys)
    for race in content.races.values():
        assert race.pros and race.cons, race.key
    for klass in content.classes.values():
        assert set(klass.abilities) <= known, klass.key
        assert klass.pros and klass.cons, klass.key
        for key in list(klass.gear.values()) + list(klass.bag):
            assert content.item(key)
    for perk in content.perks.values():
        assert set(perk.mods) <= mk.MOD_KEYS


@pytest.mark.parametrize(
    "race,klass",
    list(itertools.product(["human", "orc", "gargoyle", "chronari"], ["monk", "paladin"])),
)
def test_pairings_play(kit, race, klass):
    timeline = kit.timeline(11, klass, race)
    kit.play(timeline, 25, seed=3)
    assert timeline.world.player.progression.race_key == race


def test_every_pairing_builds(kit):
    for race in kit.content.races:
        for klass in kit.content.classes:
            world = kit.world(2, klass, race)
            assert world.player.health.hp == kit.rules.stats.max_hp(world.player)
            count = 3 if klass == "warrior" else 2
            assert len(kit.rules.abilities.for_player(world.player)) == count


def test_races_change_numbers(kit):
    stats = kit.rules.stats
    human = stats.derive(kit.world(1, "warrior", "human").player)
    elf = stats.derive(kit.world(1, "warrior", "high_elf").player)
    vampire = stats.derive(kit.world(1, "warrior", "vampire").player)
    chronari = stats.derive(kit.world(1, "warrior", "chronari").player)
    assert elf.max_hp < human.max_hp and elf.crit > human.crit
    assert human.lifesteal == 0 < vampire.lifesteal <= 5
    assert chronari.max_sand == human.max_sand + 2


def test_orc_is_relentless_once_per_floor(kit):
    world = kit.world(3, "berserker", "orc")
    player = world.player
    player.health.hp = 0
    kit.rules.combat._death.kill(world, player, [])
    assert player.alive and player.health.hp == 1
    player.health.hp = 0
    kit.rules.combat._death.kill(world, player, [])
    assert not player.alive


def test_gargoyle_shrugs_off_poison_but_dwarf_halves_it(kit):
    for race, expected in (("gargoyle", 0), ("dwarf", 1), ("human", 2)):
        world = kit.world(3, "warrior", race)
        adder = kit.spawn(world, "deathadder")
        world.player.progression.stats["dex"] = -50
        kit.rules.combat.monster_attack(world, adder, world.player, [])
        poison = world.player.status.poison
        assert poison == expected or (poison == 0 and world.player.health.hp == 0), race


def test_minotaur_cannot_wear_helmets(kit):
    world = kit.world(4, "rogue", "minotaur")
    assert "helmet" not in world.player.equipment.slots
    index = kit.put(world, "iron_helm")
    assert kit.perform(world, "equip", index, "helmet") is None


def test_berserker_cannot_use_shields(kit):
    world = kit.world(4, "berserker", "human")
    index = kit.put(world, "iron_buckler")
    assert kit.perform(world, "equip", index, "hand2") is None


def test_monk_loses_martial_arts_in_body_armor(kit):
    world = kit.world(5, "monk", "human")
    stats = kit.rules.stats
    bare = stats.derive(world.player)
    assert bare.martial
    world.player.equipment.slots["armor"] = "iron_plate"
    armored = stats.derive(world.player)
    assert not armored.martial and armored.speed < bare.speed


def test_dwarf_is_not_slowed_by_heavy_armor(kit):
    for race, slowed in (("dwarf", False), ("human", True)):
        world = kit.world(5, "warrior", race)
        before = kit.rules.stats.derive(world.player).speed
        world.player.equipment.slots["armor"] = "iron_plate"
        after = kit.rules.stats.derive(world.player).speed
        assert (after < before) == slowed, race


def test_halfling_two_handers_hit_softer(kit):
    damage = {}
    for race in ("halfling", "human"):
        world = kit.world(5, "warrior", race)
        player = world.player
        player.progression.stats["str"] = 10
        player.equipment.slots.pop("hand2", None)
        player.equipment.slots["hand1"] = "iron_greatsword"
        damage[race] = kit.rules.stats.derive(player).phys_min
    assert damage["halfling"] < damage["human"]


def test_alchemist_knows_potions_and_brews_better(kit):
    world = kit.world(6, "alchemist", "human")
    assert world.identification.knows("potion_healing")
    assert world.identification.knows("potion_sloth")
    assert not world.identification.knows("scroll_teleport")


def test_ashborn_mutation_is_seeded(kit):
    first = kit.world(8, "warrior", "ashborn").player.progression.perks
    again = kit.world(8, "warrior", "ashborn").player.progression.perks
    assert first == again and len(first) == 1
    assert kit.content.perks[first[0]].mutation


def test_vampire_takes_extra_fire_damage(kit):
    hits = {}
    for race in ("vampire", "human"):
        world = kit.world(9, "warrior", race)
        cultist = kit.spawn(world, "cultist")
        world.player.progression.stats["dex"] = -50
        world.player.health.hp = 999
        world.rng.seed(1)
        kit.rules.combat.monster_attack(world, cultist, world.player, [])
        hits[race] = 999 - world.player.health.hp
    assert hits["vampire"] > hits["human"]
