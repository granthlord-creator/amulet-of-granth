"""
Classes or Structs:
    Offerings: Knows which pieces of gear Gorrum would like to have.

Purpose:
    This module decides what can be given to the god of unfinished work.
    Plain gear bores him, and relics belong to somebody else.
    The menu of the bag and the command ask the same question here.

Description:
    Offerings is stateless.
    A piece needs a rank, which Magic, Awakened and Legendary gear has.
    The hero must follow Gorrum, or nobody is there to take it.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.systems.faith.constants import GORRUM
from aog.systems.faith.fresh_gear import FreshGear


class Offerings:
    @staticmethod
    def wanted(hero: Entity, content: ContentRegistry, key: str) -> bool:
        faith = hero.faith
        if faith is None or faith.god != GORRUM:
            return False
        item = content.item(key)
        return bool(item.rank) and FreshGear.forged(item)
