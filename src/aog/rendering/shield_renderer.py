"""
Classes or Structs:
    ShieldRenderer: Draws the raised shield on the side a monster is covering.

Purpose:
    This module shows which side of a shieldbearer is safe to attack.
    Without it the player would have to guess why some blows do half damage.
    The shield is only drawn while it really works.

Description:
    ShieldRenderer reads the facing from the BrainComponent of every visible shield carrier.
    It draws a short curved plate at the edge of the tile with plain pygame shapes.
    The position comes from the VisualTracker, so the plate glides along with its bearer.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.world import World
from aog.rendering.constants import OUTLINE, TILE
from aog.rendering.visual_tracker import VisualTracker

PLATE = (205, 175, 105)
REACH, SPREAD = 0.56, 0.7


class ShieldRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface, world: World, visuals: VisualTracker, offset: tuple[int, int]
    ) -> None:
        for monster in world.monsters():
            assert monster.monster is not None
            facing = monster.monster.brain.facing
            carries = world.content.monsters[monster.monster.kind].shield
            if not carries or facing == (0, 0) or not monster.awareness.aware:
                continue
            visual = visuals.get(monster.eid)
            if visual is None or not world.spotted(monster):
                continue
            x = (visual.px + 0.5) * TILE + offset[0]
            y = (visual.py + 0.5) * TILE + offset[1]
            middle = math.atan2(facing[1], facing[0])
            for color, width in ((OUTLINE, 6), (PLATE, 3)):
                points = [
                    (
                        x + math.cos(middle + turn * SPREAD) * TILE * REACH,
                        y + math.sin(middle + turn * SPREAD) * TILE * REACH,
                    )
                    for turn in (-1, -0.5, 0, 0.5, 1)
                ]
                pygame.draw.lines(screen, color, False, points, width)
