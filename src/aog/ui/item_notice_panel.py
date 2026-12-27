"""
Classes or Structs:
    ItemNoticePanel: Draws the picture and name of the item that was just used.

Purpose:
    This module makes the used item easy to notice without getting in the way.
    A small plate stays readable over the map, the bag and other floating texts.
    It drifts upward and fades, so the eye catches it once and then forgets it.

Description:
    ItemNoticePanel paints the plate on its own surface and fades that surface as a whole.
    It reads an ItemNotice timer and asks ItemIconResolver for the item's picture.
    PlayingView draws it last, so nothing can cover it.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.effects.item_notice import ItemNotice
from aog.rendering.constants import SCREEN_WIDTH
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import SAND

HEIGHT = 44
ICON = 32
TOP = 232
RISE_SPEED = 10


class ItemNoticePanel:
    def __init__(self, theme: UiTheme, icons: ItemIconResolver) -> None:
        self._theme = theme
        self._icons = icons

    def draw(self, screen: pygame.Surface, world: World, notice: ItemNotice) -> None:
        if not notice.visible:
            return
        text, size = self._theme.text, self._theme.reading.size
        width = (text.fonts.width(notice.name, size) + ICON + 40) // 2 * 2
        plate = pygame.Surface((width, HEIGHT), pygame.SRCALPHA)
        self._theme.frames.plate(plate, plate.get_rect())
        plate.blit(self._icons.icon(world, notice.item_key, ICON), (12, (HEIGHT - ICON) // 2))
        text.draw(plate, notice.name, (ICON + 22, 26 - size // 2), SAND, size)
        plate.set_alpha(int(255 * notice.opacity))
        y = TOP - int(notice.age * RISE_SPEED)
        screen.blit(plate, ((SCREEN_WIDTH - width) // 2, y))
