"""
Classes or Structs:
    ShopView: The window in which the hero buys from a merchant.

Purpose:
    This module shows the whole shelf with prices, and the chosen piece in detail.
    Prices out of reach are red, so the player sees at once what is possible.
    Buying always needs the button or Enter, so a stray click costs nothing.

Description:
    ShopView draws the goods on the left and the text of GoodsLines on the right.
    It keeps the chosen place and whether a final purchase was asked for once already.
    ShopMode moves the choice and asks what a click hit.
"""

from __future__ import annotations

import pygame

from aog.content.shop_book import TIME_SAND
from aog.core.types import Color, Point
from aog.ecs.shop import SOLD, Shop
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.rendering.shop_renderer import SIGN_PREFIX
from aog.ui.hud_state import HudState
from aog.ui.item_describer import ItemDescriber
from aog.ui.shop.goods_lines import GoodsLines
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import (
    BODY,
    BRASS_LIGHT,
    FAINT,
    GLASS_LIFT,
    LOSS,
    MUTED,
    SAND,
    TIME,
)

WINDOW = pygame.Rect(120, 50, 1040, 620)
MARGIN, TOP = 30, WINDOW.y + 112
ROW_W, ROW_H = 460, 48
DETAILS = pygame.Rect(WINDOW.x + 515, TOP, WINDOW.w - 515 - MARGIN, 436)
BUTTON = pygame.Rect(0, 0, 340, 44)
BUTTON.midbottom = (DETAILS.centerx, WINDOW.bottom - 20)
LINE, GAP, ICON = 20, 3, 32
SURE = "Yes, buy it for good"


class ShopView:
    def __init__(
        self, theme: UiTheme, icons: ItemIconResolver, describer: ItemDescriber
    ) -> None:
        self._theme = theme
        self._icons = icons
        self._goods = GoodsLines(describer)
        self.chosen = 0
        self.sure = False

    def open(self, shop: Shop) -> None:
        """Start at the first piece that is still there."""
        left = [index for index, key in enumerate(shop.goods) if key != SOLD]
        self.choose(left[0] if left else 0)

    def choose(self, index: int) -> None:
        self.chosen, self.sure = index, False

    def walk(self, step: int, shop: Shop) -> None:
        self.choose((self.chosen + step) % len(shop.goods))

    @staticmethod
    def row(index: int) -> pygame.Rect:
        return pygame.Rect(WINDOW.x + MARGIN, TOP + index * ROW_H, ROW_W, ROW_H - 4)

    def row_at(self, pos: tuple[int, int], shop: Shop) -> int | None:
        rows = range(len(shop.goods))
        return next((i for i in rows if self.row(i).collidepoint(pos)), None)

    @staticmethod
    def hits_button(pos: tuple[int, int]) -> bool:
        return BUTTON.collidepoint(pos)

    def draw(
        self, screen: pygame.Surface, hud: HudState, spot: Point, refusal: str | None
    ) -> None:
        shop = hud.world.shops.get(spot)
        if shop is None:
            return
        theme, text = self._theme, self._theme.text
        kind = hud.rules.content.shops.kinds[shop.kind]
        theme.frames.dim(screen, (6, 5, 12, 190))
        theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        sign = theme.powers.icon(f"{SIGN_PREFIX}{shop.kind}", 4)
        screen.blit(sign, sign.get_rect(center=(WINDOW.x + 58, WINDOW.y + 54)))
        theme.headings.draw(screen, kind.name, WINDOW.centerx, WINDOW.y + 16, 36)
        text.draw(
            screen, f'"{kind.greeting}"', (WINDOW.centerx, WINDOW.y + 66), MUTED, center=True
        )
        theme.frames.divider(screen, WINDOW.x + MARGIN, TOP - 16, WINDOW.w - MARGIN * 2)
        for index, key in enumerate(shop.goods):
            self._row(screen, hud, index, key)
        self._purse(screen, hud)
        key = shop.good(self.chosen)
        if key != SOLD:
            self._details(screen, hud, key)
            self._button(screen, hud, key, refusal)

    def _row(self, screen: pygame.Surface, hud: HudState, index: int, key: str) -> None:
        text, row = self._theme.text, self.row(index)
        if index == self.chosen:
            screen.fill(GLASS_LIFT, row)
            screen.fill(BRASS_LIGHT, (row.x, row.y, 3, row.h))
        middle = row.y + 14
        if key == SOLD:
            text.draw(screen, "Sold", (row.x + 56, middle), FAINT)
            return
        if key == TIME_SAND:
            icon = self._theme.icons.icon("sand", TIME, 3)
        else:
            icon = self._icons.icon(hud.world, key, ICON)
        screen.blit(icon, icon.get_rect(center=(row.x + 30, row.centery)))
        price = hud.rules.trade.appraiser.value(key)
        color = SAND if price <= hud.world.gold else LOSS
        text.draw(screen, str(price), (row.right - 34, middle), color, right=True)
        self._theme.icons.draw(screen, "coin", color, (row.right - 28, row.y + 10))
        name, shade = self._goods.name(hud, key)
        text.draw(screen, self._short(name, ROW_W - 150), (row.x + 56, middle), shade)

    def _short(self, name: str, width: int) -> str:
        rows = self._theme.text.wrap(name, width)
        return rows[0] if len(rows) == 1 else f"{rows[0]} ..."

    def _purse(self, screen: pygame.Surface, hud: HudState) -> None:
        y = BUTTON.y + 14
        left = WINDOW.x + MARGIN + 10
        width = self._theme.icons.draw(screen, "coin", SAND, (left, y - 4))
        place = (left + width + 8, y)
        self._theme.text.draw(screen, f"You have {hud.world.gold} gold", place, BODY)

    def _details(self, screen: pygame.Surface, hud: HudState, key: str) -> None:
        for row, pos, color in self.detail_rows(hud, key):
            self._theme.text.draw(screen, row, pos, color)

    def detail_rows(self, hud: HudState, key: str) -> list[tuple[str, tuple[int, int], Color]]:
        """Every row about a piece with its place; the comparison takes two columns."""
        placed, y = [], DETAILS.y
        for sentence, color in (self._goods.name(hud, key), *self._goods.about(hud, key)):
            for row in self._theme.text.wrap(sentence, DETAILS.w):
                placed.append((row, (DETAILS.x, y), color))
                y += LINE
            y += GAP
        changes = self._goods.changes(hud, key)
        if not changes:
            return placed
        y += GAP * 2
        placed.append(("If you wear it:", (DETAILS.x, y), BRASS_LIGHT))
        columns = 2 if len(changes) > 1 else 1
        for index, (sentence, color) in enumerate(changes):
            line, column = divmod(index, columns)
            place = (DETAILS.x + column * DETAILS.w // 2, y + (line + 1) * LINE)
            placed.append((sentence, place, color))
        return placed

    def _button(
        self, screen: pygame.Surface, hud: HudState, key: str, refusal: str | None
    ) -> None:
        text = self._theme.text
        self._theme.frames.plate(screen, BUTTON)
        place = (BUTTON.centerx, BUTTON.centery - 6)
        if refusal is not None:
            text.draw(screen, refusal, place, LOSS, center=True)
            return
        price = hud.rules.trade.appraiser.value(key)
        label = SURE if self.sure else f"Buy for {price} gold"
        text.draw(screen, label, place, BRASS_LIGHT, center=True)
