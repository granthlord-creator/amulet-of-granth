"""
Classes or Structs:
    None (package marker for skeletons that rise again).

Purpose:
    This package holds the rules of monsters that fall apart instead of dying.
    Their bones have to be hit before they stand up again.
    Keeping it apart lets the undead of later branches reuse it.

Description:
    The constants module holds the keys and the delay.
    BoneRules turns a monster into bones and back, and RiseZoneEffect counts the turns.
    DeathSystem asks BoneRules before it lets a monster die.
"""

from __future__ import annotations
