"""
Classes or Structs:
    ChampionComponent: What makes one monster a Champion, and what it is up to.

Purpose:
    This module stores the traits of a Champion next to the rest of its monster data.
    Powers that build up over time need memory, such as growing speed or stolen Sands.
    Keeping it all in a component means that rewinding time restores it exactly.

Description:
    ChampionComponent is a slotted dataclass held by the MonsterComponent.
    It lists the power and modifiers, and counts pace, banked healing and stolen Sands.
    The past field remembers place and health for the last turns, oldest first.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(slots=True)
class ChampionComponent:
    power: str
    modifiers: tuple[str, ...] = ()
    might: int = 0
    pace: int = 0
    leech: int = 0
    sand: int = 0
    past: tuple[tuple[Point, int], ...] = ()
    returned: bool = False

    def has(self, trait: str) -> bool:
        return trait == self.power or trait in self.modifiers

    def settle(self) -> None:
        """Forget what only makes sense on the floor where it happened."""
        self.pace = 0
        self.past = ()
