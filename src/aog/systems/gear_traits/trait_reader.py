"""
Classes or Structs:
    TraitReader: Tells which trait an item carries.

Purpose:
    This module answers one question about any item key.
    Elements live in another part of the key than all other traits.
    Nobody else should have to know that difference.

Description:
    TraitReader is a stateless helper around the ContentRegistry.
    An element is translated into the trait that grants it, such as fire into Fiery.
    Plain, Magic and Legendary items have no trait and give an empty text.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, TrinketKey


class TraitReader:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._elements = {
            trait.element: trait.key
            for trait in content.ranks.catalog.traits.values()
            if trait.element
        }

    def of(self, key: str) -> str:
        parsed = ItemKey.parse(key)
        if parsed.element:
            return self._elements.get(parsed.element, "")
        if self._content.item(key).rank != AWAKENED:
            return ""
        return TrinketKey.parse(parsed.base).word
