"""
Classes or Structs:
    None

Purpose:
    This module holds the layout numbers and labels used by the interface panels.
    The hotbar order, its key labels and its hover hints are defined once here.
    Panel colours shared by several widgets live here too.

Description:
    HOTBAR lists the slot id and key label of each hotbar button from left to right.
    HOTBAR_HINTS gives the hover text of each button.
    PANEL colours are plain RGB tuples read by the widgets.
"""

from __future__ import annotations

HOTBAR: tuple[tuple[str, str], ...] = (
    ("cleave", "1"),
    ("second_wind", "2"),
    ("rewind", "R"),
    ("peek", "Tab"),
    ("bag", "I"),
)
HOTBAR_HINTS = {
    "rewind": "Rewind 1 turn for 1 Sand (hold to keep rewinding)",
    "peek": "Peek: see 1 turn ahead per Sand you hold",
    "bag": "Character & bag",
    "cleave": "Cleave: hit every adjacent enemy",
    "second_wind": "Second Wind: heal 35%",
}
HOTBAR_SIZE = 60
HOTBAR_GAP = 8
HOTBAR_MARGIN = 14

PANEL_FILL = (28, 22, 34)
PANEL_BORDER = (110, 95, 120)
CELL_FILL = (38, 32, 46)
CELL_HOVER = (52, 44, 60)
SLOT_HOVER = (60, 52, 70)
LOG_LINES = 6
LINE_HEIGHT = 22
