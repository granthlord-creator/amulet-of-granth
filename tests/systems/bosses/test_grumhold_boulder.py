"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests keep Grumhold's boulder apart from the one heroes learn.
    Balancing the spell must never change his fight by accident.
    Heroes must never learn the version of the boss.

Description:
    Spell data is compared directly, without fighting the boss.
    The drawn effect is shared, so it is checked by its picture files.
    The boss's own spell list shows which version he throws.
"""

from __future__ import annotations

from aog.effects.vfx.effect_book import EffectBook


def test_grumhold_throws_his_own_boulder(kit):
    spells = kit.content.spells
    assert kit.content.monsters["grumhold"].spells == ("grumhold_boulder",)
    assert spells["grumhold_boulder"].effects[0].num("power") == 25
    assert spells["boulder"].effects[0].num("power") == 18
    assert "grumhold_boulder" not in kit.rules.spells.keys


def test_both_boulders_look_the_same():
    book = EffectBook.shared()
    assert book.get("grumhold_boulder").tracks == book.get("boulder").tracks
