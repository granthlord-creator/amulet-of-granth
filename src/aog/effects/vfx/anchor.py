"""
Classes or Structs:
    Anchor: A point an effect holds on to, on a creature or on a tile.

Purpose:
    Effects must follow a hero who steps away and a foe who is knocked back.
    An anchor with a creature moves with its picture, and one without stays in place.
    When the creature dies, the anchor keeps the last place it was seen at.

Description:
    Anchor is a small mutable slotted dataclass measured in map pixels.
    The on_tile factory builds one from a tile, and follow moves it with a VisualTracker.
    Several parts of one effect share a single anchor.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.visual_tracker import VisualTracker

NOBODY = -1


@dataclass(slots=True)
class Anchor:
    x: float
    y: float
    eid: int = NOBODY

    @classmethod
    def on_tile(cls, x: int, y: int, eid: int = NOBODY) -> Anchor:
        return cls(*Camera.tile_center(x, y), eid)

    @property
    def tile(self) -> tuple[int, int]:
        return int(self.x // TILE), int(self.y // TILE)

    def follow(self, visuals: VisualTracker) -> None:
        visual = visuals.get(self.eid) if self.eid != NOBODY else None
        if visual is not None:
            self.x = (visual.px + 0.5) * TILE + visual.ox
            self.y = (visual.py + 0.5) * TILE + visual.oy
