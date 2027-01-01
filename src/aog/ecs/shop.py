"""
Classes or Structs:
    Shop: What one merchant still has on the shelf.

Purpose:
    This module keeps the stock of a shop as part of the world.
    The stock never changes by itself, so a player can come back for something later.
    An empty place stays empty, and the other goods keep their numbers.

Description:
    Shop is a frozen dataclass that holds a kind and the keys of its goods.
    Selling makes a new Shop, so copies of the world can share the old one.
    It is saved with the world like any other data class.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

SOLD = ""


@dataclass(frozen=True, slots=True)
class Shop:
    kind: str
    goods: tuple[str, ...]

    def __deepcopy__(self, memo: dict[int, Any]) -> Shop:
        return self

    def good(self, index: int) -> str:
        """The key on this place of the shelf, or an empty text when nothing is there."""
        return self.goods[index] if 0 <= index < len(self.goods) else SOLD

    def without(self, index: int) -> Shop:
        return Shop(self.kind, (*self.goods[:index], SOLD, *self.goods[index + 1 :]))
