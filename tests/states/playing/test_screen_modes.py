"""
Classes or Structs:
    None

Purpose:
    This module tests pausing, help and panel clicks on the real playing screen.
    Escape must never close the game by itself, and leaving must keep the save.
    Nothing may happen in the run while a menu covers it.

Description:
    A real playing state is started with a temporary save folder and fed key events.
    The turn count proves whether the run moved.
    Leaving to the title waits for the background save and then expects Continue.
"""

from __future__ import annotations

import time

import pygame
import pytest

from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.concurrency.task_runner import TaskRunner
from aog.core.event_bus import EventBus
from aog.persistence.save_repository import SaveRepository
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.playing_state import PlayingState
from aog.states.state_factory import StateFactory
from aog.states.title_state import CONTINUE, TitleState
from aog.ui.constants import LOG_PLATE
from aog.ui.pause_menu import TITLE
from aog.ui.theme import UiTheme


def advance(machine, kind, limit=20.0):
    """Run frames until the wanted screen is active."""
    end = time.monotonic() + limit
    while time.monotonic() < end:
        machine.apply_pending()
        machine.current.update(1 / 60)
        if isinstance(machine.current, kind):
            return machine.current
        time.sleep(0.002)
    raise AssertionError(f"never reached {kind.__name__}")


def press(state, key):
    state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0))
    state.handle_event(pygame.event.Event(pygame.KEYUP, key=key, mod=0))


@pytest.fixture
def machine(tmp_path):
    fonts = FontBook()
    services = AppServices(
        runner=TaskRunner(),
        bus=EventBus(),
        fonts=fonts,
        theme=UiTheme.build(fonts),
        saves=SaveRepository(tmp_path / "save.json"),
        options=LaunchOptions(seed=3, max_frames=1),
    )
    machine = GameStateMachine()
    machine.change(StateFactory(services, machine).boot())
    yield machine
    services.runner.shutdown(wait=True)


def test_menus_hold_the_run_and_leaving_keeps_the_save(machine):
    state = advance(machine, PlayingState)
    world = state.session.world
    press(state, pygame.K_ESCAPE)
    assert state.controller.paused and machine.running
    press(state, pygame.K_PERIOD)
    press(state, pygame.K_ESCAPE)
    assert not state.controller.paused and world.turn == 0

    press(state, pygame.K_F1)
    press(state, pygame.K_PERIOD)
    assert not state.controller.show_help and world.turn == 0

    state.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=LOG_PLATE.center)
    )
    assert not state.controller.autopilot.path
    press(state, pygame.K_PERIOD)
    assert state.session.world.turn == 1

    press(state, pygame.K_ESCAPE)
    menu = state.view.pause.menu
    menu.selected = menu.options.index(TITLE)
    press(state, pygame.K_RETURN)
    title = advance(machine, TitleState)
    end = time.monotonic() + 5
    while not title.menu.options and time.monotonic() < end:
        title.update(1 / 60)
    assert title.menu.options[0] == CONTINUE


def test_opening_the_bag_releases_a_held_peek(machine):
    state = advance(machine, PlayingState)
    state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB, mod=0))
    assert state.controller.peek_active
    press(state, pygame.K_i)
    assert state.controller.inventory_open and not state.controller.peek_active


def test_a_level_up_waits_for_a_stat_to_be_chosen(machine):
    pygame.init()
    state = advance(machine, PlayingState)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    world = state.session.world
    world.stat_points = 2
    before = world.player.progression.stats["int"]
    state.draw(screen)
    press(state, pygame.K_4)
    assert world.stat_points == 2, "a key held in a fight must not choose at once"
    for left in (1, 0):
        state.stat_overlay._shown_at = -10_000
        press(state, pygame.K_PERIOD)
        assert state.session.world.turn == 0
        press(state, pygame.K_4)
        assert state.session.world.stat_points == left
        state.draw(screen)
    assert state.session.world.player.progression.stats["int"] == before + 2
    press(state, pygame.K_PERIOD)
    assert state.session.world.turn == 1
