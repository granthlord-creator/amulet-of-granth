"""
Classes or Structs:
    Hotbar: Buttons for abilities, spells and the tools.

Purpose:
    This module shows everything the hero can do with its key, price and cooldown.
    Players can click a button or press its key.
    Hovering explains what a button does and why it may not be ready.

Description:
    Hotbar asks HotbarLayout for the buttons whenever the known powers change.
    HotbarSlotPainter draws each button, HotbarVeil fades it and HotbarHints explains it.
    The slot_at method tells the playing state what was clicked.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

from aog.rendering.constants import SCREEN_HEIGHT
from aog.ui.constants import HOTBAR_MARGIN
from aog.ui.hotbar_hints import HotbarHints
from aog.ui.hotbar_layout import HotbarLayout, HotbarSlot
from aog.ui.hotbar_powers import HotbarPowers
from aog.ui.hotbar_slot_painter import HotbarSlotPainter
from aog.ui.hotbar_veil import HotbarVeil
from aog.ui.hud_state import HudState
from aog.ui.keywords import ExplainedTooltip
from aog.ui.theme import UiTheme


class Hotbar:
    def __init__(self, theme: UiTheme) -> None:
        self._tooltip = ExplainedTooltip(theme)
        self._painter = HotbarSlotPainter(theme)
        self._powers = HotbarPowers()
        self.slots: tuple[HotbarSlot, ...] = HotbarLayout.slots(self._powers)

    @property
    def top(self) -> int:
        """The upper edge of the highest row, so hints can stand above it."""
        rows = [slot.rect.y for slot in self.slots if not slot.tool]
        return min(rows, default=SCREEN_HEIGHT - HOTBAR_MARGIN)

    def layout(self, powers: HotbarPowers) -> None:
        if powers != self._powers:
            self._powers, self.slots = powers, HotbarLayout.slots(powers)

    def slot_at(self, pos: tuple[int, int]) -> str | None:
        return next((slot.slot_id for slot in self.slots if slot.rect.collidepoint(pos)), None)

    def draw(
        self,
        screen: pygame.Surface,
        hud: HudState,
        mouse: tuple[int, int],
        bodies: Sequence[pygame.Rect] = (),
    ) -> None:
        """Bodies are the places of visible monsters, which a button must not hide."""
        self.layout(hud.powers)
        for slot in self.slots:
            veiled = HotbarVeil.covers(slot, bodies, mouse)
            under = HotbarVeil.lift(screen, slot.rect) if veiled else None
            self._painter.draw(screen, hud, slot, bool(slot.rect.collidepoint(mouse)))
            if under is not None:
                HotbarVeil.lower(screen, slot.rect, under)

    def draw_hint(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        """Drawn after the other panels, so nothing covers the explanation."""
        for slot in self.slots:
            if slot.rect.collidepoint(mouse):
                lines = HotbarHints.lines(hud, slot.slot_id)
                if slot.tool:
                    self._tooltip.draw(screen, lines, (slot.rect.x, slot.rect.bottom + 8))
                    return
                self._tooltip.draw_above(screen, lines, (slot.rect.centerx, slot.rect.y - 14))
