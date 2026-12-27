"""
Classes or Structs:
    None (package marker for the numbers in skill tooltips).

Purpose:
    This package turns what a skill does into the lines of its tooltip.
    Abilities, spells, tomes and talent cards all show their numbers in the same order.
    The player learns the form once and can compare any two skills at a glance.

Description:
    SpellFacts reads the effects of a spell and names each of them with its numbers.
    SkillLines adds cost, cooldown and range and gives every line its colour.
    TomeLines shows what a spell tome would teach this hero.
"""

from __future__ import annotations
