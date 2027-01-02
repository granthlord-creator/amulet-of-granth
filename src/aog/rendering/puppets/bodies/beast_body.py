"""
Classes or Structs:
    BeastBody: An animal on four legs.

Purpose:
    Rats, dogs and wolves run instead of walking.
    Their legs reach out together and gather under the body, and the back bends with them.
    They attack by jumping at their prey.

Description:
    BeastBody is a Strategy on top of BaseBody for figures that are drawn from the side, facing
    right.
    The near and far legs move in pairs, which reads better than a true gait at this size.
    A dead animal rolls onto its back.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.constants import (
    BACK_FAR,
    BACK_NEAR,
    BODY,
    FRONT_FAR,
    FRONT_NEAR,
    HEAD,
    HURT_TIME,
    TAIL,
)
from aog.rendering.puppets.puppet_pose import Move, PuppetPose

PANT, WAG = 1.1, 2.5
REACHES, LEAPS = (0, 2, 1, -2), (-1, -3, -1, 0)


class BeastBody(BaseBody):
    fall_turn = -180.0

    def stand(self, clock: float) -> PuppetPose:
        return PuppetPose.build(
            {
                TAIL: (0, -1 if clock * WAG % 1 > 0.5 else 0),
                HEAD: (0, 1 if clock / PANT % 1 > 0.55 else 0),
            }
        )

    def walk(self, step: int) -> PuppetPose:
        return self._stretched(REACHES[step], LEAPS[step])

    def strike(self, age: float) -> PuppetPose:
        ahead, up, reach = at(
            (
                (0.0, (-1, 0, -1)),
                (0.03, (-2, 0, -2)),
                (0.07, (5, -3, 2)),
                (0.16, (5, -1, 2)),
                (self.strike_time, (0, 0, 0)),
            ),
            age,
        )
        pose = self._stretched(reach, up)
        return PuppetPose(pose.moves, (round(ahead), 0))

    def hurt(self, age: float) -> PuppetPose:
        (push,) = at(((0.0, (-3,)), (0.1, (-2,)), (HURT_TIME, (0,))), age)
        low = 1 if push < -1 else 0
        return PuppetPose.build({HEAD: (-low, low), TAIL: (0, 2 * low)}, shift=(push, 0))

    @staticmethod
    def _stretched(reach: float, up: float) -> PuppetPose:
        moves: dict[str, Move] = {
            BODY: (0, up),
            HEAD: (1 if reach > 0 else 0, up + (1 if reach > 1 else 0)),
            TAIL: (-1 if reach > 0 else 0, up + 1),
            BACK_NEAR: (-reach, up * 0.6),
            BACK_FAR: (-reach, up * 0.6),
            FRONT_NEAR: (reach, up * 0.6),
            FRONT_FAR: (reach, up * 0.6),
        }
        return PuppetPose.build(moves)
