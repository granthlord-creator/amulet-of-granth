"""
Classes or Structs:
    BlobBody: A heap of slime that hops and wobbles.

Purpose:
    A slime has no parts that could move.
    It is squashed and stretched instead, which is how soft things move.
    When it dies, it melts into a flat puddle.

Description:
    BlobBody is a Strategy on top of BaseBody that only uses the stretch and the shift of a
    pose.
    The feet stay on the ground, so a flat slime is also a wide one.
    The steps of its walk are one hop.
"""

from __future__ import annotations

import math

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.constants import HURT_TIME
from aog.rendering.puppets.puppet_pose import PuppetPose

WOBBLE = 3.2
HOP = (((1.1, 0.85), 0), ((0.9, 1.15), -2), ((0.95, 1.1), -4), ((1.0, 1.0), -1))


class BlobBody(BaseBody):
    def stand(self, clock: float) -> PuppetPose:
        wave = math.sin(clock * WOBBLE) * 0.06
        return PuppetPose.build({}, stretch=(1 + wave, 1 - wave))

    def walk(self, step: int) -> PuppetPose:
        stretch, up = HOP[step]
        return PuppetPose.build({}, stretch=stretch, shift=(0, up))

    def strike(self, age: float) -> PuppetPose:
        ahead, up, wide, tall = at(
            (
                (0.0, (-1, 0, 1.1, 0.85)),
                (0.03, (-2, 0, 1.2, 0.75)),
                (0.07, (5, -4, 0.85, 1.2)),
                (0.16, (5, 0, 1.25, 0.75)),
                (self.strike_time, (0, 0, 1, 1)),
            ),
            age,
        )
        return PuppetPose.build({}, shift=(ahead, up), stretch=(wide, tall))

    def hurt(self, age: float) -> PuppetPose:
        push, wide = at(((0.0, (-2, 0.75)), (0.1, (-2, 1.2)), (HURT_TIME, (0, 1))), age)
        return PuppetPose.build({}, shift=(push, 0), stretch=(wide, 2 - wide))

    def fall(self, share: float) -> PuppetPose:
        return PuppetPose.build({}, stretch=(1 + 0.4 * share, 1 - 0.7 * share))
