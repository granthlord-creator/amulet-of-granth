"""
Classes or Structs:
    BagSorter: Works out a tidy order for the items in the bag.

Purpose:
    This module groups gear, potions, scrolls and tomes so things are easy to find.
    Unknown items are placed by the name the player sees, so sorting never gives a secret away.
    Loose stacks of the same ammunition are poured together on the way.

Description:
    BagSorter is a stateless system that returns a new list of cells and changes nothing itself.
    It asks ItemNamingSystem for the visible names and AmmoStacks for merging.
    The order depends only on the bag's contents, so replays and rewinds stay exact.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.ecs.base_system import BaseSystem
from aog.ecs.world import World
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.ranged.ammo_stacks import AmmoStacks

KIND_ORDER = (
    "weapon",
    "ammo",
    "offhand",
    "helmet",
    "armor",
    "gloves",
    "boots",
    "cape",
    "belt",
    "amulet",
    "ring",
    "potion",
    "scroll",
    "tome",
)


class BagSorter(BaseSystem):
    def __init__(self, content: ContentRegistry, naming: ItemNamingSystem) -> None:
        super().__init__(content)
        self._naming = naming
        self._stacks = AmmoStacks(content)

    def sorted_cells(self, world: World) -> list[str | None]:
        """The same items in a tidy order, followed by the empty cells."""
        cells = world.player.inventory.cells
        keys = self._merged([key for key in cells if key is not None])
        keys.sort(key=lambda key: self._rank(world, key))
        return [*keys, *[None] * (len(cells) - len(keys))]

    def _rank(self, world: World, key: str) -> tuple[int, bool, str, int, str]:
        kind = self._content.item(key).kind
        order = KIND_ORDER.index(kind) if kind in KIND_ORDER else len(KIND_ORDER)
        unknown = not self._naming.is_known(world, key)
        # The hidden key must not break ties between unknown items.
        tie = "" if unknown else key
        return order, unknown, self._naming.name(world, key), -self._stacks.count(key), tie

    def _merged(self, keys: list[str]) -> list[str]:
        merged: list[str] = []
        for key in keys:
            rest: str | None = key
            for i, other in enumerate(merged):
                if self._stacks.same_kind(other, rest):
                    merged[i], rest = self._stacks.merge(other, rest)
                    if rest is None:
                        break
            if rest is not None:
                merged.append(rest)
        return merged
