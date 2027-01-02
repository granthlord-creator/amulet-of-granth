"""
Classes or Structs:
    PuppetPose: Where every part of a puppet is at one moment.

Purpose:
    A body decides how it moves without knowing how a picture is drawn.
    This value is what it hands over, and equal poses share one finished picture.
    That keeps the number of pictures small, however long the game runs.

Description:
    PuppetPose is a frozen dataclass, so it can be the key of a cache.
    A move holds the name of a part, its shift in art pixels and its turn in degrees clockwise.
    The build method rounds everything to the grid, so nearly equal poses become equal.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from aog.rendering.puppets.constants import TURN_STEP

Move = tuple[float, ...]


@dataclass(frozen=True, slots=True)
class PuppetPose:
    moves: tuple[tuple[str, int, int, int], ...] = ()
    shift: tuple[int, int] = (0, 0)
    turn: int = 0
    stretch: tuple[int, int] = (100, 100)
    sweep: tuple[int, int] | None = None
    hand_behind: bool = False
    mirrored: bool = False
    hidden: tuple[str, ...] = ()
    # How far the string is pulled, whether an arrow lies on it, and whether it just snapped.
    string: tuple[int, bool, bool] | None = None
    # How far the right and the left fist reach, and whether one has just hit.
    fists: tuple[int, int, bool] | None = None

    @classmethod
    def build(
        cls,
        moves: Mapping[str, Move],
        shift: Move = (0, 0),
        turn: float = 0,
        stretch: Move = (1, 1),
        sweep: Move | None = None,
        hand_behind: bool = False,
        mirrored: bool = False,
        hidden: tuple[str, ...] = (),
        string: tuple[float, bool, bool] | None = None,
        fists: tuple[int, int, bool] | None = None,
    ) -> PuppetPose:
        """Moves are (right, down) or (right, down, clockwise turn)."""
        kept = []
        for name, move in sorted(moves.items()):
            dx, dy = round(move[0]), round(move[1])
            angle = cls._step(move[2]) if len(move) > 2 else 0
            if dx or dy or angle:
                kept.append((name, dx, dy, angle))
        return cls(
            tuple(kept),
            (round(shift[0]), round(shift[1])),
            cls._step(turn),
            (round(stretch[0] * 20) * 5, round(stretch[1] * 20) * 5),
            None if sweep is None else (cls._step(sweep[0]), cls._step(sweep[1])),
            hand_behind,
            mirrored,
            hidden,
            None if string is None else (round(string[0]), string[1], string[2]),
            fists,
        )

    @staticmethod
    def _step(angle: float) -> int:
        return round(angle / TURN_STEP) * TURN_STEP
