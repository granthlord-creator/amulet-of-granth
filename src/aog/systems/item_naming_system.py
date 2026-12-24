"""
Classes or Structs:
    ItemNamingSystem: Names items as this run shows them, hiding unidentified consumables.

Purpose:
    This module decides what the player reads when looking at an item.
    Unknown scrolls show a random label and unknown potions a colour, while tomes are always known.
    Enchanted gear shows its bonus and element in the name.

Description:
    ItemNamingSystem reads the world's IdentificationBook and the content templates.
    Scroll labels are built from syllables with a private random stream seeded by the look index.
    The look method returns the kind and appearance index that the icon painter needs.
"""

from __future__ import annotations

import random

from aog.core.item_key import ItemKey
from aog.ecs.base_system import BaseSystem
from aog.ecs.world import World

TOME = "tome"


class ItemNamingSystem(BaseSystem):
    def is_known(self, world: World, key: str) -> bool:
        item = self._content.item(key)
        return not item.consumable or item.kind == TOME or world.identification.knows(item.key)

    def name(self, world: World, key: str) -> str:
        item = self._content.item(key)
        if item.consumable:
            if item.kind == TOME or world.identification.knows(item.key):
                return item.name
            look = world.identification.appearance[item.key]
            if item.kind == "potion":
                return f"{self._content.appearances.potion_looks[look].name} Potion"
            return f'Scroll labelled "{self.scroll_label(look)}"'
        parsed = ItemKey.parse(key)
        name = item.name + (f" +{parsed.plus}" if parsed.plus else "")
        if parsed.element:
            name = f"{self._content.elements[parsed.element].adjective} {name}"
        return name

    def look(self, world: World, key: str) -> tuple[str, int]:
        item = self._content.item(key)
        return item.kind, world.identification.appearance[item.key]

    def scroll_label(self, look: int) -> str:
        rng = random.Random(look)
        syllables = self._content.appearances.scroll_syllables
        words = (
            "".join(rng.choice(syllables) for _ in range(rng.randint(1, 2))).upper()
            for _ in range(2)
        )
        return " ".join(words)
