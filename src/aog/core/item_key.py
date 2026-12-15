"""
Classes or Structs:
    ItemKey: Frozen dataclass that splits an item key into base item, enchant level and element.

Purpose:
    This module explains how enchanted items are stored as plain strings.
    A key such as war_axe+2~fire must survive saving, comparing and copying unchanged.
    It keeps the parsing rules in one place instead of string slicing all over the code.

Description:
    ItemKey parses a string with an optional plus suffix and an optional tilde element.
    The text property formats the parts back into the canonical string form.
    Game state stores only the string, and systems parse it when they need the parts.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ItemKey:
    """An item key: base template id, enchantment bonus and element."""

    base: str
    plus: int = 0
    element: str = ""

    @classmethod
    def parse(cls, text: str) -> ItemKey:
        rest, _, element = text.partition("~")
        base, _, plus = rest.partition("+")
        return cls(base, int(plus or 0), element)

    @staticmethod
    def base_of(text: str) -> str:
        return text.split("+", 1)[0].split("~", 1)[0]

    @property
    def text(self) -> str:
        plus = f"+{self.plus}" if self.plus else ""
        element = f"~{self.element}" if self.element else ""
        return f"{self.base}{plus}{element}"

    def with_plus(self, plus: int) -> ItemKey:
        return ItemKey(self.base, plus, self.element)

    def with_element(self, element: str) -> ItemKey:
        return ItemKey(self.base, self.plus, element)
