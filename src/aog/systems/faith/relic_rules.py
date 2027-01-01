"""
Classes or Structs:
    RelicRules: Offers a relic to the devout and takes it off when they no longer are.

Purpose:
    This module keeps the promise that only the devout wear the things of their god.
    A relic is offered once, slips off when Favour falls and goes home when its god is left.
    It answers everybody who asks whether a hero may wear one.

Description:
    RelicRules is stateless; the faith notes whether the offer was made.
    The offer goes through the same list as every other choice of items, so the usual cards show
    it.
    FaithSystem settles it after every action and EquipmentRules asks for refusals.
"""

from __future__ import annotations

from aog.content.god_template import GodTemplate
from aog.content.item_template import ItemTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.faith.constants import RELIC, RELIC_FAVOUR


class RelicRules:
    @staticmethod
    def refusal(hero: Entity, item: ItemTemplate) -> str | None:
        """Why this hero can't wear a relic; None for everything else."""
        if not item.relic:
            return None
        faith = hero.faith
        if faith is not None and faith.god == item.relic and faith.favour >= RELIC_FAVOUR:
            return None
        return f"Only the devout of {item.relic.title()} can wear this ({RELIC_FAVOUR} Favour)."

    @classmethod
    def settle(cls, world: World, god: GodTemplate | None, events: list[BaseEvent]) -> None:
        """Make the offer when it is due, and take off what may no longer be worn."""
        hero, faith = world.hero, world.hero.faith
        if faith is None or god is None or not hero.alive:
            return
        if faith.favour >= RELIC_FAVOUR and not faith.relic_offered and god.relics:
            faith.relic_offered = True
            world.item_offers.append(god.relics)
            world.log(god.says(god.relic_line), heard=True)
            events.append(StatusAppliedEvent(hero.eid, RELIC, 0))
        cls._slip_off(world, events)

    @classmethod
    def _slip_off(cls, world: World, events: list[BaseEvent]) -> None:
        hero = world.hero
        assert hero.equipment is not None and hero.inventory is not None
        for slot, key in list(hero.equipment.slots.items()):
            item = world.content.item(key)
            if cls.refusal(hero, item) is None:
                continue
            del hero.equipment.slots[slot]
            cells = hero.inventory.cells
            if None in cells:
                cells[cells.index(None)] = key
            else:
                world.floor_items.setdefault(hero.position.point, key)
            world.log(f"The {item.name} slips off. You aren't devout any more.", heard=True)
            events.append(InventoryChangedEvent())

    @staticmethod
    def give_back(world: World, events: list[BaseEvent]) -> None:
        """Every relic goes home when its god is left."""
        hero = world.hero
        assert hero.equipment is not None and hero.inventory is not None
        slots, cells, lying = hero.equipment.slots, hero.inventory.cells, world.floor_items
        world.item_offers[:] = [
            offer
            for offer in world.item_offers
            if not any(world.content.item(key).relic for key in offer)
        ]
        homesick = [key for key in (*slots.values(), *cells, *lying.values()) if key]
        for key in homesick:
            item = world.content.item(key)
            if not item.relic:
                continue
            for slot in [s for s, worn in slots.items() if worn == key]:
                del slots[slot]
            cells[:] = [None if cell == key else cell for cell in cells]
            for spot in [p for p, found in lying.items() if found == key]:
                del lying[spot]
            world.log(f"The {item.name} is gone. {item.relic.title()} took it back.", heard=True)
            events.append(InventoryChangedEvent())
