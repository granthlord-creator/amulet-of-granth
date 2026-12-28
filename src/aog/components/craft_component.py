"""
Classes or Structs:
    CraftComponent: Data component with the small memory that race and class powers need.

Purpose:
    This component remembers what a hero's special powers are in the middle of.
    It counts Kunai, blood debt, poured potions, a running start, hurled weapons and much more.
    Keeping it in plain data lets rewinding, peeking and saving copy it exactly.

Description:
    CraftComponent is a mutable slotted dataclass that only heroes carry.
    The systems of each class read and change its fields, and it holds no rules of its own.
    The aegis_blast field is the reach of a waiting explosion, and zero when there is none.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Point

KUNAI_HELD = 3
# Where a hurled weapon lies: the floor, the tile, the item and the hand it came from.
ThrownWeapon = tuple[int, Point, str, str]


@dataclass(slots=True)
class CraftComponent:
    run_dx: int = 0
    run_dy: int = 0
    run_length: int = 0
    kunai: int = KUNAI_HELD
    kunai_wait: int = 0
    debt: int = 0
    debt_turns: int = 0
    brew: str = ""
    brew_bombs: int = 0
    tasted: list[str] = field(default_factory=list)
    long_brew: str = ""
    aegis_up: bool = False
    aegis_taken: int = 0
    aegis_blast: int = 0
    flow_tick: int = -1
    flow_used: int = 0
    stand_in: int = -1
    crane_tick: int = -1
    tiger_foe: int = -1
    tiger_hits: int = 0
    tiger_tick: int = 0
    counter_tick: int = -1
    countered: list[int] = field(default_factory=list)
    element_turn: int = 0
    mist: int = 0
    erased_health: int = 0
    wounds: list[int] = field(default_factory=list)
    thrown: list[ThrownWeapon] = field(default_factory=list)

    def stop_running(self) -> None:
        self.run_dx = self.run_dy = self.run_length = 0

    def run(self, dx: int, dy: int) -> None:
        """Count one more step in a straight line, or start a new line."""
        straight = (dx, dy) == (self.run_dx, self.run_dy)
        self.run_length = self.run_length + 1 if straight else 1
        self.run_dx, self.run_dy = dx, dy

    def end_aegis(self, reach: int) -> None:
        """Close the memory of an Aegis; any pain it saw waits to explode at this reach."""
        self.aegis_blast = reach if self.aegis_up and self.aegis_taken else 0
        self.aegis_up = False
