"""
Classes or Structs:
    ThrownWeapons: Hurls the weapon in hand and gives it back when the hero reaches it.

Purpose:
    This module looks after a weapon that left the Warrior's hand.
    Walking over it is enough to get it back, at no cost in time.
    Taking the stairs also brings it along, so a good weapon is never lost by accident.

Description:
    ThrownWeapons drops the item near its victim and notes the place in the CraftComponent.
    The settle method runs with every command and checks whether the hero stands on it.
    The weapon goes to the set that misses it, or to the bag when both hands are taken.
"""

from __future__ import annotations

from aog.components.craft_component import ThrownWeapon
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.systems.crafts.constants import THROW_SCATTER
from aog.systems.crafts.weapon_sets import HANDS, WeaponSets
from aog.systems.loot_system import LootSystem


class ThrownWeapons:
    def __init__(self, content: ContentRegistry, sets: WeaponSets, loot: LootSystem) -> None:
        self._content = content
        self._sets = sets
        self._loot = loot

    def hand(self, slots: dict[str, str]) -> str | None:
        """The hand that holds a weapon made for close combat."""
        items = {hand: self._content.item(slots[hand]) for hand in HANDS if hand in slots}
        return next(
            (hand for hand, i in items.items() if i.kind == "weapon" and not i.is_launcher), None
        )

    def draw_other(self, world: World, player: Entity, landing: Point) -> None:
        """Leave the weapon near the landing tile and take the other set in hand."""
        assert player.equipment is not None and player.craft is not None
        hand = self.hand(player.equipment.slots)
        assert hand is not None
        key = player.equipment.slots.pop(hand)
        self._sets.swap(player)
        if player.is_echo:
            return
        spot = self._loot.drop_near(world, *landing, key, THROW_SCATTER)
        if spot is None:
            self._give_back(player, key, hand)
        else:
            player.craft.thrown.append((world.floor, spot, key, hand))

    def settle(self, world: World, events: list[BaseEvent]) -> None:
        """Give back every hurled weapon that the hero stands on or left on another floor."""
        craft = world.hero.craft
        if craft is None or not craft.thrown:
            return
        craft.thrown = [weapon for weapon in craft.thrown if self._waits(world, weapon, events)]

    def _waits(self, world: World, weapon: ThrownWeapon, events: list[BaseEvent]) -> bool:
        floor, spot, key, hand = weapon
        here = floor == world.floor
        items = world.floor_items if here else world.floors[floor].items
        if items.get(spot) != key:
            return False
        if here and world.hero.position.point != spot:
            return True
        if not self._give_back(world.hero, key, hand):
            return True
        del items[spot]
        events.append(ItemPickedUpEvent(world.hero.eid, key))
        world.log(f"You take your {self._content.item(key).name} back.")
        return False

    def _give_back(self, player: Entity, key: str, hand: str) -> bool:
        assert player.equipment is not None and player.inventory is not None
        for slots in (player.equipment.spare, player.equipment.slots):
            if self._fits(slots, key, hand):
                slots[hand] = key
                return True
        free = player.inventory.first_free()
        if free >= 0:
            player.inventory.cells[free] = key
        return free >= 0

    def _fits(self, slots: dict[str, str], key: str, hand: str) -> bool:
        others = [self._content.item(slots[h]) for h in HANDS if h in slots and h != hand]
        both = self._content.item(key).two_handed or any(item.two_handed for item in others)
        return hand not in slots and not (both and others)
