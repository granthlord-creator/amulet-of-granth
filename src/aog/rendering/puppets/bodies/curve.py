"""
Classes or Structs:
    None

Purpose:
    Every motion is a short list of positions and the moments at which they are reached.
    This module finds the position in between.
    It keeps the bodies short and easy to adjust.

Description:
    A curve is a tuple of (moment, values) pairs in rising order.
    The function at goes straight from one pair to the next.
    Before the first and after the last pair the values stand still.
"""

from __future__ import annotations

Curve = tuple[tuple[float, tuple[float, ...]], ...]


def at(curve: Curve, moment: float) -> tuple[float, ...]:
    for (start, low), (end, high) in zip(curve, curve[1:]):
        if moment <= end:
            share = max(0.0, (moment - start) / (end - start))
            return tuple(a + (b - a) * share for a, b in zip(low, high))
    return curve[-1][1]
