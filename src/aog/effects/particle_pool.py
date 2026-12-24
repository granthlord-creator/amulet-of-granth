"""
Classes or Structs:
    ParticlePool: Reuses Particle objects instead of creating new ones every burst.

Purpose:
    This module keeps big bursts of particles from creating garbage every frame.
    A death can throw out dozens of particles, and fights produce many deaths and hits.
    Reusing objects keeps frame times steady.

Description:
    ParticlePool implements the Object Pool pattern with a free list and an active list.
    The spawn method takes a free particle or makes a new one when the pool runs dry.
    The update method steps every active particle and returns burned out ones to the free list.
"""

from __future__ import annotations

from aog.core.types import Color
from aog.effects.constants import PARTICLE_POOL_SIZE
from aog.effects.particle import Particle
from aog.effects.particle_style import ParticleStyle
from aog.effects.particle_styles import PLAIN


class ParticlePool:
    def __init__(self, size: int = PARTICLE_POOL_SIZE) -> None:
        self._free: list[Particle] = [Particle() for _ in range(size)]
        self.active: list[Particle] = []

    def spawn(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        life: float,
        color: Color,
        size: int,
        gravity: float,
        style: ParticleStyle = PLAIN,
    ) -> None:
        particle = self._free.pop() if self._free else Particle()
        particle.reset(x, y, vx, vy, life, color, size, gravity, style)
        self.active.append(particle)

    def update(self, dt: float) -> None:
        alive: list[Particle] = []
        for particle in self.active:
            (alive if particle.step(dt) else self._free).append(particle)
        self.active = alive

    def clear(self) -> None:
        self._free.extend(self.active)
        self.active = []
