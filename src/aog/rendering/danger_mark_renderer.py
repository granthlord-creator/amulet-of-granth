"""
Classes or Structs:
    DangerMarkRenderer: Outlines the tiles a Champion's power is about to strike.

Purpose:
    This module shows exactly which tiles to leave, and how soon.
    The outline thickens in the last turn, when it is time to be gone.
    It is drawn after the light, so no dark corner can hide it.

Description:
    DangerMarkRenderer reads the ground zones that belong to Champion powers.
    It draws pulsing frames in the colour of each zone with plain pygame shapes.
    Only tiles in sight are marked, like every other warning.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.systems.bombs.constants import BOMB_ZONE
from aog.systems.bosses.constants import SLAM_ZONE
from aog.systems.champions.constants import BURST_ZONE, ECHO_ZONE
from aog.systems.cold_wave.constants import COLD_ZONE
from aog.systems.court.constants import HANDS_ZONE, SWEEP_ZONE

MARKED = frozenset(
    {BOMB_ZONE, BURST_ZONE, ECHO_ZONE, SLAM_ZONE, SWEEP_ZONE, HANDS_ZONE, COLD_ZONE}
)
PULSE = 7.0


class DangerMarkRenderer:
    def __init__(self) -> None:
        self._fill = pygame.Surface((TILE, TILE), pygame.SRCALPHA)

    def draw(
        self, screen: pygame.Surface, world: World, offset: tuple[int, int], clock: float
    ) -> None:
        beat = 0.5 + 0.5 * math.sin(clock * PULSE)
        for zone in world.zones:
            if zone.effect_key not in MARKED:
                continue
            last = zone.turns_left <= 1 or zone.effect_key == COLD_ZONE
            self._fill.fill((*zone.color, int((35 if last else 20) + 30 * beat)))
            for x, y in zone.tiles:
                if world.is_visible(x, y):
                    rect = pygame.Rect(x * TILE + offset[0], y * TILE + offset[1], TILE, TILE)
                    screen.blit(self._fill, rect)
                    frame = rect.inflate(-2, -2)
                    pygame.draw.rect(screen, zone.color, frame, 3 if last else 1)
