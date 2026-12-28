"""
Classes or Structs:
    LightBridgeRenderer: Draws the beam of light between a Paladin and their Echo.

Purpose:
    This module makes the Bridge of Light look like one beam instead of a row of tiles.
    The beam follows both ends smoothly while they walk.
    Sparks run along it from the Paladin to the Echo, so the direction is clear.

Description:
    LightBridgeRenderer draws soft lines with added light on a small surface of its own.
    The ends come from the VisualTracker, so the beam glides like the figures do.
    The tiles below keep their golden tint from ZoneRenderer, because they show what burns.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.echo_state import ECHO_EID
from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.crafts.light_bridge import WIDE, LightBridge

LAYERS = ((18, (46, 34, 8)), (10, (90, 68, 20)), (4, (190, 160, 80)))
WIDE_FACTOR = 3
SPARKS, SPARK_SPEED = 5, 0.6
SPARK = (120, 110, 80)


class LightBridgeRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        zone = LightBridge.of(world) if world.zones else None
        ends = visuals.get(world.hero.eid), visuals.get(ECHO_EID)
        if zone is None or ends[0] is None or ends[1] is None:
            return
        points = [
            ((v.px + 0.5) * TILE + offset[0], (v.py + 0.5) * TILE + offset[1]) for v in ends
        ]
        breath = 1.0 + 0.15 * math.sin(clock * 5)
        factor = WIDE_FACTOR if zone.data.get(WIDE) else 1
        margin = LAYERS[0][0] * factor
        (ax, ay), (bx, by) = points
        box = pygame.Rect(
            min(ax, bx) - margin,
            min(ay, by) - margin,
            abs(ax - bx) + margin * 2,
            abs(ay - by) + margin * 2,
        )
        glow = pygame.Surface(box.size)
        start, end = (ax - box.x, ay - box.y), (bx - box.x, by - box.y)
        for width, color in LAYERS:
            LightBridgeRenderer._band(glow, start, end, width * factor * breath / 2, color)
        for i in range(SPARKS):
            part = (clock * SPARK_SPEED + i / SPARKS) % 1.0
            sway = math.sin(clock * 7 + i * 2.4) * 4 * factor
            x = start[0] + (end[0] - start[0]) * part
            y = start[1] + (end[1] - start[1]) * part + sway
            glow.fill(SPARK, (x - 2, y - 2, 4, 4), special_flags=pygame.BLEND_RGB_ADD)
        screen.blit(glow, box.topleft, special_flags=pygame.BLEND_RGB_ADD)

    @staticmethod
    def _band(
        glow: pygame.Surface,
        start: tuple[float, float],
        end: tuple[float, float],
        half: float,
        color: tuple[int, int, int],
    ) -> None:
        """A straight band of light with clean edges in any direction."""
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        if length < 1:
            return
        nx, ny = -dy / length * half, dx / length * half
        corners = (
            (start[0] + nx, start[1] + ny),
            (end[0] + nx, end[1] + ny),
            (end[0] - nx, end[1] - ny),
            (start[0] - nx, start[1] - ny),
        )
        pygame.draw.polygon(glow, color, corners)
