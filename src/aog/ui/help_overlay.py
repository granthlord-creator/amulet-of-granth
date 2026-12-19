"""
Classes or Structs:
    HelpOverlay: Full-screen list of controls and rules.

Purpose:
    This module teaches the controls without leaving the game.
    It explains movement, fighting, items, stairs, abilities, rewind, peek and saving.
    It toggles with F1 and closes with Esc.

Description:
    HelpOverlay darkens the screen and draws centred lines of text in three sizes.
    The text lives in a module-level tuple so it is easy to edit.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer

HELP_LINES = (
    ("HOW TO PLAY", GOLD, 48),
    ("", WHITE, 22),
    (
        "Move: arrow keys, WASD (+ Q E Z C for diagonals), numpad, or click where you want to go",
        WHITE,
        26,
    ),
    ("Attack: walk into a monster, or click it", WHITE, 26),
    (
        "Auto-attack nearest enemy: Space      Auto-explore: O      Wait a turn: . or numpad 5",
        WHITE,
        26,
    ),
    (
        "Pick up: G (or click yourself)   Bag: I (double-click scrolls and potions to use them)",
        WHITE,
        26,
    ),
    (
        "Stairs: stand on them and press Enter (or click them). Floors stay as you left them.",
        WHITE,
        26,
    ),
    ("Speed: faster characters act more often. Daggers swing fast, two-handers slow.", WHITE, 26),
    (
        "Abilities: keys 1-3 (two from your class, one from your race). Hover the hotbar.",
        WHITE,
        26,
    ),
    (
        "Spells: read tomes to learn them, M opens the spellbook, click the map to aim.",
        CYAN,
        26,
    ),
    (
        "Perks: every 3 levels pick one. Some race + class pairings unlock a secret combo perk",
        WHITE,
        26,
    ),
    (
        "Rewind: R, 1 Sand per turn. You have 3 Sands; "
        "they refill the first time you reach a floor.",
        CYAN,
        26,
    ),
    ("Peek: hold Tab to see 1 turn ahead per Sand you hold.", CYAN, 26),
    ("Save: Ctrl+S.  Esc saves and quits. Dying deletes your save: death is permanent.", WHITE, 26),
    ("", WHITE, 22),
    ("Press F1 or Esc to close", GREY, 22),
)


class HelpOverlay:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def draw(self, screen: pygame.Surface) -> None:
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 210))
        screen.blit(shade, (0, 0))
        y = 140
        for line, color, size in HELP_LINES:
            self._text.draw(screen, line, (SCREEN_WIDTH // 2, y), color, size, center=True)
            y += size + 10
