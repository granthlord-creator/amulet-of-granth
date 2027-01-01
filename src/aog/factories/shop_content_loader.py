"""
Classes or Structs:
    ShopContentLoader: Builds the ShopBook from its JSON record.

Purpose:
    This module turns the numbers of the economy into typed data.
    A missing or misspelled field fails at start and not in the middle of a run.
    It keeps the large content loader short.

Description:
    ShopContentLoader is a Factory with one class method for the whole book.
    Lists become tuples, so the result can be shared between threads.
    It reads no files itself, because ContentLoader hands it the record.
"""

from __future__ import annotations

from typing import Any

from aog.content.shop_book import GoldBudget, PriceList, ShopBook, ShopKind


class ShopContentLoader:
    @classmethod
    def book(cls, data: dict[str, Any]) -> ShopBook:
        return ShopBook(
            values=cls._values(data["values"]),
            gold=GoldBudget(**{**data["gold"], "piles": tuple(data["gold"]["piles"])}),
            first_floor=data["first_floor"],
            counts={branch: tuple(counts) for branch, counts in data["counts"].items()},
            better_tier_pct=data["better_tier_pct"],
            cheap=data["cheap"],
            ranks=data["ranks"],
            kinds={
                record["key"]: ShopKind(**{**record, "color": tuple(record["color"])})
                for record in data["kinds"]
            },
            suits={
                hero: {sort: tuple(names) for sort, names in suit.items()}
                for hero, suit in data["suits"].items()
            },
        )

    @staticmethod
    def _values(record: dict[str, Any]) -> PriceList:
        exact = {
            "tiers": tuple(record["tiers"]),
            "tomes": tuple(record["tomes"]),
            "small_kinds": frozenset(record["small_kinds"]),
        }
        return PriceList(**{**record, **exact})
