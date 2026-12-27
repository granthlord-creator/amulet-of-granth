"""
Classes or Structs:
    SelfBuffSpec: Frozen description of an ability that gives the hero a temporary effect.

Purpose:
    This module describes simple abilities as data instead of code.
    Rampage, Poisoned Blade and Flowing Water only differ in name, text and recharge.
    The rules of the effects live where hits and moves are resolved.

Description:
    SelfBuffSpec is a frozen slotted dataclass that SelfBuffAbility reads.
    The buff field is a key of BUFFS, which also holds its duration.
    The message is written to the log when the ability is used.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class SelfBuffSpec:
    key: str
    display_name: str
    summary: str
    description: str
    buff: str
    message: str
    glyph: str
    icon_color: Color
    cooldown: int = 0
