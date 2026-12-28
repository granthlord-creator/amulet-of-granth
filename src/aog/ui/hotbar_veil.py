"""
Classes or Structs:
    HotbarVeil: Makes hotbar buttons see-through while a monster stands behind them.

Purpose:
    This module stops the hotbar from hiding an enemy.
    Only the buttons in the way fade, so the others stay easy to read.
    A button under the mouse is always solid, because the player is reading it.

Description:
    HotbarVeil keeps a copy of the picture under each covered button before it is drawn.
    Afterwards it lays that copy half transparent over the finished button.
    The monsters come as screen rectangles, so it knows nothing about the rules.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

from aog.ui.hotbar_layout import HotbarSlot

VEIL_ALPHA = 150


class HotbarVeil:
    @staticmethod
    def covers(slot: HotbarSlot, bodies: Sequence[pygame.Rect], mouse: tuple[int, int]) -> bool:
        return not slot.rect.collidepoint(mouse) and slot.rect.collidelist(bodies) >= 0

    @staticmethod
    def lift(screen: pygame.Surface, rect: pygame.Rect) -> pygame.Surface:
        """The picture under a button, taken before the button is drawn."""
        return screen.subsurface(rect.clip(screen.get_rect())).copy()

    @staticmethod
    def lower(screen: pygame.Surface, rect: pygame.Rect, under: pygame.Surface) -> None:
        under.set_alpha(VEIL_ALPHA)
        screen.blit(under, rect)
