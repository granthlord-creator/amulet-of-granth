"""
Classes or Structs:
    ElementTouch: What one elemental hit did to the mark on its victim.

Purpose:
    This module names the three outcomes of an elemental hit.
    Abilities switch to the next element after a mark, but not after a reaction.
    A plain yes or no could not tell a new mark from nothing at all.

Description:
    ElementTouch is a small enum returned by ElementReactions.
    NONE means that the hit left everything as it was.
    MARKED and REACTED exclude each other for a single victim.
"""

from __future__ import annotations

from enum import Enum, auto


class ElementTouch(Enum):
    NONE = auto()
    MARKED = auto()
    REACTED = auto()
