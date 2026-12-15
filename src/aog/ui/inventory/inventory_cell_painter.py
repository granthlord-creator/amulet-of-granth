"""
Classes or Structs:
    InventoryCellPainter: Draws one bag cell or gear slot with its item icon.

Purpose:
    This module gives every cell of the inventory screen the same look.
    Hovered cells lighten, unique items get a golden frame and valid drop slots glow green.
    An item being dragged is hidden from its cell while it follows the mouse.

Description:
    InventoryCellPainter reads item templates from the GameRules content to spot unique items.
    Icons come from the ItemIconResolver so unknown consumables keep their disguise.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.ecs.world import World
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.systems.game_rules import GameRules
from aog.ui.constants import CELL_FILL, CELL_HOVER
from aog.ui.inventory.constants import ICON_SIZE

UNIQUE_FILL = (70, 56, 30)
UNIQUE_BORDER = (200, 160, 80)
CELL_BORDER = (80, 68, 90)


class InventoryCellPainter:
    def __init__(self, icons: ItemIconResolver) -> None:
        self._icons = icons

    def paint(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        rect: pygame.Rect,
        key: str | None,
        hidden: bool = False,
        border: Color | None = None,
        hover: bool = False,
    ) -> None:
        unique = bool(key) and rules.content.item(key).unique
        pygame.draw.rect(screen, (0, 0, 0), rect.inflate(4, 4))
        pygame.draw.rect(screen, CELL_HOVER if hover else CELL_FILL, rect)
        if unique:
            pygame.draw.rect(screen, UNIQUE_FILL, rect)
        pygame.draw.rect(screen, border or (UNIQUE_BORDER if unique else CELL_BORDER), rect, 2)
        if key and not hidden:
            screen.blit(self._icons.icon(world, key, ICON_SIZE), (rect.x + 4, rect.y + 4))
