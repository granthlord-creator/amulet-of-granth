"""
Classes or Structs:
    None

Purpose:
    This module tests the tooltip text for ranged gear.
    Ammunition must show its stack count, and launchers must show their volley and range.
    Ordinary gear tooltips must not change.

Description:
    Tests build an ItemDescriber from the shared content and naming system.
    Lines are plain text and colour tuples, so only the text is inspected.
    No window or font is needed for these checks.
"""

from __future__ import annotations

from aog.ui.item_describer import ItemDescriber


def texts(kit, key: str) -> list[str]:
    describer = ItemDescriber(kit.content, kit.rules.naming)
    return [text for text, _ in describer.lines(kit.world(1), key)]


def test_ammo_shows_its_count(kit):
    lines = texts(kit, "fire_arrows*12")
    assert lines[0].endswith("(12)")
    assert any("Burn" in line for line in lines)
    assert texts(kit, "arrows")[0].endswith("(30)")


def test_launcher_shows_volley_and_range(kit):
    lines = texts(kit, "twin_string_bow")
    assert any("Volley" in line for line in lines)
    assert any("Range" in line for line in lines)
    assert any("two-handed" in line for line in lines)


def test_melee_weapon_lines_are_unchanged(kit):
    lines = texts(kit, "greatsword")
    assert "Two-handed: uses both hands" in lines
    assert not any("Range" in line for line in lines)
