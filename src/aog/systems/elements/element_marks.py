"""
Classes or Structs:
    ElementMarks: Reads and writes the elemental mark on an enemy.

Purpose:
    This module keeps the one mark an enemy can carry.
    A new mark takes the place of an old one, so there is never a stack to count.
    Marks fade by themselves like every other timed effect on an enemy.

Description:
    A mark is a buff whose key is MARK_PREFIX and the element.
    StatusSystem lets it run out, and rewinding copies it with the other buffs.
    ElementMarks is stateless and never decides about reactions.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.elements.constants import ELEMENTS, MARK_PREFIX, MARK_TURNS


class ElementMarks:
    @staticmethod
    def of(target: Entity) -> str:
        """The element of the mark on this enemy, or an empty text."""
        return next((e for e in ELEMENTS if MARK_PREFIX + e in target.status.buffs), "")

    @classmethod
    def put(cls, target: Entity, element: str) -> None:
        cls.clear(target)
        target.status.buffs[MARK_PREFIX + element] = MARK_TURNS

    @staticmethod
    def clear(target: Entity) -> None:
        for element in ELEMENTS:
            target.status.buffs.pop(MARK_PREFIX + element, None)
