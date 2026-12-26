"""
Classes or Structs:
    ElementForecast: Says in a few words what an element would do to an enemy.

Purpose:
    This module lets the player see a reaction before it happens.
    The words appear next to the aiming cursor of abilities and spells.
    Nothing in the world is changed by asking.

Description:
    ElementForecast is stateless and follows the same order as ElementReactions.
    An enemy that has already reacted this turn is named as well.
    An empty text means that there is nobody to talk about.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.elements.constants import EARTH, FIRE, FROST, LIGHTNING, REACTED
from aog.systems.elements.element_control import ElementControl
from aog.systems.elements.element_marks import ElementMarks


class ElementForecast:
    @staticmethod
    def of(target: Entity | None, element: str) -> str:
        if target is None or target.is_player:
            return ""
        first = ElementMarks.of(target)
        if first in ("", element):
            return f"leaves a {element} mark"
        if REACTED in target.status.buffs:
            return "it has already reacted this turn"
        if element == FIRE:
            return "EXPLODES"
        if element == LIGHTNING:
            return "JUMPS to another enemy"
        if element in (FROST, EARTH):
            if not ElementControl.stoppable(target):
                return "slows it"
            return "FREEZES" if element == FROST else "ROOTS"
        return f"SPREADS its {first} mark"
