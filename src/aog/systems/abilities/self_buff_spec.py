"""
Classes or Structs:
    SelfBuffSpec: Frozen description of an ability that grants the player a timed buff.

Purpose:
    This module describes buff abilities such as Rage, Mist Form and Statue Form as data.
    They differ only in name, buff, duration, cooldown, cleansing and time taken.
    Describing them as data avoids a near-identical class for each one.

Description:
    SelfBuffSpec is a frozen slotted dataclass consumed by SelfBuffAbility.
    A turns value of zero means the buff's own default length from the BUFFS table.
    Time_turns is how many normal moves the ability takes, so Statue Form can lock you in place.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class SelfBuffSpec:
    key: str
    display_name: str
    description: str
    buff: str
    message: str
    glyph: str
    icon_color: Color
    cooldown: int = 0
    per_floor: int = 0
    turns: int = 0
    time_turns: int = 1
    cleanse: bool = False
    channelled: bool = False
