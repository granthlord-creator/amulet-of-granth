"""
Classes or Structs:
    CoffinRenderer: Draws every coffin closed, ajar or open.

Purpose:
    This module shows at a glance which coffins have been searched.
    A crooked lid is the only warning that something sleeps inside.
    Attentive players can use it to strike first.

Description:
    CoffinRenderer reads the map's coffins and the world's closed ones each frame.
    A coffin with a lurking monster is drawn ajar, and one that left its bed leaves it open.
    It keeps no state, so rewinding needs no extra work.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.prop_painter import AJAR_COFFIN, OPEN_COFFIN, PropPainter
from aog.world.prop_type import PropType


class CoffinRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        props: PropPainter,
        offset: tuple[int, int],
    ) -> None:
        coffins = world.game_map.coffins
        if not coffins:
            return
        ajar = {m.position.point for m in world.monsters() if world.lurking(m)}
        for x, y in coffins:
            if not explored[x, y]:
                continue
            if (x, y) in ajar:
                art = props.picture(AJAR_COFFIN)
            elif (x, y) in world.coffins:
                art = props.prop(PropType.COFFIN)
            else:
                art = props.picture(OPEN_COFFIN)
            screen.blit(art, props.corner(art, x * TILE + offset[0], y * TILE + offset[1]))
