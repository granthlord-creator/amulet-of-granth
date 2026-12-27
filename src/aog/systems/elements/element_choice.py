"""
Classes or Structs:
    ElementChoice: The elements a hero has picked and the one that comes next.

Purpose:
    This module answers which element the abilities of an Elementalist use now.
    The picks are talents, so they are saved and rewound together with the rest of the path.
    Only the place in the row has to be remembered on its own.

Description:
    ElementChoice is stateless and works on the hero's progression and CraftComponent.
    Elements take turns in the order in which they were picked.
    A hero who has picked nothing yet uses fire, so previews never break.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.elements.constants import ELEMENTS, FIRE, TALENT_PREFIX


class ElementChoice:
    @staticmethod
    def known(player: Entity) -> tuple[str, ...]:
        """The picked elements in the order in which they were picked."""
        talents = player.progression.talents if player.progression is not None else []
        picked = (key for key in talents if key.startswith(TALENT_PREFIX))
        names = (key.removeprefix(TALENT_PREFIX) for key in picked)
        return tuple(name for name in names if name in ELEMENTS)

    @classmethod
    def next(cls, player: Entity) -> str:
        known = cls.known(player)
        if not known or player.craft is None:
            return FIRE
        return known[player.craft.element_turn % len(known)]

    @classmethod
    def switch(cls, player: Entity) -> None:
        known = cls.known(player)
        if known and player.craft is not None:
            player.craft.element_turn = (player.craft.element_turn + 1) % len(known)
