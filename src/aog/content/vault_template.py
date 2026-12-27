"""
Classes or Structs:
    VaultTemplate: Frozen hand-made set-piece that is stamped into open floor.

Purpose:
    This module describes the small themed rooms that give floors their character.
    Vaults add loot spots, extra monsters, pillars and decoration in fixed shapes.
    Keeping them as text rows makes them easy to draw and edit by hand.

Description:
    VaultTemplate is a frozen slotted dataclass loaded from vaults json.
    Each row uses hash for wall, dot for floor, P for pillar, dollar for loot and M for a monster.
    The letters b and a mark cosmetic bones and ash, and min_floor delays a vault to deeper floors.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class VaultTemplate:
    key: str
    rows: tuple[str, ...]
    min_floor: int = 1
    guests: tuple[str, ...] = ()
    upright: bool = False
    unique: bool = False

    @property
    def width(self) -> int:
        return len(self.rows[0])

    @property
    def height(self) -> int:
        return len(self.rows)
