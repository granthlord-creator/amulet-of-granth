"""
Classes or Structs:
    ProjectileRenderer: Draws arrows, bolts and spell missiles gliding across the map.

Purpose:
    This module makes projectiles visible while they are in flight.
    Seeing a slow fireball coming is what lets the player step out of its path.
    Smooth gliding between tiles makes travel time readable at a glance.

Description:
    ProjectileRenderer reads World.projectiles and takes the gliding positions from a tracker.
    The style field picks the look: arrow, bolt, orb or beam.
    It runs on the main thread, and only reads the world.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.rendering.camera import Camera
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.sprites.pixel_canvas import shade

ARROW_LENGTH = 18


class ProjectileRenderer:
    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        shots: ProjectileTracker,
        offset: tuple[int, int],
    ) -> None:
        for projectile in world.projectiles:
            px, py = shots.position(projectile)
            x, y = projectile.point
            if not world.game_map.in_bounds(x, y) or not world.visible[x, y]:
                continue
            self._paint(screen, projectile, px + offset[0], py + offset[1], offset)

    @staticmethod
    def _paint(
        screen: pygame.Surface,
        projectile: Projectile,
        x: float,
        y: float,
        offset: tuple[int, int],
    ) -> None:
        color = projectile.color
        ox, oy = Camera.tile_center(*projectile.origin)
        angle = math.atan2(y - offset[1] - oy, x - offset[0] - ox)
        dx, dy = math.cos(angle), math.sin(angle)
        pygame.draw.circle(screen, shade(color, 0.45), (int(x), int(y)), 9, 2)
        if projectile.style == "arrow":
            tail = (x - dx * ARROW_LENGTH, y - dy * ARROW_LENGTH)
            pygame.draw.line(screen, shade(color, 0.6), tail, (x, y), 3)
            pygame.draw.circle(screen, color, (int(x), int(y)), 3)
        elif projectile.style == "beam":
            start = (ox + offset[0], oy + offset[1])
            pygame.draw.line(screen, shade(color, 0.5), start, (x, y), 7)
            pygame.draw.line(screen, color, start, (x, y), 3)
        elif projectile.style == "orb":
            pygame.draw.circle(screen, shade(color, 0.4), (int(x), int(y)), 11)
            pygame.draw.circle(screen, color, (int(x), int(y)), 7)
            pygame.draw.circle(screen, (255, 255, 255), (int(x), int(y)), 3)
        else:
            tail = (x - dx * ARROW_LENGTH, y - dy * ARROW_LENGTH)
            pygame.draw.line(screen, shade(color, 0.5), tail, (x, y), 5)
            pygame.draw.circle(screen, color, (int(x), int(y)), 5)
