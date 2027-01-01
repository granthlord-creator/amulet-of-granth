"""
Classes or Structs:
    InputAction: Every action a key press can ask for while playing.

Purpose:
    This module names player intentions independently of the keys that trigger them.
    The playing state reacts to actions, not to key codes.
    Rebinding a key therefore never touches game logic.

Description:
    InputAction is an Enum with one member per action.
    KeyMapper produces them from pygame key events.
    Movement carries its direction separately in MappedKey.
"""

from __future__ import annotations

from enum import Enum, auto


class InputAction(Enum):
    NONE = auto()
    QUIT = auto()
    HELP = auto()
    SAVE = auto()
    CONFIRM = auto()
    RESTART = auto()
    OPEN_BAG = auto()
    OPEN_SPELLBOOK = auto()
    OPEN_MAP = auto()
    OPEN_TRAVEL = auto()
    STAIRS = auto()
    REWIND = auto()
    PEEK = auto()
    LABELS = auto()
    ABILITY = auto()
    PICK_UP = auto()
    EXPLORE = auto()
    AUTO_ATTACK = auto()
    WAIT = auto()
    REST = auto()
    MOVE = auto()
    WEAPON = auto()
    LOOK = auto()
    DRINK = auto()
    READ = auto()
    WEAR = auto()
    DROP = auto()
