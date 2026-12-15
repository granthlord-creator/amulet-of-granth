"""
Classes or Structs:
    HotbarIconPainter: Draws the symbol inside each hotbar button.

Purpose:
    This module gives every hotbar button a clear picture.
    Cleave shows a swinging blade, Second Wind a green cross and Rewind two arrows.
    Peek shows an eye and the bag a little satchel.

Description:
    HotbarIconPainter draws simple vector shapes with pygame at the button's centre.
    The rewind icon also prints how much Sand is left.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, GREEN, WHITE
from aog.rendering.text_renderer import TextRenderer


class HotbarIconPainter:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def paint(self, screen: pygame.Surface, slot_id: str, rect: pygame.Rect, sand: int) -> None:
        cx, cy = rect.center
        if slot_id == "cleave":
            pygame.draw.arc(screen, (255, 230, 170), rect.inflate(-18, -18), 0.3, 2.9, 5)
            pygame.draw.line(screen, (200, 200, 210), (cx - 10, cy + 14), (cx + 12, cy - 10), 4)
        elif slot_id == "second_wind":
            pygame.draw.rect(screen, GREEN, (cx - 5, cy - 16, 10, 32))
            pygame.draw.rect(screen, GREEN, (cx - 16, cy - 5, 32, 10))
        elif slot_id == "rewind":
            for dx in (-18, -2):
                pygame.draw.polygon(
                    screen, CYAN, [(cx + dx, cy), (cx + dx + 16, cy - 12), (cx + dx + 16, cy + 12)]
                )
            self._text.draw(screen, str(sand), (rect.right - 20, rect.bottom - 18), GOLD, 18)
        elif slot_id == "peek":
            pygame.draw.ellipse(screen, WHITE, (cx - 18, cy - 10, 36, 20), 3)
            pygame.draw.circle(screen, CYAN, (cx, cy), 6)
        elif slot_id == "bag":
            pygame.draw.rect(screen, (140, 100, 60), (cx - 15, cy - 8, 30, 22), border_radius=4)
            pygame.draw.rect(screen, (110, 75, 45), (cx - 15, cy - 8, 30, 8))
            pygame.draw.arc(screen, (170, 130, 80), (cx - 9, cy - 18, 18, 18), 0, 3.14, 3)
