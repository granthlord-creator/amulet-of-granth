"""
Classes or Structs:
    None

Purpose:
    This package holds the interface drawn on top of the world.
    It covers the HUD, hotbar, tooltips, message log, overlays and the inventory screen.
    Panels only read game state, and player choices go back out as commands.

Description:
    Each panel is a small class drawing one part of the screen with the shared TextRenderer.
    HudState is a frozen per-frame snapshot that panels read instead of the whole game session.
    The inventory sub-package holds the character sheet and bag with drag and drop.
"""

from __future__ import annotations

from aog.ui.hud_state import HudState
from aog.ui.item_describer import ItemDescriber
from aog.ui.tooltip import Tooltip

__all__ = ["HudState", "ItemDescriber", "Tooltip"]
