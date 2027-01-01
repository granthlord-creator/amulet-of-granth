"""
Classes or Structs:
    ShopStocker: Chooses the goods of one shop.

Purpose:
    This module fills a shop with a choice that luck does not give.
    At least half of the goods suit the hero, and at least one of them is cheap.
    Bad potions and the one Scroll of Acquirement are never for sale.

Description:
    ShopStocker is a Factory with one method for every sort of shelf.
    It draws from the random stream it is given, so a seed always stocks the same goods.
    Pieces that should suit the hero are drawn again until HeroTaste agrees.
"""

from __future__ import annotations

import random
from collections.abc import Callable

from aog.content.content_registry import ContentRegistry
from aog.content.gear_catalog import GearBase
from aog.content.shop_book import TIME_SAND, ShopKind
from aog.ecs.entity import Entity
from aog.ecs.shop import Shop
from aog.factories.gear_ranker import GearRanker
from aog.factories.loot_factory import LootFactory
from aog.factories.trinket_roller import TrinketRoller
from aog.systems.trade.hero_taste import HeroTaste
from aog.systems.trade.item_appraiser import ItemAppraiser

TRIES = 200
IDENTIFY = "scroll_identify"
ENCHANTS = ("scroll_enchant_weapon", "scroll_enchant_armor", "scroll_enchantment")
WEAPONS, ARMOUR, TRINKETS = "weapon", "armour", "trinket"
Draw = Callable[[int, random.Random], str]


class ShopStocker:
    def __init__(
        self,
        content: ContentRegistry,
        loot: LootFactory,
        taste: HeroTaste,
        appraiser: ItemAppraiser,
    ) -> None:
        self._content = content
        self._book = content.shops
        self._loot = loot
        self._taste = taste
        self._appraiser = appraiser
        self._trinkets = TrinketRoller(content.trinkets.catalog)
        self._ranker = GearRanker(content, self._trinkets)
        arms = [b for b in content.gear.bases if self._is_arm(b)]
        self._bases = {
            WEAPONS: arms,
            ARMOUR: [b for b in content.gear.bases if b not in arms],
        }
        self._tomes = [key for key, item in content.items.items() if item.teaches]
        self._draws: dict[str, Draw] = {
            WEAPONS: lambda floor, rng: self._forged(WEAPONS, floor, rng),
            ARMOUR: lambda floor, rng: self._forged(ARMOUR, floor, rng),
            "gear": lambda floor, rng: self._forged(rng.choice((WEAPONS, ARMOUR)), floor, rng),
            TRINKETS: self._trinket,
            "brew": self._brew,
            "enchant": self._enchant,
            "tome": self._tome,
            "identify": lambda floor, rng: IDENTIFY,
            TIME_SAND: lambda floor, rng: TIME_SAND,
        }

    def stock(self, kind: ShopKind, floor: int, hero: Entity, rng: random.Random) -> Shop:
        goods: list[str] = []
        for shelf, count in kind.shelves.items():
            fitting = (count + 1) // 2
            row: list[str] = []
            for place in range(count):
                taken = [*goods, *row]
                row.append(self._pick(shelf, floor, hero, rng, taken, fits=place < fitting))
            rng.shuffle(row)
            goods += row
        self._add_bargain(goods, floor, hero, rng)
        return Shop(kind.key, tuple(goods))

    def _pick(
        self,
        shelf: str,
        floor: int,
        hero: Entity,
        rng: random.Random,
        taken: list[str],
        fits: bool,
    ) -> str:
        """One piece that the shop doesn't have yet; the last try is taken as it is."""
        draw, key = self._draws[shelf], ""
        for _ in range(TRIES):
            key = draw(floor, rng)
            if key == TIME_SAND:
                return key
            if key in taken or self._taste.knows(hero, key):
                continue
            if not fits or self._taste.suits(hero, key):
                return key
        return key

    def _add_bargain(
        self, goods: list[str], floor: int, hero: Entity, rng: random.Random
    ) -> None:
        """A shop without anything cheap swaps one piece that doesn't suit for a small thing."""
        cheap = self._book.cheap
        if any(self._appraiser.value(key) <= cheap for key in goods):
            return
        strange = [i for i, key in enumerate(goods) if not self._taste.suits(hero, key)]
        place = strange[-1] if strange else len(goods) - 1
        for _ in range(TRIES):
            key = self._brew(floor, rng)
            if key not in goods and self._appraiser.value(key) <= cheap:
                goods[place] = key
                return

    @staticmethod
    def _is_arm(base: GearBase) -> bool:
        """Orbs belong to the weapons, shields to the armour."""
        return base.kind == "weapon" or (base.kind == "offhand" and base.family == "wood")

    def _tier(self, floor: int, rng: random.Random) -> int:
        """The floor's usual material, and now and then one better."""
        better = rng.random() * 100 < self._book.better_tier_pct
        return min(len(self._book.values.tiers), self._loot.tier(floor, rng) + better)

    def _rank(self, sort: str, rng: random.Random) -> str:
        odds = self._book.ranks[sort]
        return rng.choices(list(odds), list(odds.values()))[0]

    def _branch(self, floor: int) -> str:
        return self._content.biome_of(floor).branch

    def _forged(self, sort: str, floor: int, rng: random.Random) -> str:
        bases, keys = self._bases[sort], self._content.gear.keys
        base = rng.choices(bases, [b.weight for b in bases])[0]
        item = self._content.item(rng.choice(keys[base.key, self._tier(floor, rng)]))
        return self._ranker.of_rank(item, self._rank(sort, rng), rng, self._branch(floor))

    def _trinket(self, floor: int, rng: random.Random) -> str:
        kinds = tuple(self._content.trinkets.catalog.kinds.values())
        kind = rng.choices(kinds, [k.weight for k in kinds])[0]
        rank, tier = self._rank(TRINKETS, rng), self._tier(floor, rng)
        return self._trinkets.of_rank(kind, rank, tier, rng, self._branch(floor)).text

    def _brew(self, floor: int, rng: random.Random) -> str:
        """A useful potion or scroll; anything without a value is not for sale."""
        items = [self._content.items[key] for key in self._book.values.items]
        pool = [it for it in items if it.min_floor <= floor and it.key not in ENCHANTS]
        return rng.choices(pool, [it.weight for it in pool])[0].key

    def _enchant(self, floor: int, rng: random.Random) -> str:
        weights = [self._content.items[key].weight for key in ENCHANTS]
        return rng.choices(ENCHANTS, weights)[0]

    def _tome(self, floor: int, rng: random.Random) -> str:
        """Simple spells are common, as on the floor; the price says how rare one is."""
        values = [self._appraiser.value(key) for key in self._tomes]
        return rng.choices(self._tomes, [1 / value for value in values])[0]
