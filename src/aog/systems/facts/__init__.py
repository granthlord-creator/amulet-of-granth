"""
Classes or Structs:
    None (package marker for the numbers behind skills).

Purpose:
    This package answers how hard a skill hits in the hands of this hero.
    A tooltip that only says that something hurts leaves the player guessing.
    The rules themselves supply every number, so the text can never fall behind.

Description:
    Fact is one line such as Damage: 12 to 14, and TurnText puts durations into words.
    DamageForecast works out blows, shots and magic before a target is known.
    Abilities list their own facts, and the interface decides how to show them.
"""

from __future__ import annotations
