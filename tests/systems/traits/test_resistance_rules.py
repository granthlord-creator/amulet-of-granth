"""
Classes or Structs:
    None

Purpose:
    This module tests how resistances from traits and worn gear are added.
    Gear must help every hero, yet it must never make one immune.
    The breakdown on the character sheet must agree with the real number.

Description:
    The limit and immunity are checked directly on ResistanceRules.
    Worn items are then tested through StatsSystem with real content.
    Every resistance must be available for all four elements.
"""

from __future__ import annotations

from aog.content.constants import RESIST_NAMES
from aog.systems.traits.resistance_rules import ResistanceRules


def test_gear_stops_at_the_limit_but_traits_can_make_immune():
    assert ResistanceRules.total(35, 200) == 75
    assert ResistanceRules.total(99, 50) == 75
    assert ResistanceRules.total(100, 0) == 100
    assert ResistanceRules.total(-30, 10) == -20


def test_every_element_has_a_perk_and_an_item(kit):
    worn = {element for item in kit.content.items.values() for element in item.resists}
    assert worn == set(RESIST_NAMES)
    world = kit.world(1)
    for key in ("fire_ward", "frost_ward", "storm_ward", "thick_blood"):
        kit.rules.perks.apply(world, kit.content.perks[key])
    resists = kit.rules.stats.derive(world.player).resists
    assert resists == {"fire": 35, "frost": 35, "storm": 35, "venom": 40}


def test_worn_gear_adds_and_is_explained(kit):
    world = kit.world(1, "warrior", "ashborn")
    world.player.equipment.slots |= {"ring1": "ring_of_haste", "cape": "ashen_mantle"}
    resists = kit.rules.stats.derive(world.player).resists
    assert resists["fire"] == 65 and resists["storm"] == 15
    parts = kit.rules.breakdown.breakdown(world, "fire")
    assert parts.total == 65
    assert sorted(source.amount for source in parts.sources) == [15, 50]
