"""
Classes or Structs:
    MonsterPlaces: Tells where the visible monsters stand on the screen.

Purpose:
    This module lets the interface step aside for monsters.
    Panels need places in pixels and should not know about the map.
    Monsters the hero cannot see are left out, so a fading button never betrays them.

Description:
    MonsterPlaces is a stateless query over the World and the VisualTracker.
    It uses the smoothed positions, so the places match the picture during a step.
    The result is a list of rectangles of one tile, with some room above for the health bar.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.visual_tracker import VisualTracker

HEADROOM = 10


class MonsterPlaces:
    @staticmethod
    def on_screen(
        world: World, visuals: VisualTracker, offset: tuple[int, int]
    ) -> list[pygame.Rect]:
        places = []
        for monster in world.monsters():
            visual = visuals.get(monster.eid)
            if visual is None or not world.spotted(monster):
                continue
            x, y = round(visual.px * TILE) + offset[0], round(visual.py * TILE) + offset[1]
            places.append(pygame.Rect(x, y - HEADROOM, TILE, TILE + HEADROOM))
        return places
