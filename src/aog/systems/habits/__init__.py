"""
Classes or Structs:
    None

Purpose:
    This package holds the habits that make each weapon fight in its own way.
    A sword answers a dodge, a mace breaks armour and a longbow opens a fight.
    Abilities keep their own rules, so habits only change normal attacks, shots and spells.

Description:
    Every habit is a number in the hero's modifiers that the main weapon brings along.
    Small rule classes read these numbers at the moment they matter.
    What a habit has to remember lives in the StatusComponent, so rewinds restore it.
"""

from __future__ import annotations

