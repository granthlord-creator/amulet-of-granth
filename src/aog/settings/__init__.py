"""
Classes or Structs:
    None

Purpose:
    This package holds everything the player can adjust to their own taste.
    Settings belong to the player and not to a run, so they survive death and new games.
    Nothing here changes the rules of the game or its random numbers.

Description:
    GameSettings is the plain data and SettingsStore tells listeners about changes (Observer).
    SettingsRepository reads and writes the file, and SaveSettingsJob does so on a worker.
    The settings screen in the ui package edits the values.
"""

from __future__ import annotations

from aog.settings.animation_speed import AnimationSpeed
from aog.settings.game_settings import GameSettings
from aog.settings.settings_store import SettingsStore

__all__ = ["AnimationSpeed", "GameSettings", "SettingsStore"]
