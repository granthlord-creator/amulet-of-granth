"""
Classes or Structs:
    IdentifyEffect: Scroll of Identify, revealing one unknown item in the bag.

Purpose:
    This module lets the player learn what an item is without using it.
    The target must be a different, still unknown scroll or potion in the bag.
    Reading it without choosing a target wastes the scroll.

Description:
    IdentifyEffect implements BaseItemEffect and overrides is_valid_target for the bag index.
    Applying it adds the target's base key to the world's IdentificationBook.
    An ItemIdentifiedEvent floats the item's true name above the player.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.item_identified_event import ItemIdentifiedEvent
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_naming_system import ItemNamingSystem


class IdentifyEffect(BaseItemEffect):
    def __init__(self, content: ContentRegistry, naming: ItemNamingSystem) -> None:
        self._content = content
        self._naming = naming

    def is_valid_target(
        self, world: World, player: Entity, bag_index: int, target: tuple[int, ...]
    ) -> bool:
        if not target:
            return True
        assert player.inventory is not None
        cells, index = player.inventory.cells, target[0]
        return (
            player.inventory.is_valid(index)
            and index != bag_index
            and cells[index] is not None
            and not self._naming.is_known(world, cells[index])
        )

    def choices(
        self, world: World, player: Entity, bag_index: int, chosen: tuple[int, ...]
    ) -> tuple[int, ...]:
        if chosen:
            return ()
        cells = range(len(player.inventory.cells))
        return tuple(i for i in cells if self.is_valid_target(world, player, bag_index, (i,)))

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        if not target:
            world.log("You learn nothing new.")
            return
        assert player.inventory is not None
        key = player.inventory.cells[target[0]]
        assert key is not None
        item = self._content.item(key)
        world.identification.learn(item.key)
        events.append(ItemIdentifiedEvent(player.eid, key))
        world.log(f"It is a {item.name}.")
