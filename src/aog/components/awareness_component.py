"""
Classes or Structs:
    AwarenessComponent: Whether a monster knows about the player and where it last saw them.

Purpose:
    This module stores a monster's knowledge of the player.
    Sleeping monsters stay put, while aware ones chase and remember your last position.
    A monster that reaches that spot without finding you gives up.

Description:
    AwarenessComponent is a mutable slotted dataclass with aware and last_seen.
    TimeSystem wakes monsters that see the player within range.
    The chase AI updates last_seen while the monster can see the player.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(slots=True)
class AwarenessComponent:
    aware: bool = False
    last_seen: Point | None = None

    def notice(self, point: Point) -> None:
        self.aware = True
        self.last_seen = point

    def forget(self) -> None:
        self.aware = False
        self.last_seen = None
