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
    The step method applies gravity and the drag and sway of its shared ParticleStyle.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from aog.core.types import Color
from aog.effects.particle_style import ParticleShape, ParticleStyle
from aog.effects.particle_styles import PLAIN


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
    style: ParticleStyle = PLAIN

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
        style: ParticleStyle = PLAIN,
    ) -> None:
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.max_life = life
        self.color, self.size, self.gravity = color, size, gravity
        self.style = style

    def step(self, dt: float) -> bool:
        """Move one frame; False once the particle has burned out."""
        self.life -= dt
        self.vy += self.gravity * dt
        drag = max(0.0, 1 - dt * self.style.drag)
        self.vx *= drag
        if self.style.shape is ParticleShape.STREAK:
            self.vy *= drag
        if self.style.sway:
            # Drifting things also lose their fall, and each one sways in its own rhythm.
            self.vy *= drag
            self.vx += math.sin(self.life * 5 + self.max_life * 40) * self.style.sway * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return self.life > 0
