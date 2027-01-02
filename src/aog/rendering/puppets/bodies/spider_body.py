"""
Classes or Structs:
    SpiderBody: A spider with two bundles of legs around its body.

Purpose:
    A Cave Spider should make the skin crawl.
    Its legs twitch while it waits and scuttle when it moves.
    It rears up before it bites.

Description:
    SpiderBody is a Strategy on top of BaseBody that uses the arms of a puppet as leg bundles.
    The two sides always move against each other.
    Its many small steps per tile make it look fast.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.constants import BODY, WING_LEFT, WING_RIGHT
from aog.rendering.puppets.puppet_pose import PuppetPose

TWITCH_GAP, TWITCH_TIME, BREATH = 1.9, 0.14, 1.3


class SpiderBody(BaseBody):
    steps_per_tile = 3
    fall_turn = -180.0

    def stand(self, clock: float) -> PuppetPose:
        twitch = clock % TWITCH_GAP
        return PuppetPose.build(
            {
                BODY: (0, 1 if clock / BREATH % 1 > 0.5 else 0),
                WING_LEFT: (0, -1 if twitch < TWITCH_TIME else 0),
                WING_RIGHT: (0, -1 if TWITCH_TIME < twitch < 2 * TWITCH_TIME else 0),
            }
        )

    def walk(self, step: int) -> PuppetPose:
        side = (1, 0, -1, 0)[step]
        return PuppetPose.build(
            {
                BODY: (0, -1 if step % 2 else 0),
                WING_LEFT: (side, min(0, side), 5 * side),
                WING_RIGHT: (-side, min(0, -side), 5 * side),
            }
        )

    def strike(self, age: float) -> PuppetPose:
        ahead, up, rear = at(
            (
                (0.0, (-1, 0, 0)),
                (0.035, (-2, -3, 20)),
                (0.07, (5, 1, -5)),
                (0.16, (5, 0, 0)),
                (self.strike_time, (0, 0, 0)),
            ),
            age,
        )
        moves = {BODY: (0, up), WING_LEFT: (0, up / 2, rear), WING_RIGHT: (0, up / 2, -rear)}
        return PuppetPose.build(moves, shift=(ahead, 0))
