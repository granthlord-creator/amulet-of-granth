"""
Classes or Structs:
    PourMenu: Two buttons beside a potion, to drink it or to pour it into bombs.

Purpose:
    This module lets an Alchemist choose what happens to a potion.
    It opens with any click on a potion that can be poured.
    A double or right click no longer drinks at once, which wasted good poison.

Description:
    PourMenu only knows its rectangles and draws them with the UiTheme.
    The InventoryController opens it for a bag cell and asks which button was hit.
    It stays inside the window, because the bag sits at its right edge.
"""

from __future__ import annotations

import pygame

from aog.ui.inventory.inventory_layout import InventoryLayout
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BRASS_LIGHT, GLASS_EDGE, TIME

DRINK, POUR = "Drink", "Pour into bombs"
WIDTH, HEIGHT = 156, 32


class PourMenu:
    @staticmethod
    def buttons(index: int) -> dict[str, pygame.Rect]:
        cell = InventoryLayout.bag_rect(index)
        left = cell.x - WIDTH - 6
        return {
            DRINK: pygame.Rect(left, cell.y - 4, WIDTH, HEIGHT),
            POUR: pygame.Rect(left, cell.y + HEIGHT, WIDTH, HEIGHT),
        }

    @classmethod
    def hit(cls, index: int, pos: tuple[int, int]) -> str | None:
        found = (name for name, rect in cls.buttons(index).items() if rect.collidepoint(pos))
        return next(found, None)

    @classmethod
    def draw(
        cls, screen: pygame.Surface, theme: UiTheme, index: int, mouse: tuple[int, int]
    ) -> None:
        for name, rect in cls.buttons(index).items():
            hover = bool(rect.collidepoint(mouse))
            theme.frames.slot(screen, rect, BRASS_LIGHT if hover else GLASS_EDGE, hover)
            color = TIME if name == POUR else BRASS_LIGHT
            theme.text.draw(screen, name, (rect.centerx, rect.y + 9), color, center=True)
