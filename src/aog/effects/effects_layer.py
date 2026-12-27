"""
Classes or Structs:
    EffectsLayer: Owns every particle, flash, floating text, shock ring and decal on the floor.

Purpose:
    This module is the one place where visual effects are spawned and aged.
    Feedback classes call its small helpers instead of building effects by hand.
    Clearing it on a floor change keeps old effects from showing on the new floor.

Description:
    EffectsLayer wraps a ParticlePool and plain lists of FloatingText and ShockRing.
    The burst and radial helpers reproduce the game's particle sprays with a cosmetic random stream.
    The update method ages everything once per frame on the main thread.
"""

from __future__ import annotations

import math
import random

from aog.core.types import Color
from aog.effects.constants import RING_LIFE, TEXT_LIFT, TEXT_RISE
from aog.effects.flash_light import FlashLight
from aog.effects.floating_text import FloatingText
from aog.effects.particle_pool import ParticlePool
from aog.effects.particle_style import ParticleStyle
from aog.effects.particle_styles import PLAIN
from aog.effects.shock_ring import ShockRing

BURST_PUSH = 0.8
SAME_SPOT = 24.0


class EffectsLayer:
    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self.particles = ParticlePool()
        self.texts: list[FloatingText] = []
        self.rings: list[ShockRing] = []
        self.flashes: list[FlashLight] = []

    def clear(self) -> None:
        self.particles.clear()
        self.texts.clear()
        self.rings.clear()
        self.flashes.clear()

    def burst(
        self,
        x: float,
        y: float,
        color: Color,
        count: int,
        speed: float,
        dirx: float = 0.0,
        diry: float = 0.0,
        size: int = 3,
        life: float = 0.5,
        style: ParticleStyle = PLAIN,
        spread: float = 0.0,
    ) -> None:
        for _ in range(count):
            angle = self.rng.uniform(0, math.tau)
            power = self.rng.uniform(0.3, 1.0) * speed
            self.particles.spawn(
                x + self.rng.uniform(-spread, spread),
                y + self.rng.uniform(-spread, spread),
                math.cos(angle) * power + dirx * speed * BURST_PUSH,
                math.sin(angle) * power + diry * speed * BURST_PUSH - style.lift,
                self.rng.uniform(0.6, 1.0) * life,
                color,
                self.rng.choice((size - 1, size, size + 1)),
                style.gravity,
                style,
            )

    def radial(
        self,
        x: float,
        y: float,
        color: Color,
        count: int,
        radius: float,
        speed: float,
        life: float,
        inward: bool = False,
    ) -> None:
        """Particles in an even circle, flying out (or in) without gravity."""
        for i in range(count):
            angle = self.rng.uniform(0, math.tau) if inward else i / count * math.tau
            cos, sin = math.cos(angle), math.sin(angle)
            direction = -1 if inward else 1
            self.particles.spawn(
                x + cos * radius,
                y + sin * radius,
                direction * cos * speed,
                direction * sin * speed,
                life,
                color,
                3,
                0.0,
            )

    def swirl(
        self, x: float, y: float, color: Color, count: int, radius: float, style: ParticleStyle
    ) -> None:
        """Particles that chase each other around a circle, faster near its rim."""
        for _ in range(count):
            angle, reach = self.rng.uniform(0, math.tau), self.rng.uniform(0.25, 1.0) * radius
            cos, sin, speed = math.cos(angle), math.sin(angle), 90 + reach * 2.2
            self.particles.spawn(
                x + cos * reach,
                y + sin * reach,
                -sin * speed - cos * speed * 0.25,
                cos * speed - sin * speed * 0.25,
                self.rng.uniform(0.35, 0.8),
                color,
                2,
                0.0,
                style,
            )

    def rising(self, x: float, y: float, color: Color, count: int) -> None:
        for _ in range(count):
            self.particles.spawn(
                x + self.rng.uniform(-14, 14),
                y + self.rng.uniform(-6, 14),
                0,
                self.rng.uniform(-90, -40),
                0.7,
                color,
                3,
                0.0,
            )

    def text(
        self, x: float, y: float, text: str, color: Color, size: int, life: float = 0.8
    ) -> None:
        """Words and numbers float above the creature, clear of the effects on it."""
        self.texts.append(FloatingText(x, y - TEXT_LIFT, text, color, size, life))

    def flash(
        self, x: float, y: float, color: Color, reach: float = 4.0, life: float = 0.3
    ) -> None:
        """A short light; flashes on the same spot join instead of piling up."""
        for old in self.flashes:
            if math.hypot(old.x - x, old.y - y) < SAME_SPOT and old.life > old.max_life * 0.8:
                if reach * life <= old.reach * old.max_life:
                    return
                self.flashes.remove(old)
                break
        self.flashes.append(FlashLight(x, y, color, reach, life, life))

    def ring(self, x: float, y: float, life: float = RING_LIFE) -> None:
        self.rings.append(ShockRing(x, y, life))

    def update(self, dt: float) -> None:
        self.particles.update(dt)
        for flash in self.flashes:
            flash.life -= dt
        self.flashes = [f for f in self.flashes if f.life > 0]
        for text in self.texts:
            text.life -= dt
            text.y -= dt * TEXT_RISE
        self.texts = [t for t in self.texts if t.life > 0]
        for ring in self.rings:
            ring.life -= dt
        self.rings = [r for r in self.rings if r.life > 0]
