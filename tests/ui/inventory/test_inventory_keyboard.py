"""
Classes or Structs:
    None

Purpose:
    This module tests that the bag can be used without the mouse.
    Letters must always mean the item they are printed on.
    A key that is held down must never do two things.

Description:
    A real InventoryController works on a real PlayerController and world.
    Keys are sent as pygame events, with a release after each one.
    The held key test leaves the release out on purpose.
"""

from __future__ import annotations

import random

import pygame
import pytest

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.settings.game_settings import GameSettings
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.player_controller import PlayerController
from aog.ui.inventory.bag_prompt import BagPrompt
from aog.ui.inventory.constants import SORT_BUTTON
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_layout import InventoryLayout

SIZE = 30


def bag(kit, klass: str = "warrior", *items: str):
    rng = random.Random(1)
    session = GameSession(
        kit.timeline(3, klass), EventBus(), EffectsLayer(rng), ImpactTracker(rng), GameSettings()
    )
    kit.clear_monsters(session.world)
    session.world.player.inventory.cells[:] = [*items] + [None] * (SIZE - len(items))
    pilot = AutoPilot(session, AutoExploreStrategy())
    host = PlayerController(session, pilot, AutoAttackStrategy())
    return session, InventoryController(host, InventoryLayout(SIZE))


def down(controller, key: int, mod: int = 0) -> bool:
    return controller.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod), 0)


def press(controller, *keys: int) -> bool:
    for key in keys:
        stays = down(controller, key)
        controller.handle_event(pygame.event.Event(pygame.KEYUP, key=key, mod=0), 0)
    return stays


def test_letters_wear_drop_and_use(kit):
    session, controller = bag(kit, "warrior", "steel_helm", "potion_might", "iron_mace")
    player = session.world.player
    press(controller, pygame.K_a, pygame.K_w)
    assert player.equipment.slots["helmet"] == "steel_helm"
    press(controller, pygame.K_b, pygame.K_q)
    assert "potion_might" not in player.inventory.cells
    press(controller, pygame.K_c, pygame.K_d)
    assert "iron_mace" in session.world.floor_items.values()


def test_the_closing_key_is_never_a_letter(kit):
    _, controller = bag(kit)
    letters = controller.keyboard.letters
    labels = [letters.label(index) for index in range(SIZE)]
    assert "i" not in labels and labels[:25] == sorted(set(labels) - {""})
    assert not press(controller, pygame.K_i)


def test_arrows_reach_every_slot_and_enter_does_the_usual_thing(kit):
    session, controller = bag(kit, "warrior", "steel_helm")
    press(controller, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_RETURN)
    worn = session.world.player.equipment
    assert worn.slots["helmet"] == "steel_helm"
    seen, keys = set(), (pygame.K_LEFT, pygame.K_UP, pygame.K_DOWN, pygame.K_RIGHT)
    rng = random.Random(2)
    for _ in range(3000):
        press(controller, rng.choice(keys))
        seen.add(controller.layout.hit(controller.keyboard.pointer.pos))
    assert len(seen) == SIZE + 12 + 2 + 1, "cells, slots, second set and the Sort button"


def test_enter_on_the_sort_button_sorts(kit):
    session, controller = bag(kit, "warrior", None, None, "potion_might", "steel_helm")
    press(controller, pygame.K_RIGHT, pygame.K_UP)
    assert controller.keyboard.pointer.pos == SORT_BUTTON.center
    press(controller, pygame.K_RETURN)
    assert session.world.player.inventory.cells[:3] == ["steel_helm", "potion_might", None]

def test_a_held_key_opens_the_menu_and_nothing_more(kit):
    session, controller = bag(kit, "warrior", *["iron_mace"] * 4)
    for _ in range(5):
        down(controller, pygame.K_d)
    assert controller.keyboard.menu is not None and not session.world.floor_items.get(
        session.world.player.position.point
    )
    assert press(controller, pygame.K_ESCAPE) and controller.keyboard.menu is None
    assert not press(controller, pygame.K_ESCAPE)


def test_a_question_takes_only_fitting_items_and_closes(kit):
    session, controller = bag(kit, "warrior", "steel_helm", "potion_might")
    keyboard = controller.keyboard
    assert keyboard.ask(BagPrompt.DRINK, 0)
    assert press(controller, pygame.K_a) and session.world.turn == 0
    assert not press(controller, pygame.K_b)
    assert "potion_might" not in session.world.player.inventory.cells
    assert not keyboard.ask(BagPrompt.READ, 0) and keyboard.prompt is None


def test_a_scroll_takes_its_target_from_the_keyboard(kit):
    session, controller = bag(kit, "warrior", "scroll_identify", "potion_might")
    session.world.identification.learn("scroll_identify")
    press(controller, pygame.K_a, pygame.K_r)
    assert controller.pick_for == 0
    press(controller, pygame.K_b)
    assert controller.pick_for is None and controller.is_known("potion_might")


def test_precious_gear_still_asks_before_it_is_destroyed(kit):
    session, controller = bag(kit, "warrior", "iron_sword+1")
    cells = session.world.player.inventory.cells
    press(controller, pygame.K_a, pygame.K_x)
    assert cells[0] and controller.guard.waiting == 0
    press(controller, pygame.K_DELETE)
    assert cells[0] is None


@pytest.mark.parametrize("letter, hand", [(pygame.K_o, "hand2"), (pygame.K_s, None)])
def test_weapons_go_to_the_other_hand_or_the_second_set(kit, letter, hand):
    session, controller = bag(kit, "warrior", "iron_dagger")
    worn = session.world.player.equipment
    worn.slots.clear()
    worn.spare.clear()
    press(controller, pygame.K_a, letter)
    assert (worn.slots.get(hand) if hand else worn.spare.get("hand1")) == "iron_dagger"
