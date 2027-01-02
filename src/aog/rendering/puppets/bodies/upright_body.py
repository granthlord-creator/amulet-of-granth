"""
Classes or Structs:
    UprightBody: Somebody on two legs with a head, arms and perhaps a weapon.

Purpose:
    The hero, goblins, orcs and skeletons all stand on two legs.
    They wind up before a blow, swing what they hold and lean into it.
    Whoever holds nothing strikes with the arm, or with the whole body.

Description:
    UprightBody is a Strategy on top of BaseBody, and it is the parent of the heavier and the
    robed bodies.
    Parts that a figure doesn't have are skipped by the Puppet.
    A raised weapon is drawn behind the head, so that it never crosses the face.
"""

from __future__ import annotations

from aog.rendering.puppets.bodies.base_body import BaseBody
from aog.rendering.puppets.bodies.curve import Curve, at
from aog.rendering.puppets.constants import (
    ARM_LEFT,
    ARM_RIGHT,
    BODY,
    CAPE,
    CAST_TIME,
    EAR_LEFT,
    EAR_RIGHT,
    FRAMES_PER_SECOND,
    HAND,
    HEAD,
    HURT_TIME,
    LEG_LEFT,
    LEG_RIGHT,
    LOOSE_TIME,
    PACK,
    PULL_TIME,
    SHIELD,
    SHOOT_TIME,
    THROW_TIME,
)
from aog.rendering.puppets.puppet_pose import Move, PuppetPose

UPPER = (HEAD, EAR_LEFT, EAR_RIGHT, ARM_LEFT, ARM_RIGHT, PACK, SHIELD, HAND)
BREATH, DEEP = 1.7, 0.55
TWITCH_GAP, TWITCH_TIME = 2.9, 0.12
RAISED = -15
# Where the string is in the frames after the shot.
SINGING = (-2, -2, 1, -1, 1, -1)
POP_FRAMES = 3


class UprightBody(BaseBody):
    # Lean, head, turn of the weapon.
    swing: Curve = (
        (0.0, (-1, 0, -25)),
        (0.035, (-2, -1, -55)),
        (0.07, (4, 1, 95)),
        (0.18, (4, 1, 110)),
        (0.34, (0, 0, 0)),
    )
    trail = (0.06, 0.15)

    def stand(self, clock: float) -> PuppetPose:
        sunk = 1 if clock / BREATH % 1 > DEEP else 0
        moves: dict[str, Move] = {name: (0, sunk) for name in UPPER}
        if clock % TWITCH_GAP < TWITCH_TIME:
            moves[EAR_LEFT] = moves[EAR_RIGHT] = (0, sunk - 1)
        return PuppetPose.build(moves)

    def walk(self, step: int) -> PuppetPose:
        side, up = (1, 0, -1, 0)[step], -1 if step % 2 == 0 else 0
        moves: dict[str, Move] = {name: (0, up) for name in (*UPPER, BODY, CAPE)}
        moves[EAR_LEFT] = moves[EAR_RIGHT] = (0, up * 2)
        moves[LEG_LEFT] = (side, -1 if side > 0 else 0)
        moves[LEG_RIGHT] = (-side, -1 if side < 0 else 0)
        moves[SHIELD], moves[HAND] = (side, up), (-side, up, -5 * side)
        moves[CAPE] = (-1, up)
        return PuppetPose.build(moves)

    def strike(self, age: float) -> PuppetPose:
        lean, nod, turn = at(self.swing, age)
        reach = 3 * max(0.0, turn / 110)
        lift = -3 * min(1.0, max(0.0, -turn / 55))
        moves = self._leaning(lean, nod)
        moves[HAND] = (lean + reach, lift, turn)
        # An arm hangs down, so it is raised to the side and then comes down.
        arm = min(0.0, -125 if turn < 0 else turn - 150) if turn else 0
        moves[ARM_RIGHT] = (lean, lift / 2, arm)
        start, end = self.trail
        sweep = (-20, min(110, max(40, turn))) if start < age < end else None
        return PuppetPose.build(moves, sweep=sweep, hand_behind=turn < RAISED)

    def cast(self, age: float) -> PuppetPose:
        lean, lift, turn = at(
            (
                (0.0, (-1, -3, -10)),
                (0.07, (-1, -5, -10)),
                (0.12, (2, -2, 65)),
                (0.3, (2, -2, 65)),
                (CAST_TIME, (0, 0, 0)),
            ),
            age,
        )
        moves = self._leaning(lean, 0)
        moves[HAND], moves[ARM_RIGHT] = (lean + 1, lift, turn), (lean, lift)
        moves[SHIELD], moves[ARM_LEFT] = (lean, lift / 2), (lean, lift / 2)
        return PuppetPose.build(moves)

    def throw(self, age: float) -> PuppetPose:
        lean, turn = at(
            ((0.0, (-2, -50)), (0.06, (3, 50)), (0.18, (3, 60)), (THROW_TIME, (0, 0))), age
        )
        moves = self._leaning(lean, 0)
        moves[HAND] = (lean, 0, turn)
        moves[ARM_RIGHT] = (lean + (2 if turn > 0 else 0), -2 if turn else 0)
        return PuppetPose.build(moves, hand_behind=turn < RAISED)

    def shoot(self, age: float) -> PuppetPose:
        """The bow stays on its target while the shot pushes the archer back."""
        back, hold = at(
            ((0.0, (-2, 2)), (0.12, (-1, 2)), (0.24, (0, 1)), (SHOOT_TIME, (0, 0))), age
        )
        moves = self._leaning(back, 0)
        moves[HAND], moves[ARM_RIGHT] = (hold, 0), (hold, 0)
        return PuppetPose.build(moves)

    def aim(self, age: float) -> PuppetPose:
        """Push the bow forward and pull the string back to the cheek."""
        share = age / PULL_TIME
        moves = self._leaning(-share, 0)
        moves[HAND], moves[ARM_RIGHT] = (2 * share, 0), (2 * share, 0)
        moves[LEG_LEFT] = (-share, 0)
        hidden = (ARM_LEFT,) if share > 0.3 else ()
        return PuppetPose.build(moves, hidden=hidden, string=(1 + 5 * share, True, False))

    def loose(self, age: float) -> PuppetPose:
        """The string snaps past its rest and sings, and the bow kicks."""
        back, kick = at(
            ((0.0, (-1, 2)), (0.06, (-1, 2)), (0.16, (-1, 1)), (LOOSE_TIME, (0, 0))), age
        )
        beat = int(age * FRAMES_PER_SECOND + 0.5)
        string = SINGING[beat] if beat < len(SINGING) else 0
        moves = self._leaning(back, 0)
        moves[HAND], moves[ARM_RIGHT] = (kick, 0), (kick, 0)
        # The hand that held the string flies open behind the archer.
        moves[ARM_LEFT] = (back - (2 if age < 0.16 else 0), -1 if age < 0.16 else 0)
        return PuppetPose.build(moves, string=(string, False, beat < POP_FRAMES))

    def hurt(self, age: float) -> PuppetPose:
        (push,) = at(((0.0, (-3,)), (0.1, (-2,)), (HURT_TIME, (0,))), age)
        moves = self._leaning(push, 0)
        reel = 1 if push < -1 else 0
        for name in (HEAD, EAR_LEFT, EAR_RIGHT):
            moves[name] = (push - reel, reel)
        moves[HAND] = (push, 0, -8 * push)
        moves[SHIELD] = (push + reel, -reel)
        moves[LEG_LEFT] = (-reel, 0)
        return PuppetPose.build(moves)

    @staticmethod
    def _leaning(lean: float, nod: float) -> dict[str, Move]:
        """The upper body moves over feet that stay; the foot behind follows the weight."""
        moves: dict[str, Move] = {name: (lean, 0) for name in (*UPPER, BODY, CAPE)}
        for name in (HEAD, EAR_LEFT, EAR_RIGHT):
            moves[name] = (lean, nod)
        moves[LEG_RIGHT] = (max(0.0, lean * 0.7), 0)
        return moves
