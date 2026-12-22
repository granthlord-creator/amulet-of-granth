"""
Classes or Structs:
    Hotbar: Row of ability buttons at the bottom of the playing screen.

Purpose:
    This module shows the abilities with their keys, cooldowns and costs.
    Players can click a button or press its key.
    Hovering explains what a button does and how long it still needs.

Description:
    The button rectangles are fixed, and slot_at tells the playing state what was clicked.
    A cooldown covers the button like a clock face and clears clockwise as turns pass.
    Icons, frames and key caps come from the injected UiTheme.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.constants import (
    HOTBAR,
    HOTBAR_COLORS,
    HOTBAR_GAP,
    HOTBAR_HINTS,
    HOTBAR_MARGIN,
    HOTBAR_SIZE,
    HOTBAR_WIDTH,
)
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS, BRASS_LIGHT, GLASS_EDGE, LOSS, MUTED, TIME
from aog.ui.tooltip import Line, Tooltip

ICON_SCALE = 4


class Hotbar:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._tooltip = Tooltip(theme)
        x0 = SCREEN_WIDTH // 2 - HOTBAR_WIDTH // 2
        top = SCREEN_HEIGHT - HOTBAR_SIZE - HOTBAR_MARGIN
        self.rects = [
            pygame.Rect(x0 + i * (HOTBAR_SIZE + HOTBAR_GAP), top, HOTBAR_SIZE, HOTBAR_SIZE)
            for i in range(len(HOTBAR))
        ]

    def slot_at(self, pos: tuple[int, int]) -> str | None:
        for rect, (slot_id, _, _) in zip(self.rects, HOTBAR):
            if rect.collidepoint(pos):
                return slot_id
        return None

    @staticmethod
    def hint(slot_id: str, hud: HudState) -> list[Line]:
        """The hover text, including why a button cannot be used right now."""
        title, description = HOTBAR_HINTS[slot_id]
        lines: list[Line] = [(title, BRASS_LIGHT), (description, BODY)]
        ability = hud.rules.abilities.get(slot_id)
        if ability is not None:
            wait = hud.world.cooldowns.get(slot_id, 0)
            lines.append(
                (f"Ready in {wait} turns", LOSS)
                if wait
                else (f"Ready. Needs {ability.cooldown} turns between uses.", MUTED)
            )
        elif slot_id == "rewind" and not hud.can_rewind:
            lines.append(("No Sand left" if hud.sand <= 0 else "Nothing to take back yet", LOSS))
        return lines

    def draw(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        hovered: tuple[str, pygame.Rect] | None = None
        for rect, (slot_id, key, icon) in zip(self.rects, HOTBAR):
            hover = rect.collidepoint(mouse)
            if hover:
                hovered = (slot_id, rect)
            self._draw_button(screen, hud, rect, slot_id, icon, bool(hover))
            self._theme.keys.draw(screen, key, (rect.x - 4, rect.y - 8))
        if hovered is not None:
            slot_id, rect = hovered
            self._tooltip.draw_above(screen, self.hint(slot_id, hud), (rect.centerx, rect.y - 14))

    def _draw_button(
        self,
        screen: pygame.Surface,
        hud: HudState,
        rect: pygame.Rect,
        slot_id: str,
        icon: str,
        hover: bool,
    ) -> None:
        ability = hud.rules.abilities.get(slot_id)
        cooldown = hud.world.cooldowns.get(slot_id, 0) if ability is not None else 0
        usable = not cooldown and (slot_id != "rewind" or hud.can_rewind)
        active = slot_id == "peek" and hud.peek_active
        border = TIME if active else BRASS_LIGHT if hover else BRASS if usable else GLASS_EDGE
        self._theme.frames.slot(screen, rect, border, hover)
        color = HOTBAR_COLORS[slot_id] if usable else GLASS_EDGE
        image = self._theme.icons.icon(icon, color, ICON_SCALE)
        screen.blit(image, image.get_rect(center=rect.center))
        if ability is not None and cooldown > 0:
            wipe = self._theme.clock.wipe(rect.w // 2 - 2, cooldown / ability.cooldown)
            screen.blit(wipe, (rect.x + 2, rect.y + 2))
            self._theme.text.draw(
                screen, str(cooldown), (rect.centerx, rect.centery - 10), BODY, 34, center=True
            )
