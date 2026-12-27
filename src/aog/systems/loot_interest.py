"""
Classes or Structs:
    LootInterest: Tells which items on the floor the hero no longer cares about.

Purpose:
    This module keeps auto-explore and auto-pickup away from things the player does not want.
    Items the player dropped stay where they are until the player picks them up by hand.
    Potions and scrolls that are known to be harmful are left alone, except by Alchemists.

Description:
    LootInterest is a stateless query over the World, used by AutoPilot and AutoPickup.
    The places of dropped items live in the World, so rewinds and saved runs restore them.
    ItemNamingSystem decides whether a harmful item is already known.
"""
from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.types import Point
from aog.ecs.world import World
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.stats_system import StatsSystem


class LootInterest:
    def __init__(
        self, content: ContentRegistry, naming: ItemNamingSystem, stats: StatsSystem
    ) -> None:
        self._content = content
        self._stats = stats
        self._naming = naming

    def unwanted(self, world: World) -> set[Point]:
        """Tiles of the current floor whose item is not worth a walk."""
        return {
            point
            for point, key in world.floor_items.items()
            if (world.floor, point) in world.left_behind or self._known_harmful(world, key)
        }

    def _known_harmful(self, world: World, key: str) -> bool:
        item = self._content.item(key)
        if not item.harmful or not self._naming.is_known(world, key):
            return False
        # Alchemists distill bad potions into Healing, so they still want them.
        brews = self._stats.modifiers.of(world.player).get(mk.KNOW_POTIONS)
        return not (brews and item.kind == "potion")
