"""
Classes or Structs:
    StatusChip: Frozen words, icon and colour of one effect on the hero.

Purpose:
    This module describes one small plate of the effects list.
    General effects and class powers fill the same shape, so they look alike.
    It draws nothing, which keeps it easy to test.

Description:
    StatusChip is a frozen slotted dataclass made fresh for every frame.
    StatusChips draws it, and CraftChips makes some of them.
    Zero turns means that the effect waits for something instead of running out.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class StatusChip:
    icon: str
    label: str
    turns: int
    color: Color
    about: str = ""
