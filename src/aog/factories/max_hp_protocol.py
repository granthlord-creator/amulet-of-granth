"""
Classes or Structs:
    MaxHpProtocol: Interface for anything that can compute an entity's maximum health.

Purpose:
    This module lets factories set starting health without importing the systems package.
    A new player starts at full health, which depends on class, level and gear.
    The Protocol keeps the factories layer below the systems layer.

Description:
    MaxHpProtocol is a typing Protocol with a single max_hp method.
    StatsSystem satisfies it structurally without inheriting from it.
    WorldFactory receives an implementation through its constructor.
"""

from __future__ import annotations

from typing import Protocol

from aog.ecs.entity import Entity


class MaxHpProtocol(Protocol):
    def max_hp(self, entity: Entity) -> int:
        """The entity's maximum health."""
        ...
