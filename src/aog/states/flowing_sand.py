"""
Classes or Structs:
    FlowingSand: Strategy that finds which pixels of a large hourglass hold sand.

Purpose:
    This module lets sand run and slide through the large hourglass like the real thing.
    Moving whole rows at once looked jerky, so single grains move here.
    The amount of sand never changes, no matter how the glass is held.

Description:
    FlowingSand sorts the pixels of a bulb by how low they lie and fills the lowest ones.
    The pull turns with the glass, and the surface changes from a heap into a hollow on the way.
    The shape is measured once from the HourglassPainter, and everything else follows from the
    pose.
"""

from __future__ import annotations

import numpy as np

from aog.states.glass_pose import HALF_TURN, GlassPose
from aog.ui.theme.hourglass_painter import HourglassPainter

PLATE, EDGE = 4, 3
SAND_SHARE = 0.72
SLOPE = 0.35
STREAM_GAP = 3


class FlowingSand:
    def __init__(self, width: int, height: int) -> None:
        self._shape = (width, height)
        rows, self._middle = height - PLATE * 2, width // 2
        self._neck = PLATE + rows // 2
        inside = np.zeros((width, height), dtype=bool)
        for row in range(rows):
            half = HourglassPainter.half_width(row, rows, self._middle - EDGE) - 1
            inside[self._middle - half : self._middle + half + 1, PLATE + row] = True
        self._x, self._y = np.nonzero(inside)
        self._upper = self._y < self._neck
        self._across = self._x - self._middle
        self._down = self._y - (height - 1) / 2
        self._grains = round(int(self._upper.sum()) * SAND_SHARE)

    def mask(self, pose: GlassPose, phase: int) -> np.ndarray:
        """Which pixels are sand, indexed by x and y."""
        sand = np.zeros(self._shape, dtype=bool)
        top = round(self._grains * pose.top)
        self._fill(sand, self._upper, top, pose.angle)
        self._fill(sand, ~self._upper, self._grains - top, pose.angle)
        self._pour(sand, pose, phase)
        return sand

    def _fill(self, sand: np.ndarray, bulb: np.ndarray, count: int, angle: float) -> None:
        """Put grains on the lowest places of one bulb."""
        if count <= 0:
            return
        turn = np.radians(angle)
        across, down = self._across[bulb], self._down[bulb]
        low = down * np.cos(turn) + across * np.sin(turn)
        # A heap in the lower bulb and a hollow in the upper one; on its side it lies flat.
        slope = SLOPE * (1 - abs(angle) / (HALF_TURN / 2)) * np.sign(down)
        order = np.argsort(-(low - slope * np.abs(across)), kind="stable")[:count]
        sand[self._x[bulb][order], self._y[bulb][order]] = True

    def _pour(self, sand: np.ndarray, pose: GlassPose, phase: int) -> None:
        """The thin stream from the neck down to the heap."""
        fall = self._shape[1] - PLATE - self._neck
        first = self._neck - 1 + round(fall * pose.stream_tail)
        last = self._neck - 1 + round(fall * pose.stream_head)
        for y in range(first, last):
            if (y - phase) % STREAM_GAP:
                sand[self._middle, y] = True
