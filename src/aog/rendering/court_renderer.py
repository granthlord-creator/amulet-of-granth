"""
Classes or Structs:
    CourtRenderer: Draws the Queen's barrier and her broken coffins.

Purpose:
    This module shows at a glance what can be hurt in the Queen's hall.
    Whatever glows cold blue is protected, and everything else is not.
    Broken coffins stay behind as open, empty shells.

Description:
    CourtRenderer is a view that reads the CourtComponent through CourtRules.
    The dome is an ellipse that breathes with the clock, drawn once per size and step.
    The barrier is drawn after the light, so darkness never hides it.
"""

from __future__ import annotations

import math

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.prop_painter import PropPainter
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.court.constants import BARRIER_BLUE
from aog.systems.court.court_rules import CourtRules

BROKEN_COFFIN = "broken_royal_coffin"
COFFIN_DOME, QUEEN_DOME = (44, 56), (58, 80)
STEPS, PULSE = 8, 2.6
GLINTS = 3


class CourtRenderer:
    def __init__(self) -> None:
        self._domes: dict[tuple[tuple[int, int], int], pygame.Surface] = {}

    @staticmethod
    def draw_coffins(
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        props: PropPainter,
        offset: tuple[int, int],
    ) -> None:
        queen = CourtRules.queen(world)
        if queen is None or not CourtRules.court(queen).waves:
            return
        standing = CourtRules.court(queen).coffins
        for x, y in CourtRules.coffin_tiles(world):
            if (x, y) not in standing and explored[x, y]:
                art = props.picture(BROKEN_COFFIN)
                screen.blit(art, props.corner(art, x * TILE + offset[0], y * TILE + offset[1]))

    def draw_barrier(
        self,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        queen = CourtRules.queen(world)
        if queen is None or not queen.alive:
            return
        court, visual = CourtRules.court(queen), visuals.get(queen.eid)
        if not court.shielded:
            for x, y in court.coffins:
                if world.is_visible(x, y):
                    self._dome(screen, COFFIN_DOME, x, y, offset, clock)
        elif visual is not None and world.spotted(queen):
            self._dome(screen, QUEEN_DOME, visual.px, visual.py, offset, clock)

    def _dome(
        self,
        screen: pygame.Surface,
        size: tuple[int, int],
        x: float,
        y: float,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        step = round((0.5 + 0.5 * math.sin(clock * PULSE + x)) * (STEPS - 1))
        if (size, step) not in self._domes:
            self._domes[size, step] = self._paint(size, step / (STEPS - 1))
        left = (x + 0.5) * TILE + offset[0] - size[0] / 2
        screen.blit(self._domes[size, step], (left, (y + 1) * TILE + offset[1] - size[1] + 4))

    @staticmethod
    def _paint(size: tuple[int, int], glow: float) -> pygame.Surface:
        """Drawn at half size and doubled, so its pixels match the rest of the art."""
        width, height = size[0] // 2, size[1] // 2
        dome = pygame.Surface((width, height), pygame.SRCALPHA)
        for x in range(width):
            for y in range(height):
                u, v = (x + 0.5) / width * 2 - 1, (y + 0.5) / height * 2 - 1
                far = math.hypot(u, v)
                if far > 1:
                    continue
                rim = max(0.0, (far - 0.78) / 0.22)
                stripe = 26 if (x + 2 * y) % (height // GLINTS) == 0 else 0
                dome.set_at((x, y), (*BARRIER_BLUE, round(28 + stripe + (90 + 90 * glow) * rim)))
        return pygame.transform.scale(dome, (width * 2, height * 2))
