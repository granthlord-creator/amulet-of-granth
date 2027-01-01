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
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS, MUTED, SAND, TIME

WINDOW = pygame.Rect(90, 20, 1100, 680)
ACTIONS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("move_up", "move_left", "move_down", "move_right"), "Move (arrows and numpad too)"),
    (
        ("move_up_left", "move_up_right", "move_down_left", "move_down_right"),
        "Move diagonally",
    ),
    (("attack",), "Attack the nearest enemy, or aim your bow"),
    (("weapon",), "Strike as far as your weapon reaches"),
    (("look",), "Look around with the movement keys"),
    (("explore",), "Explore automatically"),
    (("wait",), "Wait one turn"),
    (("rest",), "Rest: 1 Dream Sand for full health and mana"),
    (("pick_up",), "Pick up what you stand on"),
    (("stairs",), "Take the stairs (or walk there), pray or trade"),
    (("slot_1", "slot_2", "slot_3"), "Abilities of your class"),
    (("Shift", "slot_1", "...", "slot_8"), "Spells (Settings can swap the rows)"),
    (("rewind",), "Rewind: 1 Time Sand for up to 3 turns"),
    (("peek",), "Hold to foresee the future"),
    (("bag",), "Character and bag"),
    (("drink", "read"), "Drink a potion, read a scroll or tome"),
    (("wear", "drop"), "Wear or wield, drop"),
    (("spellbook",), "Spellbook"),
    (("map",), "Large map"),
    (("travel",), "Travel to a floor you know"),
    (("labels",), "Hold to name the items on the floor"),
    (("Esc",), "Pause, settings and saving"),
)
RULES = (
    ("sand", TIME, "Time Sands rewind, Dream Sands rest. Each new floor gives 2 Time and 1 Dream."),
    ("eye", TIME, "Foresee is free. It shows what waiting brings, 3 turns ahead."),
    ("star", SAND, "Aiming: click or use the movement keys. Tab: next, Space: shoot, Esc: cancel."),
    ("book", SAND, "Read tomes to learn spells. Every level lets you raise one stat."),
    ("boot", SAND, "Mouse: click the floor or map to walk. Rest it on things to learn more."),
    ("cloak", SAND, "Closed eye: not noticed yet; orange is suspicious. Red tiles: a shot comes."),
    ("heart", LOSS, "Death ends the run and deletes your save, unless you chose Merciful."),
)
COLUMN_X = (WINDOW.x + 50, WINDOW.x + 580)
TOP = WINDOW.y + 86
ROW = 27
RULE_ROW = 27
LABEL_X = 130


class HelpOverlay:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface) -> None:
        text = self._theme.text
        self._theme.frames.dim(screen, (6, 5, 12, 200))
        self._theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        self._theme.headings.draw(screen, "How to play", WINDOW.centerx, WINDOW.y + 24, 48)
        half = (len(ACTIONS) + 1) // 2
        for i, (keys, label) in enumerate(ACTIONS):
            x, y = COLUMN_X[i // half], TOP + i % half * ROW
            key_x = x
            for key in keys:
                key_x += self._theme.keys.draw(screen, key, (key_x, y)) + 4
            text.draw(screen, label, (max(x + LABEL_X, key_x + 8), y + 5), BODY)
        y = TOP + half * ROW + 10
        self._theme.frames.divider(screen, WINDOW.x + 50, y, WINDOW.w - 100)
        text.draw(screen, "Good to know", (COLUMN_X[0], y + 18), BRASS_LIGHT)
        for i, (icon, color, rule) in enumerate(RULES):
            row_y = y + 46 + i * RULE_ROW
            self._theme.icons.draw(screen, icon, color, (COLUMN_X[0], row_y - 4))
            text.draw(screen, rule, (COLUMN_X[0] + 34, row_y), BODY)
        text.draw(
            screen, "Press any key or click to close", (WINDOW.centerx, WINDOW.bottom - 34), MUTED,
            center=True,
        )
