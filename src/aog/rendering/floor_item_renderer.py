"""
Classes or Structs:
    FloorItemRenderer: Draws items lying on explored floor tiles.

Purpose:
    This module shows loot on the ground so the player can spot it.
    Items gently bob up and down to catch the eye.
    Items on tiles you have never seen stay hidden.

Description:
    FloorItemRenderer reads the world's floor item dictionary and the explored mask.
    Icons come from the ItemIconResolver so unknown consumables keep their disguise.
    It runs on the main thread like every renderer.
"""

from __future__ import annotations

import math
from collections.abc import Collection

import numpy as np
import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.item_icon_resolver import ItemIconResolver


class FloorItemRenderer:
    def __init__(self, icons: ItemIconResolver) -> None:
        self._icons = icons

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        offset: tuple[int, int],
        clock: float,
        airborne: Collection[Point] = (),
    ) -> None:
        ox, oy = offset
        for (x, y), key in world.floor_items.items():
            if explored[x, y] and (x, y) not in airborne:
                bob = math.sin(clock * 3 + x) * 2
                screen.blit(self._icons.icon(world, key), (x * TILE + ox, y * TILE + oy + bob))
