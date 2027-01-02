"""
Classes or Structs:
    GiantBody: Somebody huge who stomps and smashes.

Purpose:
    Trolls, ogres and the Troll King should feel heavy.
    They take long steps, lift both arms high and bring them down with all their weight.
    Their blows take a little longer to land, which is still far too short to wait for.

Description:
    GiantBody is a Strategy on top of UprightBody with its own walk and strike.
    A giant that holds a club swings it with the arm, as one part.
    The longer lead is also used by the combat observer, so the numbers appear when the blow
    lands.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.curve import at
from aog.rendering.puppets.bodies.upright_body import UPPER, UprightBody
from aog.rendering.puppets.constants import (
    ARM_LEFT,
    ARM_RIGHT,
    BODY,
    HAND,
    HEAD,
    HEAVY_LEAD,
    HEAVY_STRIKE_TIME,
    LEG_LEFT,
    LEG_RIGHT,
    SHIELD,
)
from aog.rendering.puppets.puppet_pose import Move, PuppetPose


class GiantBody(UprightBody):
    lead = HEAVY_LEAD
    strike_time = HEAVY_STRIKE_TIME
    steps_per_tile = 1.2
    trail = (0.1, 0.22)

    def walk(self, step: int) -> PuppetPose:
        side, up = (1, 0, -1, 0)[step], -1 if step % 2 == 0 else 0
        moves: dict[str, Move] = {name: (0, up) for name in (*UPPER, BODY)}
        moves[HEAD] = (side, up + 1)
        moves[ARM_LEFT], moves[ARM_RIGHT] = (0, up + side, 5 * side), (0, up - side, 5 * side)
        moves[HAND] = (0, up, 5 * side)
        moves[LEG_LEFT] = (0, -2 if side > 0 else 0)
        moves[LEG_RIGHT] = (0, -2 if side < 0 else 0)
        return PuppetPose.build(moves)

    def strike(self, age: float) -> PuppetPose:
        lean, nod, arm, club, lift = at(
            (
                (0.0, (-1, 0, -90, -10, -3)),
                (0.07, (-2, -1, -165, -15, -6)),
                (0.12, (4, 3, -50, 75, 0)),
                (0.34, (4, 3, -45, 80, 0)),
                (self.strike_time, (0, 0, 0, 0, 0)),
            ),
            age,
        )
        moves = self._leaning(lean, nod)
        moves[BODY] = (lean * 0.6, max(0.0, nod * 0.4))
        moves[ARM_RIGHT], moves[HAND] = (lean, nod, arm), (lean, nod + lift, club)
        moves[ARM_LEFT] = (lean * 0.6, nod, 150 if age < 0.1 and arm < -60 else 0)
        moves[SHIELD] = (lean * 0.6, 0)
        start, end = self.trail
        sweep = (-20, max(40, club)) if start < age < end else None
        return PuppetPose.build(moves, sweep=sweep)
