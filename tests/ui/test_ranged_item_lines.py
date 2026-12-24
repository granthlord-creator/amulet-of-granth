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

from dataclasses import replace

import pytest

from aog.ui.item_describer import ItemDescriber

TWIN_BOW = "twin_bow"


@pytest.fixture(autouse=True)
def twin_bow(kit, monkeypatch):
    """No bow shoots twice until traits exist, so the tests bring their own."""
    double = replace(kit.content.items["oak_hunting_bow"], key=TWIN_BOW, shots=2)
    monkeypatch.setitem(kit.content.items, TWIN_BOW, double)


def texts(kit, key: str) -> list[str]:
    describer = ItemDescriber(kit.content, kit.rules.naming)
    return [text for text, _ in describer.lines(kit.world(1), key)]


def test_ammo_shows_its_count(kit):
    lines = texts(kit, "fire_arrows*12")
    assert lines[0].endswith("(12)")
    assert any("Burn" in line for line in lines)
    assert texts(kit, "arrows")[0].endswith("(30)")


def test_launcher_shows_volley_and_range(kit):
    lines = texts(kit, TWIN_BOW)
    assert any("Volley" in line for line in lines)
    assert any("Range" in line for line in lines)
    assert any("two-handed" in line for line in lines)


def test_melee_weapon_lines_are_unchanged(kit):
    lines = texts(kit, "iron_greatsword")
    assert "Two-handed: uses both hands" in lines
    assert not any("Range" in line for line in lines)
