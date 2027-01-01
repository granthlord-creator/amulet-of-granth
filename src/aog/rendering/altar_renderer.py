"""
Classes or Structs:
    AltarRenderer: Draws the altars of a floor with the sign of their god.

Purpose:
    This module shows where a god can be joined.
    Every god has its own sign, so an altar is recognised from afar.
    Altars stay on the map once they have been seen.

Description:
    AltarRenderer blits the shared altar picture and the god's sign each frame.
    The signs come from an injected painter, so rendering stays free of the interface.
    It runs on the main thread and never changes the world.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.prop_painter import PropPainter
from aog.world.prop_type import PropType

SignPainter = Callable[[str], pygame.Surface]

SIGN_PREFIX = "altar_"
SIGN_RISE = 14


class AltarRenderer:
    def __init__(self, sign: SignPainter | None = None) -> None:
        self._sign = sign

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        props: PropPainter,
        offset: tuple[int, int],
    ) -> None:
        if world.in_temple:
            return  # The TempleRenderer draws the white ones.
        for (x, y), god in world.altars.items():
            if not explored[x, y]:
                continue
            left, top = x * TILE + offset[0], y * TILE + offset[1]
            art = props.prop(PropType.ALTAR)
            screen.blit(art, props.corner(art, left, top))
            if self._sign is None:
                continue
            sign = self._sign(f"{SIGN_PREFIX}{god}")
            screen.blit(sign, sign.get_rect(center=(left + TILE // 2, top + TILE // 2 - SIGN_RISE)))
