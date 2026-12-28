"""
Classes or Structs:
    TargetRequest: Which aimed action the player is currently choosing a target for.

Purpose:
    This module remembers that the player is aiming a spell or a shot with the mouse.
    The targeting input mode and overlay both read it to know what to preview and confirm.
    It replaces ad-hoc flags with one small value.

Description:
    TargetRequest is a frozen slotted dataclass with a kind, a key and a label.
    The kind is spell or fire, and the key names the spell or the fire slot.
    PlayerController creates it on demand and clears it when the aim is confirmed or cancelled.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point

SPELL_TARGET = "spell"
FIRE_TARGET = "fire"
ABILITY_TARGET = "ability"
STRIKE_TARGET = "strike"
ECHO_TARGET = "echo"


@dataclass(frozen=True, slots=True)
class TargetRequest:
    kind: str
    key: str
    label: str
    bag_index: int | None = None
    source: Point | None = None
    hint: str = ""
