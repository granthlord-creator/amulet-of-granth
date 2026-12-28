"""
Classes or Structs:
    SandShard: Frozen flight of one splinter of a used grain.
    SandCounterRenderer: Glowing grains above the hero that count the turns left in a Sand.

Purpose:
    This module makes the turns left in an open rewind precious and easy to count.
    The grains glow, glint and drift on a wave of fine sand.
    A used grain crumbles into the storm, so the player sees a turn being spent.

Description:
    SandCounterRenderer compares the grain count with the last frame and shatters what is missing.
    Every motion is a function of the animation clock and a fixed private seed, never of the simulation.
    It is owned by SandSwirlRenderer and runs on the main thread.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from aog.timeline.timeline import TURNS_PER_SAND

Spot = tuple[float, float]

DEEP, GOLD, LIGHT = (176, 122, 40), (240, 200, 90), (255, 234, 160)
WHITE, OUTLINE = (255, 255, 240), (48, 30, 12)
RISE, SPACING = 44, 26
SIZE = 9
WAVE_HEIGHT, WAVE_PACE, WAVE_LAG = 5.0, 2.6, 1.0
GLOW_RADIUS, GLOW_LAYERS = 26, 13
GLINT_EVERY, GLINT_TIME, GLINT_LAG = 1.8, 0.45, 0.22
RIBBON_DOTS, RIBBON_SPREAD, RIBBON_PACE = 34, 34.0, 26.0
SHARDS, CRUMBLE_TIME = 30, 0.9


@dataclass(frozen=True, slots=True)
class SandShard:
    offset: Spot
    angle: float
    reach: float
    size: int


class SandCounterRenderer:
    def __init__(self) -> None:
        rng = random.Random(5)
        self._shards = [
            SandShard(
                (rng.uniform(-SIZE, SIZE) * 0.7, rng.uniform(-SIZE, SIZE) * 0.7),
                rng.uniform(0, math.tau),
                rng.uniform(24, 72),
                rng.choice((2, 2, 3, 4)),
            )
            for _ in range(SHARDS)
        ]
        self._glow = self._make_glow()
        self._last = 0
        self._crumbling: list[tuple[Spot, float]] = []

    @staticmethod
    def _make_glow() -> pygame.Surface:
        """Soft light on black, so that adding it to the screen only brightens."""
        glow = pygame.Surface((GLOW_RADIUS * 2, GLOW_RADIUS * 2))
        for layer in range(GLOW_LAYERS):
            share = (layer + 1) / GLOW_LAYERS
            color = tuple(int(c * 0.5 * share * share) for c in GOLD)
            radius = int(GLOW_RADIUS * (1 - layer / GLOW_LAYERS))
            pygame.draw.circle(glow, color, (GLOW_RADIUS, GLOW_RADIUS), radius)
        return glow

    @staticmethod
    def _wave(along: float, clock: float) -> float:
        return math.sin(clock * WAVE_PACE - along / SPACING * WAVE_LAG) * WAVE_HEIGHT

    def _spot(self, index: int, hero: tuple[int, int], clock: float) -> Spot:
        along = (index - (TURNS_PER_SAND - 1) / 2) * SPACING
        sway = math.cos(clock * WAVE_PACE * 0.5 - index) * 2
        return hero[0] + along + sway, hero[1] - RISE + self._wave(along, clock)

    @property
    def busy(self) -> bool:
        return bool(self._crumbling)

    def advance(self, grains: int, hero: tuple[int, int], clock: float) -> None:
        """Shatter every grain that is gone since the last frame."""
        # The press that breaks a Sand already spends its first turn.
        before = TURNS_PER_SAND if grains > self._last else self._last
        for index in range(grains, before):
            self._crumbling.append((self._spot(index, hero, clock), clock))
        self._last = grains
        self._crumbling = [
            (spot, start) for spot, start in self._crumbling if 0 <= clock - start < CRUMBLE_TIME
        ]

    def draw(
        self, screen: pygame.Surface, grains: int, hero: tuple[int, int], clock: float
    ) -> None:
        if grains:
            self._ribbon(screen, grains, hero, clock)
        for index in range(grains):
            self._grain(screen, self._spot(index, hero, clock), index, clock)
        for spot, start in self._crumbling:
            self._crumble(screen, spot, (clock - start) / CRUMBLE_TIME)

    def _ribbon(
        self, screen: pygame.Surface, grains: int, hero: tuple[int, int], clock: float
    ) -> None:
        """Fine sand that streams along the same wave the grains ride on."""
        left = -(TURNS_PER_SAND - 1) / 2 * SPACING - RIBBON_SPREAD
        length = (grains - 1) * SPACING + RIBBON_SPREAD * 2
        for dot in range(RIBBON_DOTS):
            travelled = (dot / RIBBON_DOTS * length - clock * RIBBON_PACE) % length
            fade = math.sin(travelled / length * math.pi)
            along = left + travelled
            drift = math.sin(dot * 2.4 + clock * 1.7) * 3
            size = 1 + round(fade * 2)
            color = LIGHT if dot % 4 == 0 else GOLD if fade > 0.5 else DEEP
            y = hero[1] - RISE + self._wave(along, clock) + drift
            screen.fill(color, (int(hero[0] + along), int(y), size, size))

    def _grain(self, screen: pygame.Surface, spot: Spot, index: int, clock: float) -> None:
        x, y = int(spot[0]), int(spot[1])
        pulse = 0.75 + 0.25 * math.sin(clock * 3.4 - index)
        self._glow.set_alpha(int(255 * pulse))
        corner = (x - GLOW_RADIUS, y - GLOW_RADIUS)
        screen.blit(self._glow, corner, special_flags=pygame.BLEND_RGB_ADD)
        top, right, bottom, left = (x, y - SIZE), (x + SIZE - 2, y), (x, y + SIZE), (x - SIZE + 2, y)
        edge = SIZE + 2
        rim = ((x, y - edge), (x + edge - 2, y), (x, y + edge), (x - edge + 2, y))
        pygame.draw.polygon(screen, OUTLINE, rim)
        pygame.draw.polygon(screen, GOLD, (top, right, bottom, left))
        pygame.draw.polygon(screen, LIGHT, (top, (x, y), left))
        pygame.draw.polygon(screen, DEEP, ((x, y), right, bottom))
        glint = ((clock - index * GLINT_LAG) % GLINT_EVERY) / GLINT_TIME
        if glint < 1:
            self._glint(screen, x, y, glint)

    @staticmethod
    def _glint(screen: pygame.Surface, x: int, y: int, share: float) -> None:
        """A bright line crosses the facets and ends as a small star."""
        shift = int((share * 2 - 1) * SIZE)
        half = max(0, SIZE - 2 - abs(shift))
        pygame.draw.line(screen, WHITE, (x + shift, y - half), (x + shift, y + half), 2)
        ray = int(math.sin(share * math.pi) * 7)
        cx, cy = x + 4, y - 5
        screen.fill(WHITE, (cx - ray, cy, ray * 2 + 1, 1))
        screen.fill(WHITE, (cx, cy - ray, 1, ray * 2 + 1))

    def _crumble(self, screen: pygame.Surface, spot: Spot, share: float) -> None:
        """Splinters spiral outwards, against the clock like the storm that takes them."""
        eased = 1 - (1 - share) ** 2
        for number, shard in enumerate(self._shards):
            size = round(shard.size * (1 - share) + 0.4)
            if size <= 0:
                continue
            angle, reach = shard.angle - eased * 2.2, shard.reach * eased
            x = spot[0] + shard.offset[0] + math.cos(angle) * reach
            y = spot[1] + shard.offset[1] + math.sin(angle) * reach * 0.7 - eased * 14
            color = (WHITE if share < 0.15 else LIGHT, GOLD, DEEP)[number % 3]
            screen.fill(color, (int(x), int(y), size, size))
