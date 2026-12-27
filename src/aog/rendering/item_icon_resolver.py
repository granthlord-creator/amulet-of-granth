"""
Classes or Structs:
    ItemIconResolver: Picks the icon an item shows in this particular run.

Purpose:
    This module hides what unidentified scrolls and potions really are.
    A potion shows its random colour and a scroll its random seal until you identify it.
    Gear shows its own icon, with a glow when enchanted.

Description:
    ItemIconResolver reads the item's look from the ItemNamingSystem and the current world.
    It delegates the cached surfaces to the SpriteAtlas Flyweight.
    It runs on the main thread like every renderer.
"""

from __future__ import annotations

import pygame

from aog.content.content_registry import ContentRegistry
from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.systems.item_naming_system import ItemNamingSystem


class ItemIconResolver:
    def __init__(
        self, atlas: SpriteAtlas, content: ContentRegistry, naming: ItemNamingSystem
    ) -> None:
        self._atlas = atlas
        self._content = content
        self._naming = naming

    def icon(self, world: World, key: str, size: int = TILE) -> pygame.Surface:
        item = self._content.item(key)
        if item.consumable and item.kind != "tome":
            kind, look = self._naming.look(world, key)
            return self._atlas.consumable_icon(kind, look, size)
        return self._atlas.gear_icon(key, size)
