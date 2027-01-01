"""
Classes or Structs:
    ItemPickOverlay: Row of item cards shown after reading a Scroll of Acquirement.

Purpose:
    This module shows what each offered item does before the player picks one.
    The cards say the same as the tooltips in the bag, so nothing has to be learned twice.
    Cards are taller here, because some weapons have a lot to say.

Description:
    ItemPickOverlay fills in the cards of the BaseCardOverlay Template Method.
    ItemDescriber writes the text and ItemIconResolver draws the picture.
    The picked card goes through CardPickMode into a ChooseItemCommand.
"""

from __future__ import annotations

import pygame

from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.ui.base_card_overlay import PADDING, BaseCardOverlay
from aog.ui.facts.tome_lines import TomeLines
from aog.ui.hud_state import HudState
from aog.ui.item_describer import ItemDescriber
from aog.ui.theme import UiTheme

ICON = 48
LINE = 19


class ItemPickOverlay(BaseCardOverlay):
    card_height, card_width = 400, 320

    def __init__(
        self, theme: UiTheme, icons: ItemIconResolver, describer: ItemDescriber
    ) -> None:
        super().__init__(theme)
        self._icons = icons
        self._describer = describer

    def title(self, hud: HudState) -> str:
        offers = hud.world.item_offers
        relic = offers and hud.rules.content.item(offers[0][0]).relic
        return f"{relic.title()} offers you one of three" if relic else "Choose an item"

    def count(self, hud: HudState) -> int:
        offers = hud.world.item_offers
        return len(offers[0]) if offers else 0

    def card(
        self, screen: pygame.Surface, rect: pygame.Rect, hud: HudState, index: int, chosen: bool
    ) -> None:
        text, key = self._theme.text, hud.world.item_offers[0][index]
        icon = self._icons.icon(hud.world, key, ICON)
        screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.y + 38)))
        lines = self._describer.lines(hud.world, key)
        (name, color), *details = TomeLines.add(hud.world, hud.rules, key, lines)
        rows = text.wrap(name, rect.w - PADDING * 2)
        top = rect.y + (78 if len(rows) == 1 else 70)
        for i, row in enumerate(rows):
            text.draw(screen, row, (rect.centerx, top + i * LINE), color, center=True)
        y = rect.y + 130
        for line, shade in details:
            for row in text.wrap(line, rect.w - PADDING * 2):
                text.draw(screen, row, (rect.x + PADDING, y), shade)
                y += LINE
