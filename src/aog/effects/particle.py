"""
Classes or Structs:
    Particle: One flying speck of blood, spark, dust or magic.

Purpose:
    This module defines the smallest visual effect in the game.
    Hits, deaths, pickups and spells all throw out bursts of particles.
    Particles are reused through a pool, so they carry a reset method.

Description:
    Particle is a mutable slotted dataclass so hundreds of them stay cheap.
    The reset method gives a pooled particle new values instead of building a new object.
    The step method applies gravity, drag and movement for one frame.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color
from aog.effects.constants import PARTICLE_DRAG


@dataclass(slots=True)
class Particle:
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    life: float = 0.0
    max_life: float = 1.0
    color: Color = (255, 255, 255)
    size: int = 3
    gravity: float = 0.0

    def reset(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        life: float,
        color: Color,
        size: int,
        gravity: float,
    ) -> None:
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color, self.size, self.gravity = color, size, gravity

    def step(self, dt: float) -> bool:
        """Move one frame; False once the particle has burned out."""
        self.life -= dt
        self.vy += self.gravity * dt
        self.vx *= 1 - dt * PARTICLE_DRAG
        self.x += self.vx * dt
        self.y += self.vy * dt
        return self.life > 0
