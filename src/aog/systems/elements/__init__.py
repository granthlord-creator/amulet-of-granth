"""
Classes or Structs:
    None (package marker for the rules of the Elementalist).

Purpose:
    This package holds elemental marks and what happens when two elements meet.
    Every elemental hit of an Elementalist passes through it, whether from an ability or a spell.
    Other classes cast the same spells without ever leaving a mark.

Description:
    The constants module holds the balance numbers and shared keys.
    ElementReactions decides what a hit does, and ElementStrike adds the damage of an ability.
    Marks live in the status buffs of an enemy, so rewinding stays exact.
"""

from __future__ import annotations
