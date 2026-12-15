"""
Classes or Structs:
    ItemUseSystem: Reads scrolls and drinks potions from the bag.

Purpose:
    This module runs the shared steps of using any consumable.
    Targets are checked first so a bad target refuses the action without wasting the item.
    Using an item identifies its kind for the rest of the run.

Description:
    ItemUseSystem validates the bag index and asks the effect Strategy to validate its target.
    It then removes the item, learns its kind, logs the use and records an ItemUsedEvent.
    The effect itself comes from the injected ItemEffectRegistry.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.item_used_event import ItemUsedEvent
from aog.systems.item_effects.item_effect_registry import ItemEffectRegistry


class ItemUseSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, effects: ItemEffectRegistry) -> None:
        super().__init__(content)
        self._effects = effects

    def use(
        self,
        world: World,
        player: Entity,
        bag_index: int,
        target: tuple[int, ...],
        events: list[BaseEvent],
    ) -> bool:
        """Use the bag item; False (and nothing changed) if the action is invalid."""
        inventory = player.inventory
        assert inventory is not None
        if not inventory.is_valid(bag_index):
            return False
        key = inventory.cells[bag_index]
        if key is None or not self._content.item(key).consumable:
            return False
        effect = self._effects.get(key)
        if not effect.is_valid_target(world, player, bag_index, target):
            return False
        item = self._content.item(key)
        was_known = world.identification.knows(key)
        inventory.cells[bag_index] = None
        world.identification.learn(key)
        verb = "read" if item.kind == "scroll" else "drink"
        world.log(
            f"You {verb} the {item.name}." if was_known else f"You {verb} it. It was a {item.name}!"
        )
        events.append(ItemUsedEvent(player.eid, key))
        effect.apply(world, player, target, events)
        return True
