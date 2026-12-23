"""
Classes or Structs:
    Hotbar: Buttons for abilities, spells, shooting and the time tools.

Purpose:
    This module shows everything the hero can do with its key, price and cooldown.
    Players can click a button or press its key.
    Hovering explains what a button does and why it may not be ready.

Description:
    Hotbar asks HotbarLayout for the buttons whenever the known powers change.
    Each button is drawn by the HotbarSlotPainter and explained by HotbarHints.
    The slot_at method tells the playing state what was clicked.
"""

from __future__ import annotations

import pygame

from aog.ui.hotbar_hints import HotbarHints
from aog.ui.hotbar_layout import HotbarLayout, HotbarSlot
from aog.ui.hotbar_slot_painter import HotbarSlotPainter
from aog.ui.hud_state import HudState
from aog.ui.keywords import ExplainedTooltip
from aog.ui.theme import UiTheme


class Hotbar:
    def __init__(self, theme: UiTheme) -> None:
        self._tooltip = ExplainedTooltip(theme)
        self._painter = HotbarSlotPainter(theme)
        self._powers: tuple[str, ...] = ()
        self.slots: tuple[HotbarSlot, ...] = HotbarLayout.slots(())

    @property
    def top(self) -> int:
        """The upper edge of the highest row, so hints can stand above it."""
        return self.slots[0].rect.y

    def layout(self, powers: tuple[str, ...]) -> None:
        if powers != self._powers:
            self._powers, self.slots = powers, HotbarLayout.slots(powers)

    def slot_at(self, pos: tuple[int, int]) -> str | None:
        return next((slot.slot_id for slot in self.slots if slot.rect.collidepoint(pos)), None)

    def draw(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        self.layout(hud.hotbar_keys)
        for slot in self.slots:
            self._painter.draw(screen, hud, slot, bool(slot.rect.collidepoint(mouse)))

    def draw_hint(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        """Drawn after the other panels, so nothing covers the explanation."""
        for slot in self.slots:
            if slot.rect.collidepoint(mouse):
                lines = HotbarHints.lines(hud, slot.slot_id)
                self._tooltip.draw_above(screen, lines, (slot.rect.centerx, slot.rect.y - 14))
