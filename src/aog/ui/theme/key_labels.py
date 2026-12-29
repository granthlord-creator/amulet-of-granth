"""
Classes or Structs:
    KeyLabels: Short names for keys, as printed on the key caps.

Purpose:
    This module turns key codes into words that fit on a small key cap.
    Every hint in the game shows the key the player really chose.
    Letters the pixel font cannot draw get a number instead of a question mark.

Description:
    SHORT lists the names of special keys, and letters are shown in capitals.
    Other keys use the name pygame knows, cut to a few letters.
    It is pure logic and needs no window.
"""

from __future__ import annotations

import pygame

from aog.input.key_chord import KeyChord
from aog.rendering.pixel_font.glyphs import GLYPHS

LONGEST = 6
NO_KEY = "-"
SHIFT_MARK = "\u21e7"
SHORT: dict[int, str] = {
    pygame.K_SPACE: "Space",
    pygame.K_PERIOD: "Dot",
    pygame.K_RETURN: "Enter",
    pygame.K_KP_ENTER: "Enter",
    pygame.K_TAB: "Tab",
    pygame.K_BACKSPACE: "Back",
    pygame.K_DELETE: "Del",
    pygame.K_INSERT: "Ins",
    pygame.K_HOME: "Home",
    pygame.K_END: "End",
    pygame.K_PAGEUP: "PgUp",
    pygame.K_PAGEDOWN: "PgDn",
    pygame.K_UP: "Up",
    pygame.K_DOWN: "Down",
    pygame.K_LEFT: "Left",
    pygame.K_RIGHT: "Right",
    pygame.K_LALT: "Alt",
    pygame.K_RALT: "AltGr",
    pygame.K_KP_PLUS: "Num+",
    pygame.K_KP_MINUS: "Num-",
    pygame.K_KP_MULTIPLY: "Num*",
    pygame.K_KP_DIVIDE: "Num/",
    pygame.K_KP_PERIOD: "Num.",
    pygame.K_KP0: "Num0",
    **{pygame.K_KP1 + i: f"Num{i + 1}" for i in range(9)},
    **{pygame.K_F1 + i: f"F{i + 1}" for i in range(12)},
}


class KeyLabels:
    @staticmethod
    def of(key: int | None) -> str:
        if key is None:
            return NO_KEY
        if KeyChord.is_shifted(key):
            return SHIFT_MARK + KeyLabels.of(KeyChord.plain(key))
        if key in SHORT:
            return SHORT[key]
        name = chr(key).upper() if 32 < key < 0x3000 else pygame.key.name(key).title()
        if name and all(letter in GLYPHS or letter == " " for letter in name):
            return name[:LONGEST]
        return f"#{key % 1000}"
