"""
Classes or Structs:
    BagPrompt: A question the bag asks when a command needs an item.

Purpose:
    This module lets a command such as Drink go straight to the right items.
    The player presses the command and then the letter of the item.
    Everything that does not fit the question is greyed out.

Description:
    BagPrompt is an Enum with the question and the refusal for an empty answer.
    The accepts method decides by the kind of an item.
    InventoryKeyboard keeps the open question and carries out the answer.
"""

from __future__ import annotations

from enum import Enum

from aog.content.item_template import ItemTemplate


class BagPrompt(Enum):
    DRINK = ("Drink which potion?", "You have no potions")
    READ = ("Read which scroll or tome?", "You have nothing to read")
    WEAR = ("Wear or wield what?", "You have nothing to wear")
    DROP = ("Drop what?", "Your bag is empty")

    @property
    def question(self) -> str:
        return self.value[0]

    @property
    def refusal(self) -> str:
        return self.value[1]

    def accepts(self, item: ItemTemplate) -> bool:
        if self is BagPrompt.DRINK:
            return item.kind == "potion"
        if self is BagPrompt.READ:
            return item.kind in ("scroll", "tome")
        return self is BagPrompt.DROP or not item.consumable
