"""
Classes or Structs:
    None

Purpose:
    This module tests how a player meets a god on the real playing screen.
    Joining needs a clear yes, and the window can always be closed without one.
    The game must also ask once before the deed that the hero's god hates.

Description:
    The playing screen comes from the machine fixture of the screen mode tests.
    An altar is put under the hero, and real key events do the rest.
    The hero's faith and the turn count prove what happened.
"""

from __future__ import annotations

import pygame

from aog.commands.use_item_command import UseItemCommand
from aog.components.faith_component import FaithComponent
from aog.states.playing.playing_state import PlayingState
from aog.ui.faith.altar_view import BUTTON
from aog.world.tile_type import TileType
from tests.states.playing.test_screen_modes import advance, machine, press  # noqa: F401


def standing_on_an_altar(machine) -> PlayingState:  # noqa: F811
    state = advance(machine, PlayingState)
    world = state.session.world
    world.game_map.tiles[world.player.position.point] = TileType.FLOOR
    world.altars[world.player.position.point] = "hush"
    return state


def test_the_altar_opens_closes_and_joins(machine):  # noqa: F811
    state = standing_on_an_altar(machine)
    controller, world = state.controller, state.session.world
    press(state, pygame.K_RETURN)
    assert controller.altar_open and world.turn == 0
    state.draw(pygame.display.get_surface() or pygame.Surface((1280, 720)))
    press(state, pygame.K_ESCAPE)
    assert not controller.altar_open and world.hero.faith is None and not controller.paused
    controller.pray()
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=BUTTON.center)
    state.handle_event(click)
    assert not controller.altar_open
    assert state.session.world.hero.faith.god == "hush" and state.session.world.turn == 1


def test_the_game_asks_once_before_a_hated_deed(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    world = state.session.world
    world.hero.faith = FaithComponent("hush", 40)
    world.identification.learn("scroll_noise")
    cells = world.player.inventory.cells
    index = cells.index(None)
    cells[index] = "scroll_noise"
    assert state.controller.act(UseItemCommand(index))
    assert state.session.world.turn == 0 and world.hero.faith.favour == 40
    assert state.controller.act(UseItemCommand(index))
    assert state.session.world.turn == 1 and state.session.world.hero.faith.favour == 15
