"""
Classes or Structs:
    ItemMenu: A small list of verbs beside an item in the bag.

Purpose:
    This module shows the player which keys do what with the chosen item.
    Nobody has to learn the letters by heart, because the menu prints them.
    It also takes the arrow keys and clicks.

Description:
    ItemMenu holds the verbs of one cell and the row that is chosen.
    It opens to the left of a bag cell and to the right of a worn item.
    Choosing a verb only returns it, and InventoryKeyboard runs it.
"""

from __future__ import annotations

import pygame

from aog.input.constants import ARROW_STEPS, MENU_CONFIRM_KEYS
from aog.ui.inventory.item_verbs import ItemVerb
from aog.ui.inventory.constants import PANEL
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GLASS_EDGE

WIDTH, ROW, GAP = 190, 32, 6


class ItemMenu:
    def __init__(self, cell: pygame.Rect, verbs: tuple[ItemVerb, ...], to_left: bool) -> None:
        self.verbs = verbs
        self.selected = 0
        left = cell.x - WIDTH - GAP if to_left else cell.right + GAP
        top = min(cell.y, PANEL.bottom - GAP - ROW * len(verbs))
        self.rects = [pygame.Rect(left, top + i * ROW, WIDTH, ROW) for i in range(len(verbs))]

    def on_key(self, key: int) -> ItemVerb | None:
        """The verb a key asks for; the arrows only move the choice."""
        step = ARROW_STEPS.get(key)
        if step is not None:
            self.selected = (self.selected + step[1]) % len(self.verbs)
            return None
        if key in MENU_CONFIRM_KEYS:
            return self.verbs[self.selected]
        return next((verb for verb in self.verbs if ord(verb.letter) == key), None)

    def hit(self, pos: tuple[int, int]) -> ItemVerb | None:
        rows = zip(self.verbs, self.rects, strict=True)
        return next((verb for verb, rect in rows if rect.collidepoint(pos)), None)

    def draw(self, screen: pygame.Surface, theme: UiTheme) -> None:
        for i, (verb, rect) in enumerate(zip(self.verbs, self.rects, strict=True)):
            chosen = i == self.selected
            theme.frames.slot(screen, rect, BRASS_LIGHT if chosen else GLASS_EDGE, chosen)
            theme.keys.draw(screen, verb.letter, (rect.x + 8, rect.y + 4))
            color = BRASS_LIGHT if chosen else BODY
            theme.text.draw(screen, verb.label, (rect.x + 42, rect.y + 9), color)
