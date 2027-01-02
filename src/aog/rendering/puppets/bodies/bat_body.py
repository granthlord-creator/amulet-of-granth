"""
Classes or Structs:
    BatBody: A small flyer that never stops beating its wings.

Purpose:
    A bat that hangs still in the air looks like a sticker.
    Its wings beat all the time, and faster when it moves.
    It attacks by diving at its prey.

Description:
    BatBody is a Strategy on top of BaseBody with two wings and a body.
    The body rises when the wings go down, which makes the flight believable.
    A dead bat drops out of the air and lands on its back.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.constants import WING_LEFT, WING_RIGHT
from aog.rendering.puppets.puppet_pose import PuppetPose

BEATS = 3.0
# How far the wings are turned down, and how high that lifts the body.
FLAPS = ((-25, 1), (0, 0), (30, -1), (0, 0))


class BatBody(BaseBody):
    steps_per_tile = 6
    fall_turn = -180.0

    def stand(self, clock: float) -> PuppetPose:
        return self._flap(int(clock * BEATS * len(FLAPS)) % len(FLAPS))

    def walk(self, step: int) -> PuppetPose:
        return self._flap(step)

    def strike(self, age: float) -> PuppetPose:
        ahead, down = at(
            (
                (0.0, (-1, -2)),
                (0.03, (-2, -4)),
                (0.07, (6, 3)),
                (0.14, (6, 2)),
                (self.strike_time, (0, 0)),
            ),
            age,
        )
        return self._flap(0 if ahead > 2 else 2, ahead, down)

    @staticmethod
    def _flap(beat: int, ahead: float = 0, down: float = 0) -> PuppetPose:
        turn, lift = FLAPS[beat]
        moves = {WING_LEFT: (0, 0, -turn), WING_RIGHT: (0, 0, turn)}
        return PuppetPose.build(moves, shift=(ahead, down + lift))
