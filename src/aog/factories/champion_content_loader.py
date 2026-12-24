"""
Classes or Structs:
    ChampionContentLoader: Turns the Champion data file into a ChampionBook.

Purpose:
    This module reads the traits and numbers of Champions from JSON records.
    It keeps the general content loader short.
    Lists become tuples here, so the finished book can never change during a run.

Description:
    ChampionContentLoader is a small Factory without any state of its own.
    ContentLoader hands it the parsed champions file while building the ContentRegistry.
    Unknown fields raise an error right away, which catches typing mistakes in the data.
"""

from __future__ import annotations

from typing import Any

from aog.content.champion_book import ChampionBook
from aog.content.champion_trait import ChampionTrait


class ChampionContentLoader:
    @classmethod
    def book(cls, record: dict[str, Any]) -> ChampionBook:
        fields = cls._frozen(record)
        for name in ("modifiers", "powers"):
            fields[name] = tuple(ChampionTrait(**cls._frozen(r)) for r in record[name])
        return ChampionBook(**fields)

    @staticmethod
    def _frozen(record: dict[str, Any]) -> dict[str, Any]:
        return {k: tuple(v) if isinstance(v, list) else v for k, v in record.items()}
