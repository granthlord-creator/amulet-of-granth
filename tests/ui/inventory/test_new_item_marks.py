"""
Classes or Structs:
    None

Purpose:
    This module tests the sign on items the player has not looked at.
    A sign must appear for real news and leave once it was seen.
    Rewinding a pickup must also take the sign off the bag button.

Description:
    A real EventBus sends the pickups to NewItemMarks.
    The bag is a plain list that each test changes by hand.
    The InventoryController test points the mouse at a cell of a real bag.
"""

from __future__ import annotations

from types import SimpleNamespace

import pygame

from aog.core.event_bus import EventBus
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_layout import InventoryLayout
from aog.ui.inventory.new_item_marks import NewItemMarks


def test_only_real_news_is_marked():
    bus, cells = EventBus(), ["potion_haste", "arrows*30", None]
    marks = NewItemMarks(bus, lambda: cells)
    assert not marks.waiting and not marks.is_new(None)
    bus.publish(ItemPickedUpEvent(1, "arrows*10"))
    assert not marks.waiting, "ten arrows joined the older stack"
    bus.publish(ItemPickedUpEvent(1, "potion_haste"))
    assert marks.waiting and marks.is_new("potion_haste")
    cells[0] = None
    assert not marks.waiting, "a rewind took it out of the bag again"
    cells[2] = "potion_haste"
    marks.clear()
    assert not marks.waiting


def test_pointing_at_an_item_takes_its_sign_away(kit):
    bus, timeline = EventBus(), kit.timeline(3)
    cells = timeline.world.player.inventory.cells
    cells[:2] = ["potion_haste", "scroll_fog"]
    marks, layout = NewItemMarks(bus, lambda: cells), InventoryLayout(len(cells))
    host = SimpleNamespace(world=timeline.world, rules=timeline.rules)
    controller = InventoryController(host, layout, marks=marks)
    for key in cells[:2]:
        bus.publish(ItemPickedUpEvent(1, key))
    place = layout.bag_rect(0).center
    controller.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=place), 0)
    assert not marks.is_new("potion_haste") and marks.is_new("scroll_fog")
