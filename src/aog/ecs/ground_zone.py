"""
Classes or Structs:
    GroundZone: A patch of tiles under a lingering effect such as grasping hands or flames.

Purpose:
    This module stores area effects that stay on the ground for several turns.
    Spells like Fetid Hands keep hurting and slowing whoever stands in them.
    Keeping zones in the world means rewinds and peeks see them exactly as they were.

Description:
    GroundZone is a mutable slotted dataclass that lists its tiles and the turns it has left.
    The effect_key picks a zone effect Strategy from the ZoneEffectRegistry each tick.
    The hurts_player flag says whose enemies it harms, so monster zones spare monsters.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Color, Point


@dataclass(slots=True)
class GroundZone:
    zid: int
    owner_eid: int
    effect_key: str
    tiles: tuple[Point, ...]
    turns_left: int
    power: int = 0
    hurts_player: bool = False
    hurts_all: bool = False
    color: Color = (120, 160, 80)
    data: dict[str, int | str] = field(default_factory=dict)

    def covers(self, point: Point) -> bool:
        return point in self.tiles
