"""
Classes or Structs:
    None

Purpose:
    This package draws the settings screen and reads its clicks and keys.
    The title and the pause menu open the same screen.
    Only the pause menu shows the auto-pickup rules, because they belong to playing.

Description:
    SettingsScreen switches between SettingsPage and KeysPage (State pattern).
    SettingRows builds the rows, and every row knows how to show and change its own value.
    Changes go through the SettingsStore, which tells the rest of the game.
"""

from __future__ import annotations

from aog.ui.settings.settings_screen import SettingsScreen

__all__ = ["SettingsScreen"]
