"""
Classes or Structs:
    MonsterComponent: Marks an entity as a monster and names its template.

Purpose:
    This module tags monsters and points them at their shared stat block.
    The template holds speed, swing time, poison and bleed for every monster of that kind.
    Storing only the key keeps monsters cheap to copy for rewind.

Description:
    MonsterComponent is a mutable slotted dataclass holding the monster kind key.
    Systems look up the MonsterTemplate in the ContentRegistry by this key.
    An entity without this component is the player.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class MonsterComponent:
    kind: str
