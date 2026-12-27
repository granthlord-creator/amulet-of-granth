"""
Classes or Structs:
    None

Purpose:
    This package draws the spellbook screen where known spells are listed by school.
    The player reads each spell's costs and effects and chooses which ones sit on the hotbar.
    The screen only draws and hit-tests, while a play mode turns clicks into commands.

Description:
    SpellbookLayout places headers and spell rows in columns, and SpellbookView draws them.
    SpellbookRow is the frozen record of one placed row shared by both.
    Everything here runs on the main thread like every widget.
"""

from __future__ import annotations

from aog.ui.spellbook.spellbook_layout import SpellbookLayout, SpellbookRow
from aog.ui.spellbook.spellbook_view import SpellbookView

__all__ = ["SpellbookLayout", "SpellbookRow", "SpellbookView"]
