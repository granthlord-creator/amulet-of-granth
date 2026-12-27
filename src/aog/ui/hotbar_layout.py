"""
Classes or Structs:
    HotbarSlot: Frozen dataclass with the id, key and rectangle of one button.
    HotbarLayout: Places the powers in the middle and the tools beside the upper panels.

Purpose:
    This module finds room for every hotbar button between the two lower panels.
    Abilities and spells have a row each, so a new power never moves an old one.
    The time tools stand under the clock and the books under the small map.

Description:
    HotbarLayout is pure geometry: it turns HotbarPowers into HotbarSlot values.
    The row on the plain number keys is the lower one, close to the player's panels.
    The upper row uses Shift and opens only when there is something to put in it.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.rendering.constants import SCREEN_HEIGHT
from aog.ui.constants import (
    BOOK_TOOLS,
    CLOCK_PLATE,
    HOTBAR_CENTER,
    HOTBAR_GAP,
    HOTBAR_MARGIN,
    HOTBAR_ROW_STEP,
    HOTBAR_SIZE,
    MINIMAP_PLATE,
    TIME_TOOLS,
    TOOL_DROP,
    TOOL_GAP,
    TOOL_SIZE,
)
from aog.ui.hotbar_powers import HotbarPowers


@dataclass(frozen=True, slots=True)
class HotbarSlot:
    slot_id: str
    key: str
    rect: pygame.Rect
    shifted: bool = False
    tool: bool = False


class HotbarLayout:
    @classmethod
    def slots(cls, powers: HotbarPowers) -> tuple[HotbarSlot, ...]:
        """The powers row by row from the top, then the tools."""
        bottom = SCREEN_HEIGHT - HOTBAR_MARGIN - HOTBAR_SIZE
        return (
            *cls._row(powers.back, bottom - HOTBAR_ROW_STEP, shifted=True),
            *cls._row(powers.front, bottom, shifted=False),
            *cls._tools(TIME_TOOLS, CLOCK_PLATE),
            *cls._tools(BOOK_TOOLS, MINIMAP_PLATE),
        )

    @staticmethod
    def _row(keys: tuple[str, ...], top: int, shifted: bool) -> tuple[HotbarSlot, ...]:
        step = HOTBAR_SIZE + HOTBAR_GAP
        left = HOTBAR_CENTER - (len(keys) * step - HOTBAR_GAP) // 2
        return tuple(
            HotbarSlot(
                key,
                f"slot_{i + 1}",
                pygame.Rect(left + i * step, top, HOTBAR_SIZE, HOTBAR_SIZE),
                shifted,
            )
            for i, key in enumerate(keys)
        )

    @staticmethod
    def _tools(tools: tuple[tuple[str, str], ...], plate: pygame.Rect) -> tuple[HotbarSlot, ...]:
        """A row of small buttons under one of the upper panels."""
        step, top = TOOL_SIZE + TOOL_GAP, plate.bottom + TOOL_DROP
        return tuple(
            HotbarSlot(
                slot_id, key, pygame.Rect(plate.x + 4 + i * step, top, TOOL_SIZE, TOOL_SIZE),
                tool=True,
            )
            for i, (slot_id, key) in enumerate(tools)
        )
