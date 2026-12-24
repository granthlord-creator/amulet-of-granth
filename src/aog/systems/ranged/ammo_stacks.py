"""
Classes or Structs:
    AmmoStacks: Reads, spends and merges stacks of arrows and bolts stored as item keys.

Purpose:
    This module keeps ammunition finite without adding a new component to the player.
    A stack's size lives in its item key, so saves, rewinds and fingerprints cover it for free.
    Every place that shoots, picks up or equips ammunition uses the same counting rules.

Description:
    AmmoStacks is a small Service over the ContentRegistry and the ItemKey count suffix.
    A key without a count means the template's default stack, so loot and debug grants stay simple.
    Merging two keys of the same kind adds their counts up to MAX_STACK and returns any remainder.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey

MAX_STACK = 99


class AmmoStacks:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def is_ammo(self, key: str | None) -> bool:
        return key is not None and self._content.item(key).is_ammo

    def count(self, key: str | None) -> int:
        """How many shots a key holds; gear and consumables count as one."""
        if key is None:
            return 0
        item = self._content.item(key)
        if not item.is_ammo:
            return 1
        return ItemKey.parse(key).count or max(1, item.stack)

    def with_count(self, key: str, count: int) -> str | None:
        """The same ammunition with a new count, or None when the stack is used up."""
        if count <= 0:
            return None
        parsed = ItemKey.parse(key)
        default = max(1, self._content.item(key).stack)
        return parsed.with_count(0 if count == default else count).text

    def spend(self, key: str, shots: int = 1) -> str | None:
        return self.with_count(key, self.count(key) - shots)

    def same_kind(self, a: str | None, b: str | None) -> bool:
        if a is None or b is None or not (self.is_ammo(a) and self.is_ammo(b)):
            return False
        return ItemKey.parse(a).kind_text == ItemKey.parse(b).kind_text

    def merge(self, into: str, other: str) -> tuple[str, str | None]:
        """Pour other into into; returns the grown stack and whatever did not fit."""
        total = self.count(into) + self.count(other)
        kept = min(MAX_STACK, total)
        merged = self.with_count(into, kept)
        assert merged is not None
        return merged, self.with_count(other, total - kept)
