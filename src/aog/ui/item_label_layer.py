"""
Classes or Structs:
    ItemLabelLayer: Name tags over the items on the floor.

Purpose:
    This module lets the player see all loot at a glance while a key is held.
    Small or half-hidden items are easy to overlook on a dark floor.
    The tags vanish on release, so the map stays clean the rest of the time.

Description:
    ItemLabelLayer names every item that is drawn on the explored map and inside the screen.
    Its stack method moves tags upward until none of them overlap.
    Names and colours come from ItemDescriber, so unknown items keep their secret.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from aog.ui.item_describer import ItemDescriber
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BRASS_DARK, OUTLINE

PADDING = 8
GAP = 2


class ItemLabelLayer:
    def __init__(self, theme: UiTheme, describer: ItemDescriber) -> None:
        self._theme = theme
        self._describer = describer

    @staticmethod
    def stack(rects: list[pygame.Rect]) -> list[pygame.Rect]:
        """Move tags up until they no longer overlap; the lowest ones keep their place."""
        placed: list[pygame.Rect] = []
        for rect in rects:
            tag = rect.copy()
            while (hit := tag.collidelist(placed)) >= 0:
                tag.bottom = placed[hit].top - GAP
            placed.append(tag)
        return placed

    def draw(
        self, screen: pygame.Surface, world: World, explored: np.ndarray, offset: tuple[int, int]
    ) -> None:
        view = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        text, tags, rects = self._theme.text, [], []
        size = self._theme.reading.size
        for (x, y), key in sorted(world.floor_items.items(), key=lambda row: (-row[0][1], row[0])):
            tile = pygame.Rect(x * TILE + offset[0], y * TILE + offset[1], TILE, TILE)
            if not explored[x, y] or not view.colliderect(tile):
                continue
            name, color = self._describer.lines(world, key)[0]
            rect = pygame.Rect(0, 0, text.fonts.width(name, size) + PADDING * 2, size + 2)
            rect.midbottom = (tile.centerx, tile.top - GAP)
            tags.append((name, color))
            rects.append(rect)
        for (name, color), rect in zip(tags, self.stack(rects), strict=True):
            screen.fill(BRASS_DARK, rect)
            screen.fill(OUTLINE, rect.inflate(-2, -2))
            text.draw(screen, name, (rect.x + PADDING, rect.y + 5), color, size)
