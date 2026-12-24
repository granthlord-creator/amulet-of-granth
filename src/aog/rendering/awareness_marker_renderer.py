"""
Classes or Structs:
    AwarenessMarkerRenderer: Draws a closed eye above monsters that have not noticed the player.

Purpose:
    This module shows at a glance which enemies can still be sneaked up on.
    It turns from blue to orange with suspicion and disappears once the player is noticed.
    A monster about to call for others gets sound waves instead, so it can be stopped in time.

Description:
    AwarenessMarkerRenderer reads the AwarenessComponent of every visible monster.
    The eye is a few plain lines, so it needs no sprite and stays sharp at any size.
    It follows the drawn position from the VisualTracker, not the logical tile.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.visual_tracker import VisualTracker

EYE = (150, 215, 255)
SUSPICIOUS = (255, 176, 64)
FULL_SUSPICION = 60
SHADOW = (10, 10, 20)


class AwarenessMarkerRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface, world: World, visuals: VisualTracker, offset: tuple[int, int]
    ) -> None:
        for monster in world.monsters():
            calling = monster.monster is not None and monster.monster.brain.is_calling
            if not world.spotted(monster) or (monster.awareness.aware and not calling):
                continue
            visual = visuals.get(monster.eid)
            if visual is None:
                continue
            x = round(visual.px * TILE + offset[0] + TILE / 2)
            y = round(visual.py * TILE + offset[1] - 12)
            if calling:
                AwarenessMarkerRenderer._waves(screen, x, y)
                continue
            doubt = min(1.0, monster.awareness.suspicion / FULL_SUSPICION)
            eye = tuple(round(a + (b - a) * doubt) for a, b in zip(EYE, SUSPICIOUS))
            for color, shift in ((SHADOW, 1), (eye, 0)):
                lid = [(x - 6, y + shift), (x - 3, y + 3 + shift)]
                lid += [(x + 3, y + 3 + shift), (x + 6, y + shift)]
                pygame.draw.lines(screen, color, False, lid, 2)
                for dx in (-4, 0, 4):
                    top = y + 3 + shift
                    pygame.draw.line(screen, color, (x + dx, top), (x + dx, top + 3))

    @staticmethod
    def _waves(screen: pygame.Surface, x: int, y: int) -> None:
        """Growing arcs on both sides of a dot: this one is about to call."""
        for color, shift in ((SHADOW, 1), (SUSPICIOUS, 0)):
            pygame.draw.circle(screen, color, (x, y + shift), 2)
            for reach in (6, 11):
                box = pygame.Rect(0, 0, reach * 2, reach * 2)
                box.center = (x, y + shift)
                pygame.draw.arc(screen, color, box, -0.8, 0.8, 2)
                pygame.draw.arc(screen, color, box, math.pi - 0.8, math.pi + 0.8, 2)
