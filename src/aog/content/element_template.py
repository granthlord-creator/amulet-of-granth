"""
Classes or Structs:
    ElementTemplate: Frozen description of a weapon element such as Fire or Frost.

Purpose:
    This module names the four elements a weapon can carry.
    Tooltips, glows and combat procs all need the same name, colour and rule text.
    Keeping elements as data lets a new element be added in one JSON file.

Description:
    ElementTemplate is a frozen slotted dataclass loaded from elements json.
    The combat system decides what each element does by its key.
    The colour is used for weapon glows and proc particles.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class ElementTemplate:
    key: str
    name: str
    adjective: str
    color: Color
    description: str
