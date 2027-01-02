"""
Classes or Structs:
    HeroTasteProtocol: What Champion rules need to know about a hero's taste in gear.

Purpose:
    This module lets Champions ask whether an item suits the hero.
    The real answer comes from the shop rules, which already import the combat systems.
    Importing them here as well would close a circle.

Description:
    HeroTasteProtocol is a structural interface with a single question.
    HeroTaste from the trade package fulfils it without knowing about it.
    GameRules passes the real object in through the constructor.
"""

from __future__ import annotations

from typing import Protocol

from aog.ecs.entity import Entity


class HeroTasteProtocol(Protocol):
    def suits(self, hero: Entity, key: str) -> bool: ...
