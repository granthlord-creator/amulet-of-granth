"""
Classes or Structs:
    DestroyGuard: Destroys bag items, and asks first when an item is worth keeping.

Purpose:
    This module makes it quick to get rid of junk and hard to lose good gear by a slip.
    Plain items are gone at once, while special or enchanted ones need a second click.
    Worn gear is never destroyed, because one wrong drag would leave the hero unarmed.

Description:
    DestroyGuard remembers one bag cell until the player confirms or does anything else.
    The controller shows it every event first, like the pour menu.
    The bag panel reads the waiting cell to mark the item and the Destroy field in red.
"""

from __future__ import annotations

import pygame

from aog.commands.destroy_item_command import DestroyItemCommand
from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.rendering.constants import GREY
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import DESTROY_ZONE
from aog.ui.inventory.inventory_command_planner import InventoryCommandPlanner
from aog.ui.inventory.inventory_host_protocol import InventoryHostProtocol


class DestroyGuard:
    def __init__(self, host: InventoryHostProtocol, planner: InventoryCommandPlanner) -> None:
        self._host = host
        self._planner = planner
        self.waiting: int | None = None

    def request(self, ref: CellRef) -> None:
        """Destroy the item, or wait for a second click when it is precious."""
        if not ref.is_bag:
            self._host.flash("Take it off first", GREY)
            return
        index = ref.bag_index
        inventory = self._host.world.player.inventory
        assert inventory is not None
        key = inventory.cells[index]
        if key is None:
            return
        if self._host.rules.content.item(key).relic:
            self._host.flash("A relic can't be destroyed", GREY)
            return
        if self.waiting != index and self.is_precious(self._host.rules.content, key):
            self.waiting = index
            return
        self._destroy(index)

    def handle(self, event: pygame.event.Event) -> bool:
        """Any key or click answers the question; True when nothing else should react to it."""
        index = self.waiting
        if index is None or event.type not in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
            return False
        self.waiting = None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DELETE:
                self._destroy(index)
            return event.key in (pygame.K_DELETE, pygame.K_ESCAPE)
        if event.button == 1 and DESTROY_ZONE.collidepoint(event.pos):
            self._destroy(index)
            return True
        return False

    @staticmethod
    def is_precious(content: ContentRegistry, key: str) -> bool:
        item, parsed = content.item(key), ItemKey.parse(key)
        return bool(item.unique or item.rank or item.trait or parsed.plus or parsed.element)

    def _destroy(self, index: int) -> None:
        self.waiting = None
        self._planner.act(DestroyItemCommand(index))
