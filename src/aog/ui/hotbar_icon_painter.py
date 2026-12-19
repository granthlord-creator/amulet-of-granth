"""
Classes or Structs:
    HotbarIconPainter: Draws the symbol inside each hotbar button.

Purpose:
    This module gives every hotbar button a clear picture.
    Cleave shows a blade, Second Wind a cross, Rewind two arrows, Peek an eye and the bag a satchel.
    Fire shows a drawn bow, and every other ability or spell shows a seal with its glyph.

Description:
    HotbarIconPainter draws simple vector shapes with pygame at the button's centre.
    The rewind icon also prints how much Sand is left.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, GREEN, WHITE
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.text_renderer import TextRenderer
from aog.ui.icon_source_protocol import IconSourceProtocol

BESPOKE = frozenset({"cleave", "second_wind", "rewind", "peek", "bag", "fire", "spells"})


class HotbarIconPainter:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def paint(
        self,
        screen: pygame.Surface,
        slot_id: str,
        rect: pygame.Rect,
        sand: int,
        ability: IconSourceProtocol | None = None,
    ) -> None:
        cx, cy = rect.center
        if slot_id not in BESPOKE and ability is not None:
            self._seal(screen, rect, ability)
        elif slot_id == "cleave":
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
        elif slot_id == "fire":
            pygame.draw.arc(
                screen, (170, 120, 70), rect.inflate(-20, -14).move(-6, 0), -1.3, 1.3, 4
            )
            pygame.draw.line(screen, (220, 220, 210), (cx - 2, cy - 19), (cx - 2, cy + 19), 1)
            pygame.draw.line(screen, (230, 230, 230), (cx - 14, cy), (cx + 16, cy), 2)
            pygame.draw.polygon(screen, GOLD, [(cx + 18, cy), (cx + 11, cy - 4), (cx + 11, cy + 4)])
        elif slot_id == "spells":
            pygame.draw.rect(screen, (90, 60, 140), (cx - 14, cy - 16, 28, 32), border_radius=3)
            pygame.draw.rect(screen, (230, 220, 190), (cx - 11, cy + 12, 25, 4))
            pygame.draw.circle(screen, CYAN, (cx + 1, cy - 2), 6, 2)
        elif slot_id == "bag":
            pygame.draw.rect(screen, (140, 100, 60), (cx - 15, cy - 8, 30, 22), border_radius=4)
            pygame.draw.rect(screen, (110, 75, 45), (cx - 15, cy - 8, 30, 8))
            pygame.draw.arc(screen, (170, 130, 80), (cx - 9, cy - 18, 18, 18), 0, 3.14, 3)

    def _seal(self, screen: pygame.Surface, rect: pygame.Rect, ability: IconSourceProtocol) -> None:
        cx, cy = rect.center
        color = ability.icon_color
        pygame.draw.circle(screen, shade(color, 0.45), (cx, cy + 2), 20)
        pygame.draw.circle(screen, color, (cx, cy + 2), 20, 3)
        glyph = ability.glyph or ability.display_name[:2].upper()
        self._text.draw(screen, glyph, (cx, cy - 10), color, 22, center=True)
