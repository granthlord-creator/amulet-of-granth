"""
Classes or Structs:
    FloatingBody: A ghostly figure that hovers over the ground.

Purpose:
    A Frost Wraith doesn't walk and doesn't breathe.
    It drifts up and down, and its arms trail through the air.
    That sets it apart from the living at first sight.

Description:
    FloatingBody is a Strategy on top of RobedBody.
    The clock lifts the whole figure on a slow wave.
    Walking uses the same wave, with the arms pulled back.
"""

from __future__ import annotations

import math

from aog.rendering.puppets.bodies.robed_body import RobedBody
from aog.rendering.puppets.constants import ARM_LEFT, ARM_RIGHT, HEAD
from aog.rendering.puppets.puppet_pose import PuppetPose

DRIFT = 2.4


class FloatingBody(RobedBody):
    def stand(self, clock: float) -> PuppetPose:
        wave, late = math.sin(clock * DRIFT), math.sin(clock * DRIFT - 1.1)
        moves = {ARM_LEFT: (0, late * 1.4), ARM_RIGHT: (0, late * 1.4), HEAD: (0, late * 0.6)}
        return PuppetPose.build(moves, shift=(0, wave * 1.5 - 1.5))

    def walk(self, step: int) -> PuppetPose:
        wave = (0, 1, 0, -1)[step]
        moves = {ARM_LEFT: (-1, wave), ARM_RIGHT: (-2, wave), HEAD: (1, 0)}
        return PuppetPose.build(moves, shift=(0, -2))
