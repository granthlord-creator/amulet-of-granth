"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the two class powers that live in the bag screen.
    A Warrior fills the second weapon set there, and an Alchemist pours potions.
    Both must stay invisible to everybody else.

Description:
    A real GameSession supplies the world, and clicks are sent as pygame events.
    Rectangles come from the layout itself, so moving a slot doesn't break the tests.
    The dummy video driver draws into memory only.
"""

from __future__ import annotations

import random

import pygame

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.settings.game_settings import GameSettings
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController
from aog.ui.inventory.constants import DESTROY_ZONE, DROP_ZONE
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_layout import InventoryLayout
from aog.ui.inventory.pour_menu import POUR, PourMenu

BAG_SIZE = 16


def bag(kit, klass: str):
    pygame.init()
    rng = random.Random(1)
    effects, impact = EffectsLayer(rng), ImpactTracker(rng)
    session = GameSession(kit.timeline(3, klass), EventBus(), effects, impact, GameSettings())
    kit.clear_monsters(session.world)
    pilot = AutoPilot(session, AutoExploreStrategy())
    return session, InventoryController(
        PlayerController(session, pilot, AutoAttackStrategy()), InventoryLayout(BAG_SIZE)
    )


def mouse(controller, kind: int, pos, now: int) -> None:
    fields = {"pos": pos} if kind == pygame.MOUSEMOTION else {"pos": pos, "button": 1}
    controller.handle_event(pygame.event.Event(kind, fields), now)


def drag(controller, start, end) -> None:
    mouse(controller, pygame.MOUSEBUTTONDOWN, start, 1000)
    mouse(controller, pygame.MOUSEMOTION, end, 1100)
    mouse(controller, pygame.MOUSEBUTTONUP, end, 1200)


def test_a_sword_dragged_to_the_second_set_stays_there(kit):
    for klass, works in (("warrior", True), ("berserker", False)):
        session, controller = bag(kit, klass)
        index = kit.put(session.world, "iron_sword")
        slot = InventoryLayout.slot_rect("spare1").center
        drag(controller, InventoryLayout.bag_rect(index).center, slot)
        spare = session.world.player.equipment.spare
        assert (spare.get("hand1") == "iron_sword") == works


def test_one_click_on_a_potion_offers_pouring(kit):
    for klass, works in (("alchemist", True), ("warrior", False)):
        session, controller = bag(kit, klass)
        index = kit.put(session.world, "potion_might")
        place = InventoryLayout.bag_rect(index).center
        mouse(controller, pygame.MOUSEBUTTONDOWN, place, 1000)
        mouse(controller, pygame.MOUSEBUTTONUP, place, 1010)
        assert (controller.menu_for == index) == works
        mouse(controller, pygame.MOUSEBUTTONDOWN, PourMenu.buttons(index)[POUR].center, 5000)
        assert (session.world.player.craft.brew == "potion_might") == works


def test_no_click_drinks_a_potion_by_accident(kit):
    session, controller = bag(kit, "alchemist")
    index = kit.put(session.world, "potion_poison")
    place = InventoryLayout.bag_rect(index).center
    right = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=place, button=3)
    controller.handle_event(right, 1000)
    assert controller.menu_for == index
    assert session.world.player.inventory.cells[index] == "potion_poison"


def test_shift_click_drops_the_whole_stack(kit, monkeypatch):
    session, controller = bag(kit, "warrior")
    index = kit.put(session.world, "potion_might*3")
    monkeypatch.setattr(pygame.key, "get_mods", lambda: pygame.KMOD_LSHIFT)
    mouse(controller, pygame.MOUSEBUTTONDOWN, InventoryLayout.bag_rect(index).center, 1000)
    assert session.world.player.inventory.cells[index] is None
    assert "potion_might*3" in session.world.floor_items.values()


def test_junk_goes_at_once_and_good_gear_asks_first(kit):
    session, controller = bag(kit, "warrior")
    cells, floor = session.world.player.inventory.cells, dict(session.world.floor_items)
    junk, good = kit.put(session.world, "iron_dagger"), kit.put(session.world, "iron_sword+1")
    drag(controller, InventoryLayout.bag_rect(junk).center, DESTROY_ZONE.center)
    assert cells[junk] is None and controller.guard.waiting is None
    drag(controller, InventoryLayout.bag_rect(good).center, DESTROY_ZONE.center)
    assert cells[good] and controller.guard.waiting == good
    mouse(controller, pygame.MOUSEBUTTONDOWN, DROP_ZONE.center, 5000)
    assert cells[good] and controller.guard.waiting is None
    mouse(controller, pygame.MOUSEBUTTONDOWN, DESTROY_ZONE.center, 6000)
    assert cells[good]
    drag(controller, InventoryLayout.bag_rect(good).center, DESTROY_ZONE.center)
    mouse(controller, pygame.MOUSEBUTTONDOWN, DESTROY_ZONE.center, 9000)
    assert cells[good] is None and session.world.floor_items == floor


def test_delete_destroys_what_the_mouse_points_at_but_nothing_worn(kit):
    session, controller = bag(kit, "warrior")
    player = session.world.player
    index = kit.put(session.world, "scroll_fog*2")
    press = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DELETE})
    mouse(controller, pygame.MOUSEMOTION, InventoryLayout.slot_rect("hand1").center, 1000)
    controller.handle_event(press, 1010)
    assert player.equipment.slots["hand1"]
    mouse(controller, pygame.MOUSEMOTION, InventoryLayout.bag_rect(index).center, 1100)
    controller.handle_event(press, 1110)
    assert player.inventory.cells[index] is None
