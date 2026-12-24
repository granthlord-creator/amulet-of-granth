"""
Classes or Structs:
    FogCloudRenderer: Draws the drifting clouds left by a Scroll of Fog.

Purpose:
    This module shows where magical fog blocks sight.
    Each fogged tile gets three soft circles that drift and pulse.
    Clouds fade as their remaining turns run out.

Description:
    FogCloudRenderer reads the FogField of the current world.
    Circles move with sine waves of the frame clock so the fog looks alive.
    It runs on the main thread like every renderer.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE

CLOUD_COLOR = (170, 170, 180)


class FogCloudRenderer:
    def draw(
        self, screen: pygame.Surface, world: World, offset: tuple[int, int], clock: float
    ) -> None:
        ox, oy = offset
        for (x, y), turns in world.fog.items():
            for i in range(3):
                r = 14 + i * 3 + math.sin(clock * 2 + x * 3 + y + i) * 2
                cx = x * TILE + ox + TILE // 2 + math.sin(clock + i * 2 + y) * 5
                cy = y * TILE + oy + TILE // 2 + math.cos(clock * 0.8 + i + x) * 5
                cloud = pygame.Surface((int(r * 2), int(r * 2)), pygame.SRCALPHA)
                alpha = min(120, 30 + turns * 8)
                pygame.draw.circle(cloud, (*CLOUD_COLOR, alpha), (int(r), int(r)), int(r))
                screen.blit(cloud, (cx - r, cy - r))
