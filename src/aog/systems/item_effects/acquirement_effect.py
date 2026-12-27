"""
Classes or Structs:
    AcquirementEffect: Scroll of Acquirement, which offers three Awakened items.

Purpose:
    This module lets the hero pick one special item instead of hoping for it.
    The three offers wait on the world until the player has chosen.
    Only the chosen item becomes real, and the other two are gone.

Description:
    AcquirementEffect implements BaseItemEffect and asks GiftRoller for the offers.
    EquipmentRules filters out gear that this hero refuses to wear.
    ChooseItemCommand hands the picked item over later.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.factories.gift_roller import GiftRoller
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.traits.equipment_rules import EquipmentRules


class AcquirementEffect(BaseItemEffect):
    def __init__(self, gifts: GiftRoller, gear_rules: EquipmentRules) -> None:
        self._gifts = gifts
        self._gear_rules = gear_rules

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        def wearable(key: str) -> bool:
            return self._gear_rules.forbidden(player, key) is None

        world.item_offers.append(self._gifts.roll(world.floor, world.rng, wearable))
        world.log("Three items take shape before you. Choose one.")
