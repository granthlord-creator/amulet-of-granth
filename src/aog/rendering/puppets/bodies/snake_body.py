"""
Classes or Structs:
    SnakeBody: A coiled snake whose head does all the work.

Purpose:
    The Deathadder lies in a coil and only its head is ever still for a moment.
    The head sways while it waits and shoots forward when it bites.
    The coil winds along when it moves.

Description:
    SnakeBody is a Strategy on top of BaseBody with the parts head, neck and body.
    The neck always goes half as far as the head, so the two stay together.
    The winding of the coil is a light squash.
"""

from __future__ import annotations

import math

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.constants import HEAD, NECK
from aog.rendering.puppets.puppet_pose import PuppetPose

SWAY = 2.2


class SnakeBody(BaseBody):
    def stand(self, clock: float) -> PuppetPose:
        return self._reaching(math.sin(clock * SWAY) * 1.4, 0)

    def walk(self, step: int) -> PuppetPose:
        side = (1, 0, -1, 0)[step]
        return self._reaching(1 + side, 0, 1 + 0.07 * side)

    def strike(self, age: float) -> PuppetPose:
        ahead, down = at(
            (
                (0.0, (-1, 0)),
                (0.035, (-3, -1)),
                (0.07, (6, 3)),
                (0.16, (6, 3)),
                (self.strike_time, (0, 0)),
            ),
            age,
        )
        return self._reaching(ahead, down)

    @staticmethod
    def _reaching(ahead: float, down: float, wide: float = 1.0) -> PuppetPose:
        moves = {HEAD: (ahead, down), NECK: (ahead / 2, down / 2)}
        return PuppetPose.build(moves, stretch=(wide, 2 - wide))
