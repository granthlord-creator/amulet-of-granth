"""
Classes or Structs:
    AwarenessComponent: Whether a monster knows about the player, or how close it is to that.

Purpose:
    This module stores a monster's knowledge of the player.
    Sleeping monsters stay put, while aware ones chase and remember your last position.
    A monster that reaches that spot without finding you gives up.

Description:
    AwarenessComponent is a mutable slotted dataclass with aware, last_seen and suspicion.
    StealthSystem raises suspicion while an unaware monster can see the player.
    The chase AI updates last_seen, and met remembers for good that it once knew the player.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(slots=True)
class AwarenessComponent:
    aware: bool = False
    last_seen: Point | None = None
    suspicion: int = 0
    lost_turns: int = 0
    wary: bool = False
    blind_goal: Point | None = None
    met: bool = False
    seen_asleep: bool = False
    ambushed: bool = False

    def notice(self, point: Point) -> None:
        self.aware = True
        self.last_seen = point
        self.suspicion = self.lost_turns = 0

    def forget(self) -> None:
        self.aware = False
        self.last_seen = None
        self.suspicion = self.lost_turns = 0
