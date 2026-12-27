"""
Classes or Structs:
    CourtComponent: Remembers how far the Queen's funeral has gone.

Purpose:
    This module holds the state of the Queen's fight beside her other parts.
    It is plain data, so saves, clones and fingerprints treat it like any component.
    Ordinary monsters have none, just like they have no champion.

Description:
    CourtComponent is a slotted dataclass that the court systems read and change.
    Coffins maps the tile of every standing coffin to the blows it can still take.
    Paid counts the waves that already gave experience, and it survives leaving the hall.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Point


@dataclass(slots=True)
class CourtComponent:
    seated: bool = False
    coffins: dict[Point, int] = field(default_factory=dict)
    shielded: bool = False
    waves: int = 0
    paid: int = 0
    until_spawn: int = 0
    crawlers: list[int] = field(default_factory=list)
