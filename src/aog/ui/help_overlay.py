"""
Classes or Structs:
    HelpOverlay: Full window with the controls and the rules of time.

Purpose:
    This module shows the controls and basic rules at any time.
    Long centred sentences were hard to search for a single key.
    Keys now stand in columns, and the time magic has its own section.

Description:
    ACTIONS lists key labels with what they do, drawn as key caps in two columns.
    RULES holds the short sentences below, each with an icon and a colour.
    The overlay only draws, and HelpMode closes it.
"""

from __future__ import annotations

import pygame

from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS, MUTED, SAND, TIME

WINDOW = pygame.Rect(90, 20, 1100, 680)
ACTIONS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("W", "A", "S", "D"), "Move (arrows and numpad too)"),
    (("Q", "E", "Z", "C"), "Move diagonally"),
    (("Space",), "Attack the nearest enemy, or aim your bow"),
    (("O",), "Explore automatically"),
    ((".",), "Wait one turn"),
    (("G",), "Pick up what you stand on"),
    (("Enter",), "Take the stairs you stand on"),
    (("1", "2", "3"), "Abilities of your class and race"),
    (("4", "...", "0"), "Spells and shooting"),
    (("R",), "Rewind one turn (hold for more)"),
    (("Tab",), "Hold to peek into the future"),
    (("I",), "Character and bag"),
    (("M",), "Spellbook"),
    (("F1",), "This help"),
    (("Ctrl", "S"), "Save now"),
    (("Esc",), "Pause, save and leave"),
)
RULES = (
    ("sand", TIME, "A rewound turn costs 1 Sand, and your Echo replays it. New floors refill Sands."),
    ("eye", TIME, "Peeking is free. It shows what waiting brings, one turn per Sand you hold."),
    ("star", SAND, "Aiming: click a target, or Space for the nearest. Right-click or Esc cancels."),
    ("book", SAND, "Read tomes to learn spells. Every level lets you raise one stat."),
    ("boot", SAND, "Mouse: click to walk, attack or pick up. Point at things to learn about them."),
    ("cloak", SAND, "Closed eye: not noticed yet; orange is suspicious. Red tiles: a shot comes."),
    ("heart", LOSS, "Death is final once your Sands are gone. It deletes your save."),
)
COLUMN_X = (WINDOW.x + 50, WINDOW.x + 580)
TOP = WINDOW.y + 86
ROW = 32
LABEL_X = 130


class HelpOverlay:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface) -> None:
        text = self._theme.text
        self._theme.frames.dim(screen, (6, 5, 12, 200))
        self._theme.frames.window(screen, WINDOW)
        self._theme.headings.draw(screen, "How to play", WINDOW.centerx, WINDOW.y + 24, 48)
        half = (len(ACTIONS) + 1) // 2
        for i, (keys, label) in enumerate(ACTIONS):
            x, y = COLUMN_X[i // half], TOP + i % half * ROW
            key_x = x
            for key in keys:
                key_x += self._theme.keys.draw(screen, key, (key_x, y)) + 4
            text.draw(screen, label, (x + LABEL_X, y + 5), BODY)
        y = TOP + half * ROW + 16
        self._theme.frames.divider(screen, WINDOW.x + 50, y, WINDOW.w - 100)
        text.draw(screen, "Good to know", (COLUMN_X[0], y + 18), BRASS_LIGHT)
        for i, (icon, color, rule) in enumerate(RULES):
            row_y = y + 46 + i * 28
            self._theme.icons.draw(screen, icon, color, (COLUMN_X[0], row_y - 4))
            text.draw(screen, rule, (COLUMN_X[0] + 34, row_y), BODY)
        text.draw(
            screen, "Press any key to close", (WINDOW.centerx, WINDOW.bottom - 34), MUTED,
            center=True,
        )
