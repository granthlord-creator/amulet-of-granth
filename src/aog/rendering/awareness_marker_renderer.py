"""
Classes or Structs:
    AwarenessMarkerRenderer: Draws a closed eye above monsters that have not noticed the player.

Purpose:
    This module shows at a glance which enemies can still be sneaked up on.
    It turns from blue to orange with suspicion and disappears once the player is noticed.
    Letters Z, a gaze arrow, sound waves and a sack mark sleepers, workers, callers and thieves.

Description:
    AwarenessMarkerRenderer reads the AwarenessComponent of every visible monster.
    The eye is a few plain lines, so it needs no sprite and stays sharp at any size.
    It follows the drawn position from the VisualTracker, not the logical tile.
"""

from __future__ import annotations

import math

import pygame

from aog.content.constants import SLEEPING, WORKING
from aog.core.types import Color, Point
from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.crafts.curse_rules import CurseRules

EYE = (150, 215, 255)
SUSPICIOUS = (255, 176, 64)
FULL_SUSPICION = 60
SHADOW = (10, 10, 20)
LOOT = (240, 200, 90)
CURSE = (225, 40, 70)


class AwarenessMarkerRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface, world: World, visuals: VisualTracker, offset: tuple[int, int]
    ) -> None:
        for monster in world.monsters():
            assert monster.monster is not None
            brain, laden = monster.monster.brain, bool(monster.monster.carried)
            calling = brain.is_calling or brain.drumming or brain.ringing
            cursed = CurseRules.is_cursed(monster)
            busy = calling or laden or cursed
            if not world.spotted(monster) or (monster.awareness.aware and not busy):
                continue
            visual = visuals.get(monster.eid)
            if visual is None:
                continue
            x = round(visual.px * TILE + offset[0] + TILE / 2)
            y = round(visual.py * TILE + offset[1] - 12)
            if cursed:
                AwarenessMarkerRenderer._drop(screen, x, y)
                continue
            if calling:
                AwarenessMarkerRenderer._waves(screen, x, y)
                continue
            if laden:
                AwarenessMarkerRenderer._sack(screen, x, y)
                continue
            doubt = min(1.0, monster.awareness.suspicion / FULL_SUSPICION)
            eye = tuple(round(a + (b - a) * doubt) for a, b in zip(EYE, SUSPICIOUS))
            pastime = monster.monster.pastime
            if pastime.kind == SLEEPING:
                AwarenessMarkerRenderer._snore(screen, x, y, eye)
                continue
            if pastime.kind == WORKING:
                AwarenessMarkerRenderer._gaze(screen, x, y + 12 + TILE // 2, pastime.facing, eye)
            for color, shift in ((SHADOW, 1), (eye, 0)):
                lid = [(x - 6, y + shift), (x - 3, y + 3 + shift)]
                lid += [(x + 3, y + 3 + shift), (x + 6, y + shift)]
                pygame.draw.lines(screen, color, False, lid, 2)
                for dx in (-4, 0, 4):
                    top = y + 3 + shift
                    pygame.draw.line(screen, color, (x + dx, top), (x + dx, top + 3))

    @staticmethod
    def _drop(screen: pygame.Surface, x: int, y: int) -> None:
        """A drop of blood: this one carries a curse and shares its pain."""
        for color, shift in ((SHADOW, 1), (CURSE, 0)):
            pygame.draw.circle(screen, color, (x, y + 2 + shift), 5)
            tip = [(x - 5, y + 1 + shift), (x, y - 8 + shift), (x + 5, y + 1 + shift)]
            pygame.draw.polygon(screen, color, tip)

    @staticmethod
    def _sack(screen: pygame.Surface, x: int, y: int) -> None:
        """A small tied bag: this one is carrying something it stole."""
        for color, shift in ((SHADOW, 1), (LOOT, 0)):
            pygame.draw.circle(screen, color, (x, y + 2 + shift), 5)
            pygame.draw.line(screen, color, (x - 3, y - 5 + shift), (x + 3, y - 5 + shift), 2)

    @staticmethod
    def _snore(screen: pygame.Surface, x: int, y: int, color: Color) -> None:
        """Two rising letters Z instead of the eye: this one is asleep."""
        for ink, shift in ((SHADOW, 1), (color, 0)):
            for left, top, size in ((x - 7, y + 1, 5), (x + 1, y - 5, 7)):
                right, low = left + size, top + size + shift
                top += shift
                z = [(left, top), (right, top), (left, low), (right, low)]
                pygame.draw.lines(screen, ink, False, z, 2)

    @staticmethod
    def _gaze(screen: pygame.Surface, x: int, y: int, facing: Point, color: Color) -> None:
        """A small arrowhead on the side the monster is looking at."""
        length = math.hypot(*facing) or 1.0
        fx, fy = facing[0] / length, facing[1] / length
        reach = TILE * 0.62
        for ink, shift in ((SHADOW, 1), (color, 0)):
            tip = (x + fx * (reach + 6), y + fy * (reach + 6) + shift)
            base = (x + fx * reach, y + fy * reach + shift)
            sides = [(base[0] - fy * 6, base[1] + fx * 6), (base[0] + fy * 6, base[1] - fx * 6)]
            pygame.draw.polygon(screen, ink, [tip, *sides])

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
