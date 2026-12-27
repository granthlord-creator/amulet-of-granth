"""
Classes or Structs:
    AilmentRenderer: Draws roots, stars, sparks and signs around a creature.

Purpose:
    This module shows what holds a creature, from the roots on its feet to the stars over it.
    A shock crackles over the body for a moment, and stars circle for as long as it is stunned.
    Signs in a column beside the creature stand for everything else.

Description:
    AilmentRenderer runs after the light, so all of it can be read in the dark.
    It reads the status through Ailments and never remembers anything between frames.
    Shapes follow the clock, and lightning takes a new path several times a second.
"""

from __future__ import annotations

import math
import random

import pygame

from aog.core.types import Color
from aog.ecs.world import World
from aog.rendering.ailments.ailment_signs import AilmentSigns
from aog.rendering.ailments.ailments import Ailments
from aog.rendering.constants import TILE
from aog.rendering.visual_tracker import VisualTracker

STARS, STAR_SPEED, STAR_REACH = 3, 3.4, 12
STAR: Color = (255, 226, 110)
EDGE: Color = (24, 16, 20)
ROOT_LIGHT: Color = (150, 112, 62)
ROOT_DARK: Color = (74, 50, 30)
LEAF: Color = (110, 170, 70)
ROOTS = ((-13, -7, -15), (-5, 2, -9), (6, -3, -13), (13, 8, -16))
ARC: Color = (255, 250, 190)
ARC_GLOW: Color = (140, 120, 255)
ARCS, ARC_STEPS, ARC_PER_SECOND = 3, 4, 14
SIGN_STEP = 15


class AilmentRenderer:
    @classmethod
    def draw(
        cls,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        for eid, visual in visuals.by_depth():
            entity = world.entity(eid)
            hero = entity.is_player and not entity.is_echo
            if not entity.alive or not (hero or world.spotted(entity)):
                continue
            x = round((visual.px + 0.5) * TILE + offset[0])
            y = round((visual.py + 1) * TILE + offset[1])
            if "rooted" in entity.status.buffs:
                cls._roots(screen, x, y)
            if visual.shock > 0:
                cls._arcs(screen, x, y - TILE // 2, eid, clock)
            if Ailments.stunned(entity) and not Ailments.is_still(entity):
                cls._stars(screen, x, y - TILE + 1, clock)
            for i, sign in enumerate(Ailments.signs(entity)):
                place = (x - TILE // 2 - 5, y - TILE - 2 + i * SIGN_STEP)
                screen.blit(AilmentSigns.of(sign), place)

    @staticmethod
    def _roots(screen: pygame.Surface, x: int, y: int) -> None:
        """Roots that come out of the ground and close over the feet."""
        for foot, bend, height in ROOTS:
            path = [(x + foot, y), (x + foot + 1, y + height // 2), (x + bend, y + height)]
            pygame.draw.lines(screen, EDGE, False, path, 6)
            pygame.draw.lines(screen, ROOT_DARK, False, path, 4)
            pygame.draw.lines(screen, ROOT_LIGHT, False, [(a - 1, b) for a, b in path], 2)
            pygame.draw.rect(screen, LEAF, (x + bend - 2, y + height - 2, 4, 3))

    @staticmethod
    def _stars(screen: pygame.Surface, x: int, y: int, clock: float) -> None:
        for i in range(STARS):
            turn = clock * STAR_SPEED + i * math.tau / STARS
            cx, cy = x + math.cos(turn) * STAR_REACH, y + math.sin(turn) * 4
            size = 4 if math.sin(turn) > 0 else 3
            for color, reach in ((EDGE, size + 1), (STAR, size)):
                points = [
                    (
                        cx + math.cos(k * math.pi / 4) * (reach if k % 2 == 0 else reach * 0.45),
                        cy + math.sin(k * math.pi / 4) * (reach if k % 2 == 0 else reach * 0.45),
                    )
                    for k in range(8)
                ]
                pygame.draw.polygon(screen, color, points)

    @staticmethod
    def _arcs(screen: pygame.Surface, x: int, y: int, eid: int, clock: float) -> None:
        """Lightning that crawls over the body."""
        rng = random.Random(eid * 1009 + int(clock * ARC_PER_SECOND))
        half = TILE // 2
        for _ in range(ARCS):
            turn = rng.uniform(0, math.tau)
            start = (math.cos(turn) * half, math.sin(turn) * half)
            path = [
                (
                    x + start[0] * (1 - 2 * k / ARC_STEPS) + rng.uniform(-7, 7),
                    y + start[1] * (1 - 2 * k / ARC_STEPS) + rng.uniform(-7, 7),
                )
                for k in range(ARC_STEPS + 1)
            ]
            pygame.draw.lines(screen, ARC_GLOW, False, path, 4)
            pygame.draw.lines(screen, ARC, False, path, 2)
