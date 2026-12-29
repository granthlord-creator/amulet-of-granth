"""
Classes or Structs:
    TransferEffect: Moves the trait and stats of an Awakened item onto a plain one.

Purpose:
    This module lets a hero keep a loved trait when a better piece of gear turns up.
    The Awakened item is destroyed, so the choice has a real price.
    Only pieces that could have been found with the trait can take it.

Description:
    TransferEffect is an item effect Strategy that needs two targets, from the bag or worn.
    The first is the Awakened source and the second the plain piece that receives the trait.
    Enchantments of the plain piece stay, and those of the source are lost with it.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, TrinketKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.systems.item_cells import ItemCells
from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_naming_system import ItemNamingSystem

NOTHING = "You carry no Awakened gear with a plain piece that could take its trait."


class TransferEffect(BaseItemEffect):
    def __init__(self, content: ContentRegistry, naming: ItemNamingSystem) -> None:
        self._content = content
        self._naming = naming

    def choices(
        self, world: World, player: Entity, bag_index: int, chosen: tuple[int, ...]
    ) -> tuple[int, ...]:
        carried = ItemCells.all(player)
        if len(chosen) == 1 and chosen[0] in carried:
            return self._takers(carried, carried[chosen[0]])
        if chosen:
            return ()
        return tuple(code for code, key in carried.items() if self._takers(carried, key))

    def is_valid_target(
        self, world: World, player: Entity, bag_index: int, target: tuple[int, ...]
    ) -> bool:
        if len(target) != 2:
            return not self.choices(world, player, bag_index, ())
        carried = ItemCells.all(player)
        source = carried.get(target[0])
        return source is not None and target[1] in self._takers(carried, source)

    def waste(self, player: Entity) -> str | None:
        carried = ItemCells.all(player)
        found = any(self._takers(carried, key) for key in carried.values())
        return None if found else NOTHING

    def apply(
        self, world: World, player: Entity, target: tuple[int, ...], events: list[BaseEvent]
    ) -> None:
        if len(target) != 2:
            world.log(NOTHING)
            return
        source = ItemCells.read(player, target[0])
        plain = ItemKey.parse(ItemCells.read(player, target[1]))
        ItemCells.write(player, target[0], None)
        made = self._moved(source, plain)
        ItemCells.write(player, target[1], made.text)
        events.append(GearEnchantedEvent(player.eid, made.element or "plus"))
        old = self._naming.name(world, source)
        world.log(f"The {old} crumbles. You now have: {self._naming.name(world, made.text)}!")

    def _moved(self, source: str, plain: ItemKey) -> ItemKey:
        key = ItemKey.parse(source)
        if key.element and self._content.item(source).rank != AWAKENED:
            return plain.with_element(key.element)
        roll, tier = TrinketKey.parse(key.base), self._content.item(plain.text).tier
        base = TrinketKey(plain.base, AWAKENED, tier, roll.rolls, roll.word).text
        return ItemKey(base, plain.plus, key.element)

    def _trait(self, key: str) -> str:
        """The trait of an Awakened weapon, shield or armour piece, or an empty text."""
        parsed, traits = ItemKey.parse(key), self._content.ranks.catalog.traits
        item = self._content.item(key)
        if parsed.element:
            fitting = (t.key for t in traits.values() if t.element == parsed.element)
            return next(fitting, "")
        if item.rank != AWAKENED or not item.base:
            return ""
        return TrinketKey.parse(parsed.base).word

    def _takers(self, carried: dict[int, str], source: str) -> tuple[int, ...]:
        """The plain pieces that can take the trait of the source."""
        trait = self._trait(source)
        if not trait:
            return ()
        catalog = self._content.ranks.catalog
        return tuple(
            code
            for code, key in carried.items()
            if self._is_plain(key)
            and catalog.traits[trait] in catalog.traits_of(self._content.item(key))
        )

    def _is_plain(self, key: str) -> bool:
        item = self._content.item(key)
        special = item.rank or item.element or item.unique or ItemKey.parse(key).element
        return bool(item.base and item.tier) and not special
