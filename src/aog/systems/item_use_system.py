"""
Classes or Structs:
    ItemUseSystem: Reads scrolls and drinks potions from the bag.

Purpose:
    This module runs the shared steps of using any consumable, including spell tomes.
    Targets are checked first so a bad target refuses the action without wasting the item.
    Using an item identifies its kind for the rest of the run.

Description:
    ItemUseSystem validates the bag index and asks the effect Strategy to validate its target.
    It then removes the item, learns its kind, logs the use and records an ItemUsedEvent.
    ConsumableRules may refuse, swap or block the effect from the injected ItemEffectRegistry.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.item_used_event import ItemUsedEvent
from aog.systems.crafts.potion_memory import PotionMemory
from aog.systems.item_effects.item_effect_registry import ItemEffectRegistry
from aog.systems.item_stacks import ItemStacks
from aog.systems.traits.consumable_rules import ConsumableRules
from aog.systems.trinkets.potion_traits import PotionTraits


class ItemUseSystem(BaseSystem):
    def __init__(
        self,
        content: ContentRegistry,
        effects: ItemEffectRegistry,
        rules: ConsumableRules,
        potions: PotionTraits,
    ) -> None:
        super().__init__(content)
        self._effects = effects
        self._rules = rules
        self._potions = potions
        self._stacks = ItemStacks(content)

    def choices(
        self, world: World, player: Entity, bag_index: int, chosen: tuple[int, ...] = ()
    ) -> tuple[int, ...]:
        """The items that the player can choose from before using this one."""
        key = player.inventory.cells[bag_index]
        if key is None or not self._content.item(key).consumable:
            return ()
        effect = self._effects.get(ItemKey.base_of(key))
        return effect.choices(world, player, bag_index, chosen)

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
        key, rest = self._stacks.split(key)
        effect = self._effects.get(key)
        if not effect.is_valid_target(world, player, bag_index, target):
            return False
        item = self._content.item(key)
        was_known = world.identification.knows(key) or item.kind == "tome"
        refusal = self._rules.refusal(player, key)
        if refusal is None and was_known:
            refusal = effect.waste(player)
        if refusal is not None:
            world.log(refusal)
            return False
        drinking = item.kind == "potion"
        saved = drinking and self._potions.is_saved(world, player)
        saved = saved or (item.kind == "scroll" and self._rules.keeps_ink(world, player))
        if not saved:
            inventory.cells[bag_index] = rest
        if drinking:
            self._potions.before(player)
        world.identification.learn(key)
        verb = "drink" if drinking else "read"
        world.log(
            f"You {verb} the {item.name}." if was_known else f"You {verb} it. It was a {item.name}!"
        )
        events.append(ItemUsedEvent(player.eid, key))
        effect_key = self._rules.effect_key(world, player, key)
        if not self._rules.is_blocked(world, player, effect_key):
            self._effects.get(effect_key).apply(world, player, target, events)
        if drinking:
            self._potions.after(player, events)
            self._take_second(world, player, key)
            PotionMemory.taste(player, key)
        self._rules.after_use(world, player, key)
        return True

    def _take_second(self, world: World, player: Entity, key: str) -> None:
        """A Greedy belt swallows another potion of the same kind, if there is one."""
        cells = player.inventory.cells
        same = (i for i, cell in enumerate(cells) if cell and self._stacks.same_kind(cell, key))
        index = next(same, None)
        if index is not None and self._potions.wants_more(world, player):
            cells[index] = self._stacks.split(cells[index])[1]
            world.log("Your greedy belt empties a second bottle.")
