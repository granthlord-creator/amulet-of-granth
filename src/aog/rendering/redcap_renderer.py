"""
Classes or Structs:
    RedcapRenderer: Draws the mushrooms that Veshka leaves for her followers.

Purpose:
    This module shows the redcaps that grow where enemies fell.
    The hero eats one by stepping on it, so it has to be easy to spot.
    They sway a little, unlike everything else that lies around.

Description:
    RedcapRenderer is stateless and reads the FaithComponent of the hero.
    The picture comes from the PropPainter, like a pile of gold.
    It runs on the main thread and never changes the world.
"""

from __future__ import annotations

import math

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.prop_painter import PropPainter
from aog.systems.faith.constants import REDCAP


class RedcapRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        props: PropPainter,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        for x, y in world.redcaps():
            if explored[x, y]:
                art = props.picture(REDCAP)
                left, top = props.corner(art, x * TILE + offset[0], y * TILE + offset[1])
                sway = round(math.sin(clock * 3 + x * 1.7 + y))
                screen.blit(art, (left, top + sway))
