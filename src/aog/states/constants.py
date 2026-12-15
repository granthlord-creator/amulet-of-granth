"""
Classes or Structs:
    None

Purpose:
    This module holds colours and sizes shared by the menu screens.
    The title, class selection and loading screens share one dark background.
    Their font sizes are named here so the screens look alike.

Description:
    MENU_BACKGROUND is the fill colour of every menu screen.
    The font size constants are passed to the shared FontBook.
    SAND_GRAINS and SAND_COLOR tune the drifting sand on the title screen.
"""

from __future__ import annotations

MENU_BACKGROUND = (12, 9, 16)
TITLE_FONT = 96
HEADING_FONT = 64
OPTION_FONT = 40
SMALL_FONT = 24
SAND_GRAINS = 60
SAND_COLOR = (120, 95, 50)
DEFAULT_CLASS = "warrior"
SEED_RANGE = 1_000_000
