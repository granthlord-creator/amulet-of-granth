"""
Classes or Structs:
    FaithComponent: The god a hero follows and how things stand between them.

Purpose:
    This module stores everything a god knows about its follower.
    It lives on the hero, so rewinding a deed also takes back what the god thought of it.
    The fight that is going on is remembered here too, because some gods judge whole fights.

Description:
    FaithComponent is a mutable slotted dataclass, and an empty god key means no faith.
    The tally counts deeds for each floor and tier, which is what limits Favour.
    Foes are entity ids of the current floor, and duel is the id of the chosen opponent.
"""

from __future__ import annotations

from dataclasses import dataclass, field

NOBODY = -1


@dataclass(slots=True)
class FaithComponent:
    god: str = ""
    favour: int = 0
    tally: dict[str, int] = field(default_factory=dict)
    foes: set[int] = field(default_factory=set)
    foe_turn: int = 0
    duel: int = NOBODY
