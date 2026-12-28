"""
Classes or Structs:
    SandGrain: Frozen orbit of one grain of the storm.
    SandSwirlRenderer: Sand that swirls around the screen while a rewind is open.

Purpose:
    This module shows that a broken Sand still holds turns to take back.
    The storm is thickest at first and thins with every turn that is used.
    Three large grains above the hero count the turns that are left.

Description:
    SandSwirlRenderer eases its strength towards the grains left and draws one square per orbit.
    Orbits come from a fixed private seed and the animation clock, so the simulation is never touched.
    It runs on the main thread, and draws nothing once the storm has settled.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.timeline.timeline import TURNS_PER_SAND

GRAIN_COUNT = 900
SAND = (240, 200, 90)
SHADES = ((250, 222, 140), SAND, (196, 150, 62), (140, 104, 48))
SPENT = (74, 62, 44)
OUTLINE = (24, 18, 14)
EASE_TIME = 0.35
# The middle stays clear, so the fight below can still be read.
INNER, OUTER = 0.58, 1.25
TRAIL_STEPS = 6
TRAIL_ANGLE = 0.011
COUNTER_RISE = 40
COUNTER_SPACING = 18
HAZE_ALPHA = 150


@dataclass(frozen=True, slots=True)
class SandGrain:
    angle: float
    radius: float
    speed: float
    size: int
    shade: int


class SandSwirlRenderer:
    def __init__(self) -> None:
        rng = random.Random(3)
        self._grains = [
            SandGrain(
                rng.uniform(0, math.tau),
                rng.uniform(INNER, OUTER),
                rng.uniform(0.7, 1.6),
                rng.choice((3, 3, 4, 4, 6)),
                rng.randrange(len(SHADES)),
            )
            for _ in range(GRAIN_COUNT)
        ]
        self._haze = self._make_haze()
        self._last_clock = 0.0
        self.strength = 0.0

    @staticmethod
    def _make_haze() -> pygame.Surface:
        """A sandy glow at the edges, built small and scaled up."""
        w, h = 64, 36
        small = pygame.Surface((w, h), pygame.SRCALPHA)
        for x in range(w):
            for y in range(h):
                far = math.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
                small.set_at((x, y), (*SAND, int(max(0.0, min(1.0, far - 0.55)) * HAZE_ALPHA)))
        return pygame.transform.smoothscale(small, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def advance(self, grains: int, clock: float) -> None:
        """Ease the storm towards the share of turns that is left."""
        dt, self._last_clock = max(0.0, clock - self._last_clock), clock
        # The first press already uses a turn, so the storm is full with one turn gone.
        goal, step = min(1.0, grains / (TURNS_PER_SAND - 1)), dt / EASE_TIME
        if self.strength < goal:
            self.strength = min(goal, self.strength + step)
        else:
            self.strength = max(goal, self.strength - step)

    def draw(
        self, screen: pygame.Surface, grains: int, hero: tuple[int, int], clock: float
    ) -> None:
        self.advance(grains, clock)
        if self.strength <= 0:
            return
        self._haze.set_alpha(int(255 * self.strength))
        screen.blit(self._haze, (0, 0))
        for grain in self._grains[: int(GRAIN_COUNT * self.strength)]:
            self._streak(screen, grain, clock)
        if grains:
            self._counter(screen, grains, hero, clock)

    @staticmethod
    def _streak(screen: pygame.Surface, grain: SandGrain, clock: float) -> None:
        """One grain with a short trail; it turns against the clock, like the time it undoes."""
        head = grain.angle - clock * grain.speed
        for step in range(TRAIL_STEPS):
            angle = head + step * TRAIL_ANGLE
            x = SCREEN_WIDTH / 2 * (1 + math.cos(angle) * grain.radius)
            y = SCREEN_HEIGHT / 2 * (1 + math.sin(angle) * grain.radius)
            size = max(1, grain.size - step)
            screen.fill(SHADES[grain.shade], (int(x), int(y), size, size))

    @staticmethod
    def _counter(
        screen: pygame.Surface, grains: int, hero: tuple[int, int], clock: float
    ) -> None:
        for i in range(TURNS_PER_SAND):
            full = i < grains
            x = hero[0] + (i * 2 - TURNS_PER_SAND + 1) * COUNTER_SPACING // 2
            y = hero[1] - COUNTER_RISE + round(math.sin(clock * 5 + i) * 2 * full)
            for size, color in ((8, OUTLINE), (6, SAND if full else SPENT)):
                corners = ((x, y - size), (x + size, y), (x, y + size), (x - size, y))
                pygame.draw.polygon(screen, color, corners)
