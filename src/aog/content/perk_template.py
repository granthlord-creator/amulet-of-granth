"""
Classes or Structs:
    PerkTemplate: Frozen description of one perk or demonic mutation.

Purpose:
    This module describes the bonuses a player can pick every few levels.
    Perks can be open to everyone, to one race or class, or to one exact race and class pair.
    Mutations reuse the same shape so the Ashborn gain them through the same code.

Description:
    PerkTemplate is a frozen slotted dataclass loaded from perks json.
    The allowed_for method checks the tags and the requires list against a race and class.
    Stats are added to the character once, while mods join the summed modifier table.
"""

from __future__ import annotations

from dataclasses import dataclass

ANY_TAG = "any"


@dataclass(frozen=True, slots=True)
class PerkTemplate:
    key: str
    name: str
    desc: str
    tags: tuple[str, ...]
    requires: tuple[str, ...]
    stats: dict[str, int]
    mods: dict[str, int]
    mutation: bool = False

    @property
    def is_combo(self) -> bool:
        return bool(self.requires)

    def allowed_for(self, race_key: str, class_key: str) -> bool:
        owned = {race_key, class_key}
        if self.requires:
            return all(tag in owned for tag in self.requires)
        return ANY_TAG in self.tags or any(tag in owned for tag in self.tags)
