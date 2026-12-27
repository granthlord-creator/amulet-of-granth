"""
Classes or Structs:
    StoreWeaponCommand: Moves a weapon or shield between the bag and the second weapon set.

Purpose:
    This command lets a Warrior fill the second weapon set in the bag screen.
    It costs a turn like any other change of equipment, unlike the Switch ability.
    Being a command, it can be saved, rewound and replayed like any other action.

Description:
    StoreWeaponCommand implements the Command pattern on top of BaseCommand.
    A bag index stores that item in the given hand, and a negative one takes the hand's item back.
    WeaponSets holds the rules and refuses items that don't belong there.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.events.item_unequipped_event import ItemUnequippedEvent
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.pace_traits import PaceTraits

TAKE_BACK = -1


class StoreWeaponCommand(BaseCommand):
    def __init__(self, hand: str, bag_index: int = TAKE_BACK) -> None:
        super().__init__()
        self.hand, self.bag_index = str(hand), int(bag_index)

    def to_record(self) -> Record:
        return ["store", self.hand, self.bag_index]

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        player = world.player
        assert player.inventory is not None
        usual, mods = rules.stats.move_time(player), rules.modifiers.of(player)
        cost = PaceTraits.swap_time(mods, self.hand, usual)
        if self.bag_index < 0:
            key = rules.sets.take_back(player, self.hand)
            if key is None:
                return None
            events.append(ItemUnequippedEvent(player.eid, key))
            return cost
        cells = player.inventory.cells
        key = cells[self.bag_index] if player.inventory.is_valid(self.bag_index) else None
        if key is None or not rules.sets.store(player, self.bag_index, self.hand):
            return None
        events.append(ItemEquippedEvent(player.eid, key))
        world.log(f"You keep the {rules.naming.name(world, key)} ready in your second set.")
        return cost
