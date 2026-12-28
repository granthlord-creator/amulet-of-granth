"""
Classes or Structs:
    ThemeMember: Frozen monster or group of a theme and the first floor it may appear on.
    ThemeTemplate: Frozen description of what lives on a themed floor or in a themed area.

Purpose:
    This module describes places with one clear identity, such as a goblin market.
    The same theme can fill a whole floor or only a part of one.
    Its look comes from the biome with the same key.

Description:
    ThemeTemplate is a frozen slotted dataclass loaded from themes json.
    Floors are counted from the start of the branch, and members may name a monster or a group.
    Packs are the special groups of a full floor, and area lists the groups of a small part.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThemeMember:
    key: str
    weight: int = 1
    min_floor: int = 1


@dataclass(frozen=True, slots=True)
class ThemeTemplate:
    key: str
    branch: str
    floors: tuple[int, int]
    monsters: tuple[ThemeMember, ...]
    packs: tuple[ThemeMember, ...]
    area: tuple[ThemeMember, ...]

    def fits(self, branch: str, number: int) -> bool:
        """Whether the theme may appear on this floor of a branch, counted from one."""
        return self.branch == branch and self.floors[0] <= number <= self.floors[1]
