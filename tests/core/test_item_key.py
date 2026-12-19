"""
Classes or Structs:
    None

Purpose:
    This module tests the parsing of item key strings.
    Enchant, element and ammunition count suffixes must all survive a round trip.
    Old keys without a count must keep parsing exactly as before.

Description:
    Tests parse keys with ItemKey and format them back through the text property.
    Base lookups use the base_of static method that the ContentRegistry relies on.
    No game content is needed for these pure string tests.
"""

from __future__ import annotations

from aog.core.item_key import ItemKey


def test_old_keys_still_parse():
    key = ItemKey.parse("war_axe+2~fire")
    assert (key.base, key.plus, key.element, key.count) == ("war_axe", 2, "fire", 0)
    assert key.text == "war_axe+2~fire"


def test_count_suffix_round_trips():
    key = ItemKey.parse("fire_arrows+1~frost*17")
    assert (key.base, key.plus, key.element, key.count) == ("fire_arrows", 1, "frost", 17)
    assert key.text == "fire_arrows+1~frost*17"
    assert key.kind_text == "fire_arrows+1~frost"
    assert ItemKey.parse("bolts*3").with_count(0).text == "bolts"


def test_base_of_strips_every_suffix():
    for text in ("arrows", "arrows*5", "arrows+1*5", "arrows~fire*2", "arrows+2~venom"):
        assert ItemKey.base_of(text) == "arrows"


def test_enchanting_keeps_the_count():
    assert ItemKey.parse("bolts*4").with_plus(1).text == "bolts+1*4"
