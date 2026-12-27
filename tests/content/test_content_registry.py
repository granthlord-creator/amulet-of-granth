"""
Classes or Structs:
    None

Purpose:
    This module tests the loaded game content.
    Every piece of gear must fit at least one equipment slot.
    Item keys with enchantments must still find their base template.

Description:
    Tests read item templates from the ContentRegistry built by the GameKit fixture.
    Consumables are skipped because they are used, not worn.
    Enchanted keys are looked up through ContentRegistry.item.
"""

from __future__ import annotations


def test_all_items_fit_their_slots(kit):
    for item in kit.content.items.values():
        if item.consumable:
            continue
        assert item.slots, item.key


def test_enchanted_keys_resolve_to_their_base(kit):
    assert kit.content.item("rusty_sword+2~fire").key == "rusty_sword"
