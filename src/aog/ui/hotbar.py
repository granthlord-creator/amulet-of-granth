"""
Classes or Structs:
    Hotbar: The row of ability and power buttons at the bottom of the screen.

Purpose:
    This module lets the player use abilities, rewind, peek and open the bag with the mouse.
    Buttons show cooldowns, whether rewind is possible and whether peek is active.
    Hovering a button explains what it does.

Description:
    Hotbar lays out fixed rectangles centred at the bottom of the logical screen.
    The slot_at method maps a mouse position to a slot id for the input controller.
    Drawing reads a HudState snapshot and the ability registry for cooldown lengths.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.ui.constants import (
    CELL_FILL,
    HOTBAR,
    HOTBAR_GAP,
    HOTBAR_HINTS,
    HOTBAR_MARGIN,
    HOTBAR_SIZE,
    SLOT_HOVER,
)
from aog.ui.hotbar_icon_painter import HotbarIconPainter
from aog.ui.hud_state import HudState

IDLE_BORDER = (110, 95, 120)


class Hotbar:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text
        self._icons = HotbarIconPainter(text)
        total = len(HOTBAR) * HOTBAR_SIZE + (len(HOTBAR) - 1) * HOTBAR_GAP
        x0 = SCREEN_WIDTH // 2 - total // 2
        top = SCREEN_HEIGHT - HOTBAR_SIZE - HOTBAR_MARGIN
        self.rects = [
            pygame.Rect(x0 + i * (HOTBAR_SIZE + HOTBAR_GAP), top, HOTBAR_SIZE, HOTBAR_SIZE)
            for i in range(len(HOTBAR))
        ]

    def slot_at(self, pos: tuple[int, int]) -> str | None:
        for rect, (slot_id, _) in zip(self.rects, HOTBAR):
            if rect.collidepoint(pos):
                return slot_id
        return None

    def draw(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        abilities = hud.rules.abilities
        for rect, (slot_id, key) in zip(self.rects, HOTBAR):
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(screen, (0, 0, 0), rect.inflate(4, 4))
            pygame.draw.rect(screen, SLOT_HOVER if hover else CELL_FILL, rect)
            self._icons.paint(screen, slot_id, rect, hud.sand)
            ability = abilities.get(slot_id)
            cooldown = hud.world.cooldowns.get(slot_id, 0)
            if ability is not None and cooldown > 0:
                shade = pygame.Surface(
                    (rect.w, int(rect.h * cooldown / ability.cooldown)), pygame.SRCALPHA
                )
                shade.fill((0, 0, 0, 170))
                screen.blit(shade, (rect.x, rect.bottom - shade.get_height()))
                self._text.draw(
                    screen, str(cooldown), (rect.centerx, rect.centery - 12), WHITE, 34, center=True
                )
            if slot_id == "rewind" and not hud.can_rewind:
                shade = pygame.Surface(rect.size, pygame.SRCALPHA)
                shade.fill((0, 0, 0, 150))
                screen.blit(shade, rect.topleft)
            active = slot_id == "peek" and hud.peek_active
            pygame.draw.rect(screen, CYAN if active else IDLE_BORDER, rect, 2)
            self._text.draw(screen, key, (rect.x + 4, rect.y + 2), GOLD, 18)
            if hover:
                self._text.draw(
                    screen,
                    HOTBAR_HINTS[slot_id],
                    (rect.centerx, rect.y - 28),
                    WHITE,
                    22,
                    center=True,
                )
