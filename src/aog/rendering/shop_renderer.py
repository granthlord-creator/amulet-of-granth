"""
Classes or Structs:
    ShopRenderer: Draws piles of gold and the signs above merchants.

Purpose:
    This module shows where gold lies and what a merchant sells.
    Every kind of shop has its own sign, so it is recognised from afar.
    Gold in a closed coffin stays a secret.

Description:
    ShopRenderer blits onto the map each frame; the merchant belongs to the map picture.
    The signs come from an injected painter, so rendering stays free of the interface.
    It runs on the main thread and never changes the world.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.altar_renderer import SignPainter
from aog.rendering.constants import TILE
from aog.rendering.sprites.prop_painter import PropPainter

SIGN_PREFIX = "shop_"
SIGN_RISE = 30
GOLD_PICTURE = "gold_pile"


class ShopRenderer:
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
        for (x, y) in world.gold_piles:
            if explored[x, y] and world.game_map.walkable[x, y]:
                art = props.picture(GOLD_PICTURE)
                left, top = x * TILE + offset[0], y * TILE + offset[1]
                screen.blit(art, props.corner(art, left, top))
        if self._sign is None:
            return
        for (x, y), shop in world.shops.items():
            if explored[x, y]:
                sign = self._sign(f"{SIGN_PREFIX}{shop.kind}")
                center = (x * TILE + offset[0] + TILE // 2, y * TILE + offset[1] - SIGN_RISE // 2)
                screen.blit(sign, sign.get_rect(center=center))
