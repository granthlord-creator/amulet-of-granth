"""
Classes or Structs:
    InventoryCellPainter: Draws one bag cell or gear slot with its item icon and stack count.

Purpose:
    This module gives every cell of the inventory screen the same look.
    Hovered cells lighten, unique items get a golden frame and valid drop slots glow green.
    Ammunition shows its count, new items carry a sign, and a dragged item leaves its cell.

Description:
    InventoryCellPainter reads item templates from the GameRules content to spot unique items.
    Icons come from the ItemIconResolver so unknown consumables keep their disguise.
    The cell itself is a slot of the shared FramePainter.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.ecs.world import World
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.systems.game_rules import GameRules
from aog.ui.inventory.constants import ICON_SIZE
from aog.ui.new_item_sign import NewItemSign
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS, BRASS_LIGHT, GLASS, GLASS_EDGE, SAND_DEEP


class InventoryCellPainter:
    def __init__(self, theme: UiTheme, icons: ItemIconResolver) -> None:
        self._theme = theme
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
        fresh: bool = False,
    ) -> None:
        shown = key if key and not hidden else None
        unique = shown is not None and rules.content.item(shown).unique
        edge = border or (BRASS_LIGHT if unique else BRASS if hover else GLASS_EDGE)
        self._theme.frames.slot(screen, rect, edge, hover, SAND_DEEP if unique else GLASS)
        if shown is not None:
            screen.blit(self._icons.icon(world, shown, ICON_SIZE), (rect.x + 4, rect.y + 4))
            count = rules.ranged.stacks.label(shown)
            if count:
                self._theme.text.draw(
                    screen, count, (rect.right - 6, rect.bottom - 20), BODY, right=True
                )
            if fresh:
                NewItemSign.draw(screen, rect)
