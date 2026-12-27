"""
Classes or Structs:
    None

Purpose:
    This package holds the hourglass look of the interface.
    Frames, hourglasses, clocks, icons and headings are painted here for every screen.
    Panels ask for finished art and never mix their own colours.

Description:
    Each painter draws one kind of art in code and remembers the result (Flyweight pattern).
    UiTheme bundles the painters so panels receive a single object through their constructor.
    All painting happens on the main thread.
"""

from __future__ import annotations

from aog.ui.theme.ui_theme import UiTheme

__all__ = ["UiTheme"]
