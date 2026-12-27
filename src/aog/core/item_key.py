"""
Classes or Structs:
    ItemKey: Frozen dataclass that splits an item key into base item, enchant, element and count.

Purpose:
    This module explains how enchanted items and ammunition stacks are stored as plain strings.
    A key such as war_axe+2~fire or fire_arrows*17 must survive saving, comparing and copying.
    It keeps the parsing rules in one place instead of string slicing all over the code.

Description:
    ItemKey parses a string with an optional plus suffix, tilde element and star count, in order.
    A count of zero means the item's default stack, so a bare ammunition key is a full quiver.
    Game state stores only the string, and systems parse it when they need the parts.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ItemKey:
    """An item key: base template id, enchantment bonus, element and stack count."""

    base: str
    plus: int = 0
    element: str = ""
    count: int = 0

    @classmethod
    def parse(cls, text: str) -> ItemKey:
        rest, _, count = text.partition("*")
        rest, _, element = rest.partition("~")
        base, _, plus = rest.partition("+")
        return cls(base, int(plus or 0), element, int(count or 0))

    @staticmethod
    def base_of(text: str) -> str:
        return text.split("*", 1)[0].split("+", 1)[0].split("~", 1)[0]

    @property
    def text(self) -> str:
        plus = f"+{self.plus}" if self.plus else ""
        element = f"~{self.element}" if self.element else ""
        count = f"*{self.count}" if self.count else ""
        return f"{self.base}{plus}{element}{count}"

    @property
    def kind_text(self) -> str:
        """The key without its stack count, so two stacks of the same ammunition compare equal."""
        return self.with_count(0).text

    def with_plus(self, plus: int) -> ItemKey:
        return ItemKey(self.base, plus, self.element, self.count)

    def with_element(self, element: str) -> ItemKey:
        return ItemKey(self.base, self.plus, element, self.count)

    def with_count(self, count: int) -> ItemKey:
        return ItemKey(self.base, self.plus, self.element, max(0, count))
