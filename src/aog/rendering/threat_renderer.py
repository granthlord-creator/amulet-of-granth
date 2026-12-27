"""
Classes or Structs:
    ThreatRenderer: Marks the tiles that hostile missiles in the air will cross.

Purpose:
    This module makes arrows and enemy spells readable enough to dodge.
    Red tiles are hit during the next turn, and faint orange ones a turn or more later.
    The player's own tile flashes when standing still would mean being hit.

Description:
    ThreatRenderer draws one ThreatForecast per hostile projectile under the creatures.
    A pulsing outline follows the render clock, so the marks move even while nobody acts.
    Tiles outside the field of view stay unmarked, which keeps hidden terrain hidden.
"""

from __future__ import annotations

import math

import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.rendering.constants import RED, TILE
from aog.systems.projectiles.threat_forecast import ThreatForecast
from aog.systems.stats_system import StatsSystem

LATER = (255, 170, 70)
DANGER = (255, 240, 120)
PULSE = 7.0


class ThreatRenderer:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats
        self._fill = pygame.Surface((TILE, TILE), pygame.SRCALPHA)

    def draw(
        self, screen: pygame.Surface, world: World, offset: tuple[int, int], clock: float
    ) -> None:
        shots = ThreatForecast.hostile(world)
        if not shots:
            return
        beat = 0.5 + 0.5 * math.sin(clock * PULSE)
        turn_time = self._stats.move_time(world.player)
        soon: set[Point] = set()
        later: set[Point] = set()
        for shot in shots:
            forecast = ThreatForecast.of(world, shot, turn_time)
            soon.update(forecast.soon)
            later.update(forecast.later)
        for tile in later - soon:
            self._mark(screen, world, tile, offset, LATER, 28, 1)
        for tile in soon:
            self._mark(screen, world, tile, offset, RED, int(70 + 60 * beat), 2)
        here = world.player.position.point
        if here in soon:
            self._mark(screen, world, here, offset, DANGER, int(60 + 90 * beat), 4)

    def _mark(
        self,
        screen: pygame.Surface,
        world: World,
        tile: Point,
        offset: tuple[int, int],
        color: tuple[int, int, int],
        alpha: int,
        border: int,
    ) -> None:
        x, y = tile
        if not world.game_map.in_bounds(x, y) or not world.visible[x, y]:
            return
        rect = pygame.Rect(x * TILE + offset[0], y * TILE + offset[1], TILE, TILE)
        self._fill.fill((*color, alpha))
        screen.blit(self._fill, rect)
        pygame.draw.rect(screen, color, rect.inflate(-2, -2), border)
