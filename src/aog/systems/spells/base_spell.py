"""
Classes or Structs:
    BaseSpell: Abstract Strategy for one spell that a player or monster can cast at a tile.

Purpose:
    This module defines the shape every spell shares, whatever its school or delivery.
    Instant spells strike their target at once, while missile spells launch a projectile.
    The hotbar, the targeting overlay and the cast command all rely on this interface.

Description:
    BaseSpell is the Strategy interface with unavailable, preview and cast methods.
    Unavailable and preview are pure queries; cast changes the world and returns its time cost.
    Concrete spells receive their collaborators through the constructor, never through globals.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from aog.core.base_event import BaseEvent
from aog.core.types import Color, Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.targeting.target_preview import TargetPreview

DEFAULT_SPELL_COLOR: Color = (180, 160, 255)


class BaseSpell(ABC):
    key: str = ""
    display_name: str = ""
    description: str = ""
    schools: tuple[str, ...] = ()
    cooldown: int = 0
    max_range: int = 8
    glyph: str = ""
    icon_color: Color = DEFAULT_SPELL_COLOR

    def unavailable(self, world: World, caster: Entity, tile: Point | None) -> str | None:
        """A short reason the spell cannot be cast now (at tile, when given), or None."""
        return None

    @abstractmethod
    def preview(self, world: World, caster: Entity, tile: Point) -> TargetPreview:
        """The path and area the spell would cover when aimed at tile."""

    @abstractmethod
    def cast(self, world: World, caster: Entity, tile: Point, events: list[BaseEvent]) -> int:
        """Cast the spell at tile and return its time cost; only called when available."""
