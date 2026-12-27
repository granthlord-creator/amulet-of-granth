"""
Classes or Structs:
    DistillAbility: Alchemist ability that turns two potions into a better one.

Purpose:
    This module makes every potion useful to an alchemist, even the bad ones.
    Two potions become one of Healing, or with Fine Distilling any that was drunk before.
    Harmful brews like Poison and Sloth are used up first.

Description:
    DistillAbility implements the BaseRecipeAbility Strategy over the player's InventoryComponent.
    Ingredients are chosen by a fixed priority, then by bag order, so replays match exactly.
    The new potion lands in the first ingredient's cell and its kind becomes known.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.abilities.base_recipe_ability import BaseRecipeAbility
from aog.systems.crafts.constants import HEALING, NEVER_BREWED
from aog.systems.item_stacks import ItemStacks
from aog.systems.stats_system import StatsSystem

FIRST_CHOICE = ("potion_poison", "potion_sloth")


class DistillAbility(BaseRecipeAbility):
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

    def note(self, player: Entity) -> str:
        if not self._stats.modifiers.of(player).has(mk.FINE_DISTILLING):
            return ""
        return "It can also make any potion you have already drunk."

    def recipes(self, world: World, player: Entity) -> tuple[str, ...]:
        assert player.craft is not None
        known: list[str] = []
        if self._stats.modifiers.of(player).has(mk.FINE_DISTILLING):
            known = sorted(set(player.craft.tasted) - NEVER_BREWED - {HEALING})
        return tuple(k for k in (HEALING, *known) if self._mix(player, k) is not None)

    def _ingredients(self, player: Entity, result: str) -> list[int]:
        """The cells of the two potions to use; one stack may give both."""
        assert player.inventory is not None
        cells = player.inventory.cells
        found = [
            i
            for i, key in enumerate(cells)
            if key is not None and self._content.item(key).kind == "potion"
            for _ in range(min(2, self._stacks.count(key)))
            if ItemKey.base_of(key) not in (HEALING, result)
        ]
        found.sort(key=lambda i: (ItemKey.base_of(cells[i]) not in FIRST_CHOICE, i))
        return found[:2]

    def _mix(self, player: Entity, result: str) -> list[str | None] | None:
        """The bag after distilling, or None when it can't be done."""
        assert player.inventory is not None
        cells = list(player.inventory.cells)
        used = self._ingredients(player, result)
        if len(used) < 2:
            return None
        for index in used:
            cells[index] = self._stacks.spend(cells[index])
        return cells if self._stacks.stow(cells, result) is None else None

    def unavailable(self, world: World, player: Entity) -> str | None:
        if len(self._ingredients(player, HEALING)) < 2:
            return "Need two potions that aren't Healing"
        return "Your bag is full" if not self.recipes(world, player) else None

    def make(self, world: World, player: Entity, result: str, events: list[BaseEvent]) -> int:
        mixed = self._mix(player, result)
        assert player.inventory is not None and mixed is not None
        player.inventory.cells[:] = mixed
        world.identification.learn(result)
        events.append(InventoryChangedEvent())
        world.log(f"You distill two brews into a {self._content.item(result).name}.")
        return self._stats.move_time(player) * 2
