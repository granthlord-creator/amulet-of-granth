"""
Classes or Structs:
    CoffinStruckEvent: A royal coffin was hit, and may have broken.

Purpose:
    This event tells the outside world about a blow against a royal coffin.
    Sound and dust can answer without the rules knowing them.
    A broken coffin deserves a bigger answer than a cracked one.

Description:
    CoffinStruckEvent is a frozen dataclass sent through the EventBus.
    The court rules create it, and the feedback classes listen.
    It carries plain values only, so it is safe to keep.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class CoffinStruckEvent(BaseEvent):
    x: int
    y: int
    broken: bool
