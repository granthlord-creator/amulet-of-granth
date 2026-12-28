"""
Classes or Structs:
    None

Purpose:
    This module tests that weapons with a mood tell the player what they really do.
    A Jealous weapon looked broken, because no number moved and nothing named its rival.
    The comparison, the character sheet and the tooltip must all agree with the rules.

Description:
    A warrior carries and wears Awakened swords made from ordinary item keys.
    Numbers are compared with the SetupTraits rule that real hits use.
    The tooltip lines are checked for worn items and for items in the bag.
"""

from __future__ import annotations

import pytest

from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.inventory.jealousy_lines import JealousyLines
from aog.ui.theme.constants import GAIN, LOSS

PLAIN, JEALOUS = "elven_sword", "elven_sword@awakened5.jealous"
RIVAL = "steel_helm@awakened3.watchful"


@pytest.fixture
def world(kit):
    world = kit.world(3)
    world.player.equipment.slots["hand1"] = PLAIN
    world.player.inventory.cells[0] = JEALOUS
    return world


def test_the_comparison_shows_only_the_numbers_that_change(kit, world):
    low = kit.rules.stats.derive(world.player).phys_min
    gain = round(low * 1.4) - low
    assert GearComparison.lines(world, kit.rules, 0) == [(f"Damage +{gain}", GAIN)]
    world.player.equipment.slots["helmet"] = RIVAL
    assert "Nothing changes" in GearComparison.lines(world, kit.rules, 0)[0]


def test_the_character_sheet_counts_the_mood(kit, world):
    before = kit.rules.breakdown.breakdown(world, "damage").total
    world.player.equipment.slots["hand1"] = JEALOUS
    parts = kit.rules.breakdown.breakdown(world, "damage")
    assert parts.total == round(before * 1.4)
    assert sum(source.amount for source in parts.sources) == parts.total
    stats = kit.rules.stats.derive(world.player)
    assert parts.total == SetupTraits.shown(stats.phys_min, stats.mods)


def test_a_jealous_weapon_names_its_rival(kit, world):
    slots = world.player.equipment.slots
    assert not JealousyLines.of(world, kit.rules, JEALOUS)
    slots["helmet"] = RIVAL
    name = kit.rules.naming.name(world, RIVAL)
    [(text, color)] = JealousyLines.of(world, kit.rules, JEALOUS)
    assert text == f"Its bonus would be off: {name} is Awakened too." and color == LOSS
    slots["hand1"] = JEALOUS
    [(text, _)] = JealousyLines.of(world, kit.rules, JEALOUS, worn=True)
    assert text.startswith("Its bonus is off:")
    slots.pop("helmet")
    assert not JealousyLines.of(world, kit.rules, JEALOUS, worn=True)
    slots["hand1"] = PLAIN
    assert not JealousyLines.of(world, kit.rules, JEALOUS, worn=True)
    assert not JealousyLines.of(world, kit.rules, PLAIN)
