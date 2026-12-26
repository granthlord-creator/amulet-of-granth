"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests keep poison from deciding a fight alone.
    One bite does half of what it used to do, and a second one can only double it.
    Weak poison must never wash out a strong one.

Description:
    PoisonRules is stateless, so plain numbers are enough here.
    The bites of real monsters are covered by the stats and race tests.
    No randomness is involved.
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
