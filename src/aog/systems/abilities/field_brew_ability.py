"""
Classes or Structs:
    FieldBrewAbility: Brews one of three random potions, once per floor.

Purpose:
    This module makes sure that an Alchemist never runs out of potions for long.
    Three random potions are on offer, so the choice depends on the plan and on luck.
    Potions of Fortitude can't be brewed, because their bonus never ends.

Description:
    FieldBrewAbility draws the three potions from the seed of the run and the floor.
    Looking at them, rewinding or coming back later therefore never changes them.
    The floor counters remember the use, and only a new floor clears them.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.systems.abilities.base_recipe_ability import BaseRecipeAbility
from aog.systems.crafts.constants import FIELD_BREW, FIELD_BREW_CHOICES, NEVER_BREWED
from aog.systems.item_stacks import ItemStacks
from aog.systems.stats_system import StatsSystem


class FieldBrewAbility(BaseRecipeAbility):
    key = FIELD_BREW
    display_name = "Field Brew"
    summary = "Brew 1 of 3 potions, once per floor."
    once_per_floor = True
    description = (
        "Field Brew: brew one of three random potions. "
        "Once per floor, and only a new floor brings it back"
    )
    glyph = "FB"
    icon_color = (110, 210, 120)

    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        self._content = content
        self._stats = stats
        self._stacks = ItemStacks(content)

    def recipes(self, world: World, player: Entity) -> tuple[str, ...]:
        kinds = sorted(k for k, item in self._content.items.items() if item.kind == "potion")
        dice = random.Random(f"{FIELD_BREW}:{world.seed}:{world.floor}")
        drawn = dice.sample([k for k in kinds if k not in NEVER_BREWED], FIELD_BREW_CHOICES)
        assert player.inventory is not None
        cells = player.inventory.cells
        return tuple(k for k in drawn if self._stacks.stow(list(cells), k) is None)

    def unavailable(self, world: World, player: Entity) -> str | None:
        if world.floor_counters.get(FIELD_BREW):
            return "Already used on this floor"
        return None if self.recipes(world, player) else "Your bag is full"

    def make(self, world: World, player: Entity, result: str, events: list[BaseEvent]) -> int:
        assert player.inventory is not None
        self._stacks.stow(player.inventory.cells, result)
        world.floor_counters[FIELD_BREW] = 1
        world.identification.learn(result)
        events.append(InventoryChangedEvent())
        world.log(f"You brew a {self._content.item(result).name}.")
        return self._stats.move_time(player) * 2
