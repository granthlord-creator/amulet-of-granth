"""
Classes or Structs:
    Technique: One special move of the hero, with its length and the moment it lands.

Purpose:
    Abilities should not all look like the same swing.
    Each technique is a small curve that several similar abilities share.
    A move lands early and then settles, so it never holds up the next key press.

Description:
    TECHNIQUES is a Strategy table from a Motion to the Technique that shows it.
    Every pose function gets the seconds since the move began and returns a PuppetPose.
    The helper _pose moves the upper body as one and lets single parts differ.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from aog.rendering.puppets.bodies.curve import Curve, at
from aog.rendering.puppets.constants import (
    ARM_LEFT,
    ARM_RIGHT,
    BODY,
    CAPE,
    HAND,
    HEAD,
    HEAVY_LEAD,
    LEAD,
    LEG_LEFT,
    LEG_RIGHT,
    SHIELD,
)
from aog.rendering.puppets.motion import Motion
from aog.rendering.puppets.puppet_pose import Move, PuppetPose

TRUNK = (BODY, HEAD, ARM_LEFT, ARM_RIGHT, SHIELD, HAND, CAPE)
SPIN_BEAT, SPIN_TURNS = 0.05, 6
PALM_BEAT, PALMS = 0.133, 4
# The left fist comes from the far side, so its arm is longer on the picture.
ACROSS = 3
RAIN_LEAD = 0.14
PUNCH = (1, 6, 7, 3)


@dataclass(frozen=True, slots=True)
class Technique:
    length: float
    pose: Callable[[float], PuppetPose]
    lead: float = LEAD


def _pose(lean: float, up: float = 0, **parts: Move) -> dict[str, Move]:
    moves: dict[str, Move] = {name: (lean, up) for name in TRUNK}
    moves[LEG_RIGHT] = (max(0.0, lean * 0.7), 0)
    return moves | parts


def _spin(age: float) -> PuppetPose:
    """Whirl around with the weapon held out."""
    beat = int(age / SPIN_BEAT)
    if beat >= SPIN_TURNS:
        return PuppetPose.build(_pose(0, 1))
    low = 1 if beat % 2 else 0
    moves = _pose(0, low, hand=(2, low - 1, 95), arm_right=(1, low), shield=(-2, low))
    sweep = (20, 110) if beat % 2 == 0 else (60, 130)
    return PuppetPose.build(moves, sweep=sweep, mirrored=beat % 2 == 1)


def _smash(age: float) -> PuppetPose:
    """Lift the weapon high and bring it down with the whole body."""
    curve: Curve = (
        (0.0, (-1, -4, 0)),
        (0.06, (-2, -8, -10)),
        (0.12, (5, 1, 125)),
        (0.3, (5, 2, 130)),
        (0.46, (0, 0, 0)),
    )
    lean, up, turn = at(curve, age)
    hand = (lean + (3 if turn > 0 else 0), up, turn)
    moves = _pose(lean, up * 0.5, hand=hand, arm_right=(lean, up))
    sweep = (-40, max(50, turn)) if 0.09 < age < 0.24 else None
    return PuppetPose.build(moves, sweep=sweep, hand_behind=turn < -15)


def _thrust(age: float) -> PuppetPose:
    """Drive the point of the weapon straight ahead."""
    curve: Curve = ((0.0, (-3, -3)), (0.07, (5, 2)), (0.2, (5, 2)), (0.34, (0, 0)))
    lean, reach = at(curve, age)
    turn = 90 if age < 0.26 else 0
    moves = _pose(lean, 0, hand=(lean + reach, -1, turn), arm_right=(lean + 1, -1))
    moves[LEG_LEFT] = (-2 if lean > 2 else 0, 0)
    return PuppetPose.build(moves)


def _bash(age: float) -> PuppetPose:
    """Ram the shield, or the shoulder, into somebody."""
    curve: Curve = (
        (0.0, (-2, 2)),
        (0.03, (-3, 4)),
        (0.07, (5, 11)),
        (0.2, (5, 11)),
        (0.34, (0, 0)),
    )
    lean, reach = at(curve, age)
    moves = _pose(lean, 0, shield=(lean + reach, -1), arm_left=(lean + reach * 0.5, -1))
    moves[HAND] = (lean - 3 if lean else 0, 1, -20 if lean else 0)
    return PuppetPose.build(moves, hand_behind=lean != 0)


def _palm(age: float) -> PuppetPose:
    """One open hand, pushed out from the hip."""
    lean, reach = at(((0.0, (-2, 0)), (0.07, (3, 1)), (0.2, (3, 1)), (0.34, (0, 0))), age)
    arm = (lean + reach, 0, -90 * reach)
    moves = _pose(lean, 1 if lean else 0, arm_right=arm, hand=(lean + reach * 3, -1))
    moves[ARM_LEFT] = (lean - 1, 0)
    return PuppetPose.build(moves)


def _flurry(age: float) -> PuppetPose:
    """Left and right fists in quick turns, each with the weight of the body behind it."""
    beat = int(age / PALM_BEAT)
    if beat >= PALMS:
        return PuppetPose.build(_pose(1))
    # Drawn back, out, fully out, and on the way back again.
    reach = PUNCH[min(len(PUNCH) - 1, int((age % PALM_BEAT) / PALM_BEAT * len(PUNCH)))]
    right, out = beat % 2 == 0, reach > 4
    lean = 3 if out else 1
    moves = _pose(lean, 0, head=(lean + (1 if out else 0), beat % 2))
    moves[HAND] = (-2, 1)
    moves[LEG_LEFT if right else LEG_RIGHT] = (-1 if right else 3, 0)
    fists = (reach, 2, out) if right else (2, reach + ACROSS, out)
    return PuppetPose.build(moves, fists=fists, hand_behind=True)


def _leap(age: float) -> PuppetPose:
    """Jump, come down hard and go into the knees."""
    curve: Curve = (
        (0.0, (-3, 0.9, 1.15)),
        (0.1, (-10, 0.9, 1.1)),
        (0.2, (0, 1.2, 0.8)),
        (0.3, (0, 1.1, 0.9)),
        (0.4, (0, 1, 1)),
    )
    up, wide, tall = at(curve, age)
    high = up < -2
    moves: dict[str, Move] = {HAND: (1, -3 if high else 0, 40 if high else 80)}
    if high:
        moves |= {LEG_LEFT: (-1, -1), LEG_RIGHT: (1, -1)}
    return PuppetPose.build(moves, shift=(0, up), stretch=(wide, tall))


def _step(age: float) -> PuppetPose:
    """Slip through the shadows: thin for a blink, then there again."""
    wide, tall = at(((0.0, (0.35, 1.3)), (0.1, (1.15, 0.9)), (0.2, (1, 1))), age)
    return PuppetPose.build({}, stretch=(wide, tall))


def _guard(age: float) -> PuppetPose:
    """Crouch behind the shield or the weapon."""
    (low,) = at(((0.0, (0.5,)), (0.06, (1,)), (0.34, (1,)), (0.44, (0,))), age)
    moves = _pose(0, low, shield=(6 * low, -low), arm_left=(3 * low, 0))
    moves[HEAD], moves[HAND] = (0, 2 * low), (low, low, 10 * low)
    return PuppetPose.build(moves)


def _roar(age: float) -> PuppetPose:
    """Throw the arms up and shout."""
    (up,) = at(((0.0, (0.3,)), (0.08, (1,)), (0.38, (1,)), (0.5, (0,))), age)
    shake = (1 if int(age * 30) % 2 else -1) if 0.08 < age < 0.38 else 0
    moves = _pose(0, 0, head=(shake, -up), hand=(2 * up, -5 * up, 20 * up))
    moves[ARM_RIGHT], moves[ARM_LEFT] = (up, 0, -150 * up), (-up, 0, 150 * up)
    moves[SHIELD] = (-2 * up, -5 * up)
    return PuppetPose.build(moves)


def _heave(age: float) -> PuppetPose:
    """Lift somebody overhead and toss them away."""
    curve: Curve = (
        (0.0, (-1, -2)),
        (0.07, (-3, -6)),
        (0.14, (4, -3)),
        (0.24, (4, 0)),
        (0.36, (0, 0)),
    )
    lean, up = at(curve, age)
    high = up < -1
    moves = _pose(lean, 0, hand=(lean + 1, up))
    moves[ARM_RIGHT] = (lean + 1, 0, (-170 if lean < 0 else -100) if high else 0)
    moves[ARM_LEFT] = (lean, 0, 170 if high else 0)
    moves[SHIELD] = (lean + 1, up)
    return PuppetPose.build(moves)


def _hurl(age: float) -> PuppetPose:
    """The weapon has left the hand; the other one is drawn from the back."""
    lean, drawn = at(
        ((0.0, (2, 0)), (0.06, (5, 0)), (0.2, (4, 0)), (0.34, (0, 1)), (0.4, (0, 1))), age
    )
    moves = _pose(lean, 0, arm_right=(lean + (2 if lean > 2 else 0), -2 if lean > 1 else 0))
    moves[LEG_LEFT] = (-1 if lean > 2 else 0, 0)
    moves[HAND] = (-3 * (1 - drawn), -4 * (1 - drawn), -60 * (1 - drawn))
    return PuppetPose.build(moves, hidden=(HAND,) if age < 0.2 else (), hand_behind=drawn < 1)


def _draw(age: float) -> PuppetPose:
    """Pull another weapon from the back."""
    (left,) = at(((0.0, (1,)), (0.06, (1,)), (0.2, (0,))), age)
    moves = _pose(0, 0, hand=(-3 * left, -5 * left, -60 * left), arm_right=(0, -3 * left))
    return PuppetPose.build(moves, hand_behind=left > 0.1)


def _tend(age: float) -> PuppetPose:
    """Bend over something in both hands: a flask, a bowl, a blade or a wound."""
    (low,) = at(((0.0, (0.5,)), (0.08, (1,)), (0.4, (1,)), (0.5, (0,))), age)
    busy = 1 if low == 1 and int(age * 12) % 2 else 0
    moves = _pose(0, low, head=(0, 2 * low), arm_right=(-3 * low, -busy))
    moves[ARM_LEFT], moves[HAND] = (3 * low, busy - 1), (0, 2 * low - busy, 30 * low)
    return PuppetPose.build(moves)


def _rain(age: float) -> PuppetPose:
    """Aim at the sky and let go."""
    back, turn = at(
        ((0.0, (-1, -30)), (0.05, (-2, -45)), (0.25, (-2, -45)), (0.38, (0, 0))), age
    )
    moves = _pose(back, 0, head=(back, -1 if turn < -20 else 0))
    moves[HAND], moves[ARM_RIGHT] = (back + 1, -3 if turn < -20 else 0, turn), (back, -3)
    string = (min(5.0, 1 + age * 50), True, False)
    if age >= RAIN_LEAD:
        string = (-1 if age < RAIN_LEAD + 0.07 else 0, False, age < RAIN_LEAD + 0.1)
    return PuppetPose.build(moves, string=string)


TECHNIQUES: dict[Motion, Technique] = {
    Motion.SPIN: Technique(SPIN_BEAT * (SPIN_TURNS + 1), _spin),
    Motion.SMASH: Technique(0.46, _smash, HEAVY_LEAD),
    Motion.THRUST: Technique(0.34, _thrust),
    Motion.BASH: Technique(0.34, _bash),
    Motion.PALM: Technique(0.34, _palm),
    Motion.FLURRY: Technique(PALM_BEAT * PALMS + 0.05, _flurry, 0.03),
    Motion.LEAP: Technique(0.4, _leap, 0.2),
    Motion.STEP: Technique(0.2, _step),
    Motion.GUARD: Technique(0.44, _guard),
    Motion.ROAR: Technique(0.5, _roar),
    Motion.HEAVE: Technique(0.36, _heave, 0.1),
    Motion.HURL: Technique(0.4, _hurl, 0.0),
    Motion.DRAW: Technique(0.2, _draw),
    Motion.TEND: Technique(0.5, _tend),
    Motion.RAIN: Technique(0.38, _rain),
}
