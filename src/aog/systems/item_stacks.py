"""
Classes or Structs:
    ItemStacks: Reads, spends and merges stacks of ammunition, scrolls and potions.

Purpose:
    This module knows how many arrows or potions one bag slot really holds.
    Without it every command would have to parse and rebuild the count suffix itself.
    Pickup, shooting, drinking, dropping and the inventory screen all share these rules.

Description:
    ItemStacks is a small Service over the ContentRegistry and the ItemKey count suffix.
    A key without a suffix holds one scroll or potion, or the item's full stack of ammunition.
    Merging adds the counts up to MAX_STACK and returns any remainder.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey

MAX_STACK = 99
SINGLES = frozenset({"scroll", "potion"})
Cells = list[str | None]


class ItemStacks:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def is_ammo(self, key: str | None) -> bool:
        return key is not None and self._content.item(key).is_ammo

    def is_stackable(self, key: str | None) -> bool:
        if key is None:
            return False
        item = self._content.item(key)
        return item.is_ammo or item.kind in SINGLES

    def count(self, key: str | None) -> int:
        """How many shots, scrolls or potions a key holds; everything else counts as one."""
        if key is None:
            return 0
        if not self.is_stackable(key):
            return 1
        return ItemKey.parse(key).count or max(1, self._content.item(key).stack)

    def label(self, key: str) -> str:
        """The number to show on an icon; a lone scroll or potion needs none."""
        count = self.count(key)
        return str(count) if self.is_ammo(key) or count > 1 else ""

    def with_count(self, key: str, count: int) -> str | None:
        """The same item with a new count, or None when the stack is used up."""
        if count <= 0:
            return None
        parsed = ItemKey.parse(key)
        default = max(1, self._content.item(key).stack)
        return parsed.with_count(0 if count == default else count).text

    def spend(self, key: str, shots: int = 1) -> str | None:
        return self.with_count(key, self.count(key) - shots)

    def split(self, key: str) -> tuple[str, str | None]:
        """One scroll or potion and the rest of its stack; anything else comes whole."""
        if self.is_ammo(key) or not self.is_stackable(key):
            return key, None
        return ItemKey.parse(key).kind_text, self.spend(key)

    def same_kind(self, a: str | None, b: str | None) -> bool:
        if a is None or b is None or not (self.is_stackable(a) and self.is_stackable(b)):
            return False
        return ItemKey.parse(a).kind_text == ItemKey.parse(b).kind_text

    def merge(self, into: str, other: str) -> tuple[str, str | None]:
        """Pour other into into; returns the grown stack and whatever did not fit."""
        total = self.count(into) + self.count(other)
        kept = min(MAX_STACK, total)
        merged = self.with_count(into, kept)
        assert merged is not None
        return merged, self.with_count(other, total - kept)

    def stow(self, cells: Cells, key: str) -> str | None:
        """Fill matching stacks first and then a free cell; returns what is left over."""
        left: str | None = key
        for index, cell in enumerate(cells):
            if left is not None and cell is not None and self.same_kind(cell, left):
                cells[index], left = self.merge(cell, left)
        if left is not None and None in cells:
            cells[cells.index(None)] = left
            return None
        return left
