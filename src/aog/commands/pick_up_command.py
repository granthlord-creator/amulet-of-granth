"""
Classes or Structs:
    PickUpCommand: Puts the item under the player into the bag, topping up matching ammo stacks.

Purpose:
    This module moves loot from the floor into the bag.
    Picking up takes a turn, so grabbing items in a fight has a cost.
    Recovered arrows and bolts join the quiver in the ammo slot or a matching bag stack first.

Description:
    PickUpCommand implements BaseCommand and uses the RangedSystem's AmmoStacks for merging.
    Whatever does not fit a stack goes to the first free bag cell or stays on the floor.
    An ItemPickedUpEvent reports it, and keen races may recognise a scroll or potion at once.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.systems.game_rules import GameRules
from aog.systems.ranged.ammo_stacks import AmmoStacks
from aog.systems.ranged.ranged_loadout import AMMO_SLOT


class PickUpCommand(BaseCommand):
    def to_record(self) -> Record:
        return ["pickup"]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        point = player.position.point
        key = world.floor_items.get(point)
        if key is None:
            return None
        stacks = rules.ranged.stacks
        left = self._top_up(player, key, stacks)
        index = player.inventory.first_free()
        if left is not None and index >= 0:
            player.inventory.cells[index] = left
            left = None
        elif left == key:
            return None
        if left is None:
            del world.floor_items[point]
            world.left_behind.discard((world.floor, point))
        else:
            world.floor_items[point] = left
        events.append(ItemPickedUpEvent(player.eid, key))
        name = rules.naming.name(world, key)
        if stacks.is_ammo(key):
            taken = stacks.count(key) - stacks.count(left)
            world.log(f"You pick up {taken} {name}.")
        else:
            world.log(f"You pick up the {name}.")
        self._recognise(world, rules, key)
        return rules.stats.move_time(player)

    @staticmethod
    def _top_up(player: Entity, key: str, stacks: AmmoStacks) -> str | None:
        """Pour ammunition into matching worn and bagged stacks; returns what is left over."""
        if not stacks.is_ammo(key):
            return key
        assert player.inventory is not None and player.equipment is not None
        worn, cells = player.equipment.slots, player.inventory.cells
        left: str | None = key
        if left is not None and stacks.same_kind(worn.get(AMMO_SLOT), left):
            worn[AMMO_SLOT], left = stacks.merge(worn[AMMO_SLOT], left)
        for index, cell in enumerate(cells):
            if left is None:
                break
            if cell is not None and stacks.same_kind(cell, left):
                cells[index], left = stacks.merge(cell, left)
        return left

    @staticmethod
    def _recognise(world: World, rules: GameRules, key: str) -> None:
        """Keen races sometimes know a scroll or potion the moment they pick it up."""
        if rules.naming.is_known(world, key):
            return
        chance = rules.stats.modifiers.of(world.player).get(mk.ID_ON_PICKUP)
        if chance > 0 and world.rng.random() * 100 < chance:
            world.identification.learn(key)
            world.log(f"You recognise it: {rules.content.item(key).name}!")
