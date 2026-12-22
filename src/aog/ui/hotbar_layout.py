"""
Classes or Structs:
    HotbarSlot: Frozen dataclass with the id, key label and rectangle of one button.
    HotbarLayout: Places the powers and tools of the hotbar on one or two rows.

Purpose:
    This module finds room for every hotbar button between the two lower panels.
    A new hero has a handful of powers, but a spell caster can have twelve.
    A second row opens only when one row is full, so the map stays visible.

Description:
    HotbarLayout is pure geometry: it turns power keys into HotbarSlot values.
    Powers fill the upper row first, and the time tools always end the lower row.
    The first ten powers get number keys, and later ones are reached with the mouse.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.constants import (
    HOTBAR_GAP,
    HOTBAR_MARGIN,
    HOTBAR_PER_ROW,
    HOTBAR_ROW_STEP,
    HOTBAR_SIZE,
    HOTBAR_TOOLS,
)

NUMBER_KEYS = 10


@dataclass(frozen=True, slots=True)
class HotbarSlot:
    slot_id: str
    key: str
    rect: pygame.Rect


class HotbarLayout:
    @classmethod
    def slots(cls, powers: tuple[str, ...]) -> tuple[HotbarSlot, ...]:
        entries = [
            (key, str((i + 1) % NUMBER_KEYS) if i < NUMBER_KEYS else "")
            for i, key in enumerate(powers)
        ]
        bottom = SCREEN_HEIGHT - HOTBAR_MARGIN - HOTBAR_SIZE
        if len(entries) + len(HOTBAR_TOOLS) <= HOTBAR_PER_ROW:
            return cls._row(entries + list(HOTBAR_TOOLS), bottom)
        upper, lower = entries[:HOTBAR_PER_ROW], entries[HOTBAR_PER_ROW:]
        return cls._row(upper, bottom - HOTBAR_ROW_STEP) + cls._row(
            lower + list(HOTBAR_TOOLS), bottom
        )

    @staticmethod
    def _row(entries: list[tuple[str, str]], top: int) -> tuple[HotbarSlot, ...]:
        step = HOTBAR_SIZE + HOTBAR_GAP
        left = SCREEN_WIDTH // 2 - (len(entries) * step - HOTBAR_GAP) // 2
        return tuple(
            HotbarSlot(slot_id, key, pygame.Rect(left + i * step, top, HOTBAR_SIZE, HOTBAR_SIZE))
            for i, (slot_id, key) in enumerate(entries)
        )
