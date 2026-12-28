"""
Classes or Structs:
    None

Purpose:
    This package lets the keyboard reach everything on a window.
    Letters choose an entry at once, and the arrows walk from entry to entry.
    Windows with lists or grids can share it instead of inventing their own keys.

Description:
    PanelPointer stands in for the mouse, so tooltips and highlights work without extra code.
    RectWalker finds the next entry in a direction, and LetterLabels names the entries.
    None of them knows what the entries mean.
"""

from __future__ import annotations

from aog.ui.keyboard.letter_labels import LetterLabels
from aog.ui.keyboard.panel_pointer import PanelPointer
from aog.ui.keyboard.rect_walker import RectWalker

__all__ = ["LetterLabels", "PanelPointer", "RectWalker"]
