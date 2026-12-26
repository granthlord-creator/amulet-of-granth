"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests keep poison from deciding a fight alone.
    One bite does half of what it used to do, and a second one can only double it.
    Weak poison must never wash out a strong one.

Description:
    Plain numbers cover the hero, and real monsters cover the resistances.
    The bites of real monsters are covered by the stats and race tests.
    Nothing is rolled that could change a result.
"""

from __future__ import annotations

from aog.systems.afflictions.poison_rules import PoisonRules


def test_a_dose_is_halved_and_resisted():
    assert PoisonRules.dose(3, 0) == 2
    assert PoisonRules.dose(4, 0) == 2
    assert PoisonRules.dose(4, 50) == 1
    assert PoisonRules.dose(4, 100) == 0


def test_only_two_doses_add_up():
    poison = 0
    for expected in (2, 4, 4, 4):
        poison = PoisonRules.stack(poison, 2)
        assert poison == expected
    assert PoisonRules.stack(9, 1) == 9


def test_bones_feel_little_of_any_poison(kit):
    for kind, expected in (("orc", 8), ("ghoul", 4), ("skeleton", 2)):
        for source in ("poison", "venom", "poison_dot", "blade_poison", "burn"):
            world = kit.world(3)
            kit.clear_monsters(world)
            monster = kit.spawn(world, kind, 2)
            monster.health.hp = 200
            if source == "poison":
                monster.status.poison, monster.status.poison_turns = 8, 3
            else:
                monster.status.dots[source] = [8, 3]
            kit.rules.status.tick(world, [])
            lost = 8 if source == "burn" else expected
            assert monster.health.hp == 200 - lost, (kind, source)


def test_a_burst_of_poison_is_resisted_as_well(kit):
    lost = {}
    for kind in ("orc", "skeleton"):
        world = kit.open_field(kit.world(3, "alchemist"))
        x, y = world.player.position.point
        monster = kit.place(world, kind, (x + 3, y))
        monster.health.hp = monster.health.base_max_hp = 900
        monster.status.dots["venom"] = [20, 5]
        world.player.spellbook.learn("virulent_burst")
        world.player.progression.stats["int"], world.player.mana.current = 30, 99
        assert kit.perform(world, "cast", "virulent_burst", x + 3, y) is not None
        lost[kind] = 900 - monster.health.hp
    assert 0 < lost["skeleton"] * 3 < lost["orc"]
