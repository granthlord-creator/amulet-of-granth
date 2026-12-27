"""
Classes or Structs:
    ParticleShape: Enum of the ways a particle can be drawn.
    ParticleStyle: Frozen description of how a kind of particle moves, changes colour and glows.

Purpose:
    This module gives every element its own motion instead of only its own colour.
    Embers rise and cool, ice falls and twinkles, sparks streak and poison bubbles up.
    A new look is a new line of data and needs no new particle class.

Description:
    ParticleStyle is a shared Flyweight that many pooled particles point to.
    A ramp is blended once into a table, so drawing only looks a colour up.
    An empty ramp means that the particle keeps the colour it was spawned with.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from aog.core.types import Color
from aog.effects.constants import PARTICLE_DRAG, PARTICLE_GRAVITY

RAMP_STEPS = 16


class ParticleShape(Enum):
    SQUARE = "square"
    STREAK = "streak"
    PUFF = "puff"


@dataclass(frozen=True, slots=True, eq=False)
class ParticleStyle:
    shape: ParticleShape = ParticleShape.SQUARE
    ramp: tuple[Color, ...] = ()
    gravity: float = PARTICLE_GRAVITY
    drag: float = PARTICLE_DRAG
    lift: float = 60.0
    sway: float = 0.0
    glow: float = 0.0
    twinkle: bool = False
    veiled: bool = False
    table: tuple[Color, ...] = field(init=False, repr=False, default=())

    def __post_init__(self) -> None:
        object.__setattr__(self, "table", self._blend(self.ramp))

    @staticmethod
    def _blend(ramp: tuple[Color, ...]) -> tuple[Color, ...]:
        if not ramp:
            return ()
        table: list[Color] = []
        for step in range(RAMP_STEPS):
            place = step / (RAMP_STEPS - 1) * (len(ramp) - 1)
            i = min(int(place), len(ramp) - 2) if len(ramp) > 1 else 0
            a, b, t = ramp[i], ramp[min(i + 1, len(ramp) - 1)], place - i
            red, green, blue = (round(m + (n - m) * t) for m, n in zip(a, b, strict=True))
            table.append((red, green, blue))
        return tuple(table)

    def color_at(self, age: float, own: Color) -> Color:
        """The colour at an age from zero, just born, to one, burned out."""
        if self.table:
            return self.table[min(RAMP_STEPS - 1, int(age * RAMP_STEPS))]
        fade = 1 - 0.5 * age
        return int(own[0] * fade), int(own[1] * fade), int(own[2] * fade)
