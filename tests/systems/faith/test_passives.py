"""
Classes or Structs:
    None

Purpose:
    These tests check the passive gift of every god that isn't covered elsewhere.
    Passives have no button, so nobody would notice if one stopped working.
    The limits are tested as well as the gifts.

Description:
    Blows go through GuardTraits like in a real fight.
    Gear and Echoes are compared with and without the god.
    All numbers come from the constants of the package.
"""

from __future__ import annotations

from aog.components.faith_component import FaithComponent
from aog.systems.faith.constants import REDCAP_KILLS
from aog.systems.trinkets.guard_traits import GuardTraits
from tests.systems.faith.test_faith import field, slay, victim


def struck(kit, world, damage: int) -> int:
    hero = world.hero
    return GuardTraits.soften(world, hero, damage, kit.rules.stats.derive(hero), melee=True)


def test_candlelight_stops_one_terrible_blow_per_fight(kit):
    world = field(kit, "aldren")
    most = kit.rules.stats.max_hp(world.hero)
    assert struck(kit, world, most) == most // 3
    assert struck(kit, world, most) == most
    world.hero.faith.end_fight()
    assert struck(kit, world, most // 4) == most // 4
    assert struck(kit, world, most) == most // 3


def test_thick_skin_grows_up_to_its_limit(kit):
    world = field(kit, "ulla")
    world.hero.progression.stats["vit"] = 200
    left = [struck(kit, world, 200) for _ in range(6)]
    assert left == [200, 180, 160, 140, 140, 140]


def test_new_gear_is_stronger_for_two_floors(kit):
    world = field(kit, "gorrum")
    hero = world.hero
    plain = kit.rules.stats.derive(hero)
    armor = hero.equipment.slots["armor"]
    hero.faith.fresh = {armor: 2, hero.equipment.slots["hand1"]: 2}
    fresh = kit.rules.stats.derive(hero)
    assert fresh.defense > plain.defense and fresh.phys_min > plain.phys_min
    for stat in ("defense", "damage"):
        shown = kit.rules.breakdown.breakdown(world, stat)
        assert not any("Limit" in s.label or "lower" in s.label for s in shown.sources)
    kit.rules.faith.arrive(world, first=True)
    assert kit.rules.stats.derive(hero).defense == fresh.defense
    kit.rules.faith.arrive(world, first=True)
    assert kit.rules.stats.derive(hero).defense == plain.defense


def test_every_fifth_kill_leaves_a_redcap_to_eat(kit):
    world = field(kit, "veshka")
    for _ in range(REDCAP_KILLS):
        slay(kit, world, victim(kit, world, 1))
    assert len(world.hero.faith.redcaps) == 1
    kit.clear_monsters(world)
    world.hero.health.hp = kit.rules.stats.max_hp(world.hero)
    kit.perform(world, "move", 1, 0)
    assert world.hero.faith.redcaps
    kit.perform(world, "move", -1, 0)
    world.hero.health.hp = 5
    kit.perform(world, "move", 1, 0)
    assert not world.hero.faith.redcaps and world.hero.health.hp > 5


def test_a_new_idea_recharges_sooner_once_per_fight(kit):
    world = field(kit, "ozmund", 10, "warrior")
    hero, key = world.hero, "brace"
    ability = kit.rules.abilities.get(key)
    usual = kit.rules.abilities.pace(hero, ability)
    hero.faith.foes, hero.faith.uses = {5}, {key: 1}
    kit.rules.abilities.spend(world, hero, ability)
    assert world.cooldowns[key] < usual
    hero.faith.uses[key] = 2
    kit.rules.abilities.spend(world, hero, ability)
    assert world.cooldowns[key] == usual


def test_kept_moments_gives_the_echo_all_health(kit):
    world = field(kit, "tamsin")
    hero = world.hero
    hero.is_echo = True
    whole = kit.rules.stats.derive(hero).max_hp
    hero.faith = FaithComponent("hroth", 10)
    assert kit.rules.stats.derive(hero).max_hp == whole // 2
