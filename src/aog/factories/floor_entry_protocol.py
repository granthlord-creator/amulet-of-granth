"""
Classes or Structs:
    FloorEntryProtocol: Interface for anything that can move the player onto a floor.

Purpose:
    This module lets factories enter the first floor without importing the systems package.
    The systems package already depends on factories, so the reverse import would be a cycle.
    A Protocol in this lower layer breaks that cycle.

Description:
    FloorEntryProtocol is a typing Protocol with a single enter method.
    FloorSystem satisfies it structurally without inheriting from it.
    WorldFactory receives an implementation through its constructor.
"""

from __future__ import annotations

from typing import Protocol

from aog.ecs.world import World


class FloorEntryProtocol(Protocol):
    def enter(self, world: World, number: int, arriving_from_below: bool = False) -> bool:
        """Move the player onto floor `number`; True on a first visit."""
        ...
