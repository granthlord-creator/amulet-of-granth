"""
Classes or Structs:
    RobedBody: Somebody whose feet are hidden under a long robe.

Purpose:
    Cultists, shamans and the Queen have no legs to show.
    They glide with a slight sway, and their staff swings along.
    With their weapon and their spells they move like anybody else.

Description:
    RobedBody is a Strategy on top of UprightBody that only replaces the walk.
    The head stays a little behind the body, which makes the robe look soft.
    FloatingBody builds on it for those who don't touch the ground.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.upright_body import UPPER, UprightBody
from aog.rendering.puppets.constants import BODY, EAR_LEFT, EAR_RIGHT, HAND, HEAD
from aog.rendering.puppets.puppet_pose import Move, PuppetPose


class RobedBody(UprightBody):
    def walk(self, step: int) -> PuppetPose:
        side, up = (1, 0, -1, 0)[step], -1 if step % 2 == 0 else 0
        moves: dict[str, Move] = {name: (0, up) for name in UPPER}
        for name in (HEAD, EAR_LEFT, EAR_RIGHT):
            moves[name] = (side, up)
        moves[BODY] = (0, up)
        moves[HAND] = (0, up, 5 * side)
        return PuppetPose.build(moves)
