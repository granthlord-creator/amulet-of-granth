"""
Classes or Structs:
    PeekFrame: Frozen picture of the world one future turn ahead.
    FuturePreview: Frozen list of peek frames tagged with the timeline revision they belong to.

Purpose:
    This module carries the result of a future simulation back to the main thread.
    The renderer draws ghost monsters from the frames and the HUD warns if you would die.
    The revision tag lets stale previews be thrown away after the player acts.

Description:
    Both classes are frozen slotted dataclasses holding only tuples and numbers.
    PeekFrame stores monster positions as eid, x and y triples with a lookup helper.
    FuturePreview pairs those frames with the revision and the number of turns asked for.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point


@dataclass(frozen=True, slots=True)
class PeekFrame:
    positions: tuple[tuple[int, int, int], ...]
    player_hp: int
    player_alive: bool

    def position_of(self, eid: int) -> Point | None:
        for other, x, y in self.positions:
            if other == eid:
                return x, y
        return None

    def position_map(self) -> dict[int, Point]:
        return {eid: (x, y) for eid, x, y in self.positions}


@dataclass(frozen=True, slots=True)
class FuturePreview:
    revision: int
    turns: int
    frames: tuple[PeekFrame, ...]
