"""
Classes or Structs:
    TwinLinker: Tells the twins of a group who their other half is.

Purpose:
    This module makes sure that a fallen twin is only ever raised by its own partner.
    Two pairs can then share a floor without mixing up their dead.
    Every place that spawns a group can use the same rule.

Description:
    TwinLinker is stateless and pairs the twins of one group in their order.
    Each one stores the other's entity id in its BrainComponent.
    A twin without a partner simply dies like any other monster.
"""

from __future__ import annotations

from aog.content.constants import GRAVE_TWIN
from aog.ecs.entity import Entity


class TwinLinker:
    @staticmethod
    def link(group: list[Entity]) -> None:
        twins = [m for m in group if m.monster is not None and m.monster.kind == GRAVE_TWIN]
        for one, other in zip(twins[::2], twins[1::2]):
            one.monster.brain.twin, other.monster.brain.twin = other.eid, one.eid
