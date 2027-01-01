"""
Classes or Structs:
    ItemAppraiser: Says what an item is worth in gold.

Purpose:
    This module gives every item a value, so all shops charge the same.
    The value follows from the tier and the rank, and enchantments add to it.
    Traits never change it, because judging them is the player's part.

Description:
    ItemAppraiser reads the PriceList of the content and keeps no state.
    Consumables have fixed values, and tomes are worth what the tier of their spell says.
    Gear without a tier counts as the lowest one.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.content.shop_book import TIME_SAND
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, PLAIN


class ItemAppraiser:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._list = content.shops.values

    def value(self, key: str) -> int:
        if key == TIME_SAND:
            return self._list.time_sand
        item, prices = self._content.item(key), self._list
        if item.key in prices.items:
            return prices.items[item.key]
        if item.teaches:
            spell = self._content.spells[item.teaches]
            return prices.tomes[-1 if spell.is_duo else spell.tier - 1]
        if item.is_ammo:
            return prices.ammo
        if item.unique:
            return prices.unique
        return 0 if item.consumable else self._gear(item, ItemKey.parse(key))

    def _gear(self, item: ItemTemplate, parsed: ItemKey) -> int:
        prices = self._list
        rank = item.rank or (AWAKENED if parsed.element else PLAIN)
        value = prices.tiers[max(1, item.tier) - 1] * prices.ranks[rank]
        if item.kind in prices.small_kinds:
            value = value * prices.small_pct // 100
        return value + prices.enchantment * parsed.plus
