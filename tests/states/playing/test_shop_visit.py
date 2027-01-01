"""
Classes or Structs:
    None

Purpose:
    This module tests the way to a merchant and the window of the shop.
    Keys and mouse have to reach the same purchase.
    A Time Sand must never be bought with a single press.

Description:
    The tests run the real playing screen with a shop beside or near the hero.
    Events go through the screen's own modes, as they do in the game.
    Every test uses a temporary folder for saves.
"""

from __future__ import annotations

import random

import pygame
import pytest

from aog.ecs.shop import Shop
from aog.states.playing.playing_state import PlayingState
from aog.ui.shop.shop_view import BUTTON, DETAILS, LINE, WINDOW, ShopView
from tests.states.playing.test_screen_modes import advance, machine, press  # noqa: F401

GOODS = ("iron_sword", "potion_healing", "time_sand")


@pytest.fixture
def state(machine, kit) -> PlayingState:  # noqa: F811
    state = advance(machine, PlayingState)
    world = state.session.world
    kit.clear_monsters(world)
    world.gold, world.gold_piles = 300, {}
    x, y = world.player.position.point
    wall = next(
        (x + dx, y + dy)
        for reach in range(1, 12)
        for dx in range(-reach, reach + 1)
        for dy in range(-reach, 0)
        if world.game_map.in_bounds(x + dx, y + dy)
        and not world.game_map.walkable[x + dx, y + dy]
        and world.game_map.walkable[x + dx, y + dy + 1]
    )
    world.shops = {wall: Shop("variety", GOODS)}
    state.session.explored[:] = True
    return state


def merchant(state: PlayingState) -> tuple[int, int]:
    return next(iter(state.session.world.shops))


def stand_in_front(state: PlayingState) -> None:
    x, y = merchant(state)
    state.session.world.player.position.move_to(x, y + 1)


def click(state: PlayingState, pos: tuple[int, int]) -> None:
    state.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))


def test_a_click_walks_over_and_opens_the_window(state):
    x, y = merchant(state)
    state.controller.click_tile((x, y))
    for _ in range(200):
        state.update(0.05)
        if state.controller.shop.spot:
            break
    assert state.controller.shop.spot == (x, y)
    assert state.session.world.player.position.point == (x, y + 1)
    assert state.mode is state._shop


def test_walking_into_the_merchant_trades_and_keys_buy(state):
    stand_in_front(state)
    turn = state.session.world.turn
    press(state, pygame.K_UP)
    assert state.mode is state._shop and state.session.world.turn == turn
    press(state, pygame.K_RETURN)
    world = state.session.world
    assert world.gold == 240 and "iron_sword" in world.player.inventory.cells
    press(state, pygame.K_RETURN)  # the place is empty now
    assert state.session.world.gold == 240
    press(state, pygame.K_ESCAPE)
    assert state.mode is state._field


def test_the_mouse_chooses_first_and_buys_with_the_button(state):
    stand_in_front(state)
    press(state, pygame.K_RETURN)
    click(state, ShopView.row(1).center)
    assert state.session.world.gold == 300
    click(state, BUTTON.center)
    assert state.session.world.gold == 240
    click(state, (WINDOW.right + 40, WINDOW.centery))
    assert state.mode is state._shop


def test_a_time_sand_asks_twice_and_only_when_there_is_room(state):
    stand_in_front(state)
    press(state, pygame.K_RETURN)
    press(state, pygame.K_UP)  # from the first place to the last
    press(state, pygame.K_RETURN)
    assert state.session.world.gold == 300
    assert state.controller.shop.refusal(2) == "You can't hold another Time Sand"
    state.session.timeline.owned_sand = 1
    press(state, pygame.K_RETURN)
    assert state.session.world.gold == 300
    press(state, pygame.K_UP)
    press(state, pygame.K_DOWN)  # looking elsewhere takes the answer back
    press(state, pygame.K_RETURN)
    assert state.session.world.gold == 300
    press(state, pygame.K_RETURN)
    assert state.session.world.gold == 180 and state.session.timeline.owned_sand == 2


def test_the_travel_list_says_what_the_purse_can_pay_for(state):
    state.session.world.gold = 100
    state.controller.open_travel()
    place = state.controller.known_floors[0].places[-1]
    assert place.label == "Variety" and place.reachable
    assert place.about == "Variety shop: you can afford 2 of its 3 goods"


def test_every_description_fits_the_window(state, kit):
    """A cut-off description would hide what an expensive piece does."""
    view, stocker = state.view.shop, kit.rules.floors._founder._stocker
    hud = state.view.hud_state(state.session, state.controller, None, 0.0)
    text, rng = view._theme.text, random.Random(5)
    for turn in range(60):
        kind = kit.content.shops.kinds[("weapon", "armour", "trinket", "book")[turn % 4]]
        hero = state.session.world.hero
        for key in stocker.stock(kind, rng.choice((4, 9, 14, 20, 24)), hero, rng).goods:
            rows = view.detail_rows(hud, key)
            assert max(y for _, (_, y), _ in rows) + LINE <= DETAILS.bottom, key
            assert all(x + text.fonts.width(row, 22) <= WINDOW.right for row, (x, _), _ in rows)
