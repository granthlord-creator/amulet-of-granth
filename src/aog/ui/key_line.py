"""
Classes or Structs:
    KeyLine: Draws a key cap with what it does, centred as one line.

Purpose:
    This module shows the player which key ends or continues a run.
    The death and the victory screen both need the same line.
    Sharing it keeps their keys in the same place and style.

Description:
    KeyLine measures the key cap and the label together before drawing them.
    The key cap comes from the UiTheme, which also names rebound keys.
    It holds no state, so the draw method is static.
"""

from __future__ import annotations

import pygame

from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY

GAP = 10
AGAIN = "Same hero, new dungeon"
TITLE = "Back to the title"
TEXT_SIZE = 22


class KeyLine:
    @staticmethod
    def draw(
        theme: UiTheme,
        screen: pygame.Surface,
        key: str,
        label: str,
        middle: int,
        y: int,
        shifted: bool = False,
    ) -> None:
        width = theme.keys.width(key, shifted) + GAP + theme.text.fonts.width(label, TEXT_SIZE)
        x = middle - width // 2
        used = theme.keys.draw(screen, key, (x, y), shifted)
        theme.text.draw(screen, label, (x + used + GAP, y + 5), BODY)
