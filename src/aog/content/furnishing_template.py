"""
Classes or Structs:
    FurnishingGroup: Frozen small arrangement, such as a table with two chairs.
    FurnishingTemplate: Frozen list of the everyday things that stand in one biome.

Purpose:
    This module says how a place shows that somebody lives or works there.
    Bedrolls and campfires belong to the Dungeon, and urns and shrouds to the Crypts.
    Every biome has its own list, so nothing turns up where it makes no sense.

Description:
    FurnishingTemplate is a frozen slotted dataclass loaded from furnishings json.
    Groups are small text pictures whose first row stands against a wall, some only deeper down.
    Loose is a string of single things, and a letter that is repeated comes up more often.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FurnishingGroup:
    rows: tuple[str, ...]
    min_floor: int = 1


@dataclass(frozen=True, slots=True)
class FurnishingTemplate:
    groups: tuple[FurnishingGroup, ...]
    loose: str
    group_count: tuple[int, int]
    loose_count: tuple[int, int]
