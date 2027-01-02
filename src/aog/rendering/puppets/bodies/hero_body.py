"""
Classes or Structs:
    HeroBody: The hero, who knows special moves on top of the common ones.

Purpose:
    Only heroes use abilities, so only they need the moves for them.
    Everything else they do like anybody on two legs.
    An Echo has the same body, and so it repeats the moves as well.

Description:
    HeroBody is a Strategy on top of UprightBody.
    It looks for a Technique first and falls back to the common motions.
    The time is cut into frames in the same way, so pictures can be shared.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.techniques import TECHNIQUES
from aog.rendering.puppets.bodies.upright_body import UprightBody
from aog.rendering.puppets.constants import FRAMES_PER_SECOND
from aog.rendering.puppets.performance import Performance
from aog.rendering.puppets.puppet_pose import PuppetPose


class HeroBody(UprightBody):
    def show(self, act: Performance, clock: float) -> PuppetPose:
        technique = TECHNIQUES.get(act.motion)
        if technique is not None and act.age < technique.length:
            return technique.pose(int(act.age * FRAMES_PER_SECOND) / FRAMES_PER_SECOND)
        return super().show(act, clock)
