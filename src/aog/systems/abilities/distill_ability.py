"""
Classes or Structs:
    DistillAbility: Alchemist ability that turns two lesser potions into a Potion of Healing.

Purpose:
    This module makes every potion useful to an alchemist, even the bad ones.
    Two potions that are not healing become one healing potion.
    Harmful brews like Poison and Sloth are used up first.

Description:
    DistillAbility implements the BaseAbility Strategy over the player's InventoryComponent.
    Ingredients are chosen by a fixed priority, then by bag order, so replays match exactly.
    The new potion lands in the first ingredient's cell and its kind becomes known.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.item_stacks import ItemStacks
from aog.systems.stats_system import StatsSystem

RESULT = "potion_healing"
FIRST_CHOICE = ("potion_poison", "potion_sloth")


class DistillAbility(BaseAbility):
    key = "distill"
    display_name = "Distill"
    summary = "Turn two potions into one of Healing."
    cooldown = 5
    description = "Distill: turn two other potions into a Potion of Healing"
    glyph = "DI"
    icon_color = (230, 90, 120)

    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        self._content = content
        self._stats = stats
        self._stacks = ItemStacks(content)

    def _ingredients(self, player: Entity) -> list[int]:
        """The cells of the two potions to use; one stack may give both."""
        assert player.inventory is not None
        cells = player.inventory.cells
        found = [
            i
            for i, key in enumerate(cells)
            if key is not None and self._content.item(key).kind == "potion"
            for _ in range(min(2, self._stacks.count(key)))
            if ItemKey.base_of(key) != RESULT
        ]
        found.sort(key=lambda i: (ItemKey.base_of(cells[i]) not in FIRST_CHOICE, i))
        return found[:2]

    def _mix(self, player: Entity) -> list[str | None] | None:
        """The bag after distilling, or None when the new potion has no room."""
        assert player.inventory is not None
        cells = list(player.inventory.cells)
        for index in self._ingredients(player):
            cells[index] = self._stacks.spend(cells[index])
        return cells if self._stacks.stow(cells, RESULT) is None else None

    def unavailable(self, world: World, player: Entity) -> str | None:
        if len(self._ingredients(player)) < 2:
            return "Need two potions that aren't Healing"
        return "Your bag is full" if self._mix(player) is None else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        mixed = self._mix(player)
        assert player.inventory is not None and mixed is not None
        player.inventory.cells[:] = mixed
        world.identification.learn(RESULT)
        events.append(InventoryChangedEvent())
        world.log("You distill two brews into a Potion of Healing.")
        return self._stats.move_time(player) * 2
