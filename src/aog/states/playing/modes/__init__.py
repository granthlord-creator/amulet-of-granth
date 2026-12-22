"""
Classes or Structs:
    None

Purpose:
    This package holds the input modes of the playing screen.
    The same key or click means different things in the field, the bag or while aiming a blink.
    Each mode handles input in its own small class.

Description:
    BasePlayMode is the abstract State, and FieldMode, InventoryMode and BlinkMode are concrete
    States.
    The playing state picks the mode from the PlayerController's flags before each event.
    Modes return a PlayOutcome when the screen should end, otherwise None.
"""

from __future__ import annotations

from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.modes.blink_mode import BlinkMode
from aog.states.playing.modes.field_mode import FieldMode
from aog.states.playing.modes.help_mode import HelpMode
from aog.states.playing.modes.inventory_mode import InventoryMode
from aog.states.playing.modes.pause_mode import PauseMode

__all__ = ["BasePlayMode", "BlinkMode", "FieldMode", "HelpMode", "InventoryMode", "PauseMode"]
