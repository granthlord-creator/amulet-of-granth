"""
Classes or Structs:
    StatusComponent: Poison, bleeding and timed buffs on an entity.

Purpose:
    This module stores the lingering effects that tick every turn.
    Poison stacks per bite, bleeding scales with maximum health and buffs run out after a while.
    Keeping them together lets the StatusSystem tick them in one place.

Description:
    StatusComponent is a mutable slotted dataclass with poison and bleed amounts and turns left.
    Buffs map a buff key to turns left, and dots map a damage kind to its power and turns left.
    StatusSystem decrements every timer once per hundred time units.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class StatusComponent:
    poison: int = 0
    poison_turns: int = 0
    bleed: int = 0
    bleed_turns: int = 0
    ward: int = 0
    ward_turns: int = 0
    buffs: dict[str, int] = field(default_factory=dict)
    dots: dict[str, list[int]] = field(default_factory=dict)
    poison_trail: tuple[int, int] | None = None
    spiked: int = 0
    keen_venom: bool = False
    jumped_venom: bool = False
    spent: set[str] = field(default_factory=set)
    met: set[str] = field(default_factory=set)
    flurry: int = 0
    stamps: dict[str, int] = field(default_factory=dict)
    last_spell: str = ""

    def clear_poison(self) -> None:
        self.poison = self.poison_turns = 0

    def clear_ward(self) -> None:
        self.ward = self.ward_turns = 0

    def clear_bleed(self) -> None:
        self.bleed = self.bleed_turns = 0
