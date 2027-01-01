"""
Classes or Structs:
    GlassPose: Frozen moment in the endless cycle of the large hourglass.

Purpose:
    This module decides what the big hourglass does at every moment of its cycle.
    The sand runs out, rests for a moment and then the glass turns over.
    The last moment of a cycle looks exactly like the first one, so the loop has no seam.

Description:
    GlassPose is a frozen slotted dataclass that is made from the clock alone.
    Halfway through the turn it swaps the bulbs and turns from the other side, which is the same
    picture.
    That way light and brass are always painted the right way up when the glass stands still.
"""

from __future__ import annotations

from dataclasses import dataclass

RUN_SHARE, REST_SHARE = 0.78, 0.04
STREAM_SHARE = 0.03
HALF_TURN = 180.0


@dataclass(frozen=True, slots=True)
class GlassPose:
    """Sand in the upper bulb from 0 to 1, the angle, and the two ends of the stream."""

    top: float
    angle: float = 0.0
    stream_head: float = 0.0
    stream_tail: float = 0.0

    @classmethod
    def at(cls, clock: float, cycle: float) -> GlassPose:
        progress = clock % cycle / cycle
        if progress < RUN_SHARE + STREAM_SHARE:
            head = min(1.0, progress / STREAM_SHARE)
            tail = max(0.0, (progress - RUN_SHARE) / STREAM_SHARE)
            return cls(max(0.0, 1 - progress / RUN_SHARE), 0.0, head, tail)
        start = RUN_SHARE + REST_SHARE
        t = max(0.0, (progress - start) / (1 - start))
        angle = t * t * t * (t * (t * 6 - 15) + 10) * HALF_TURN
        if angle < HALF_TURN / 2:
            return cls(0.0, angle)
        return cls(1.0, angle - HALF_TURN)
