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
from aog.ui.inventory.constants import SORT_BUTTON
from aog.ui.pause_menu import SETTINGS, TITLE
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
    pygame.init()  # the screens read the mouse, whichever test runs first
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


def test_a_question_opens_the_bag_and_the_answer_closes_it(machine):
    state = advance(machine, PlayingState)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    cells = state.session.world.player.inventory.cells
    cells[:3] = ["steel_helm", "potion_haste", None]

    def shift(key):
        state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=pygame.KMOD_LSHIFT))
        state.handle_event(pygame.event.Event(pygame.KEYUP, key=key, mod=pygame.KMOD_LSHIFT))

    shift(pygame.K_w)
    state.draw(screen)
    assert state.controller.inventory_open and state.session.world.turn == 0
    press(state, pygame.K_a)
    assert not state.controller.inventory_open and state.inventory.keyboard.prompt is None
    assert state.session.world.player.equipment.slots["helmet"] == "steel_helm"
    shift(pygame.K_r)
    assert not state.controller.inventory_open, "there is nothing to read"
    press(state, pygame.K_x)
    state.draw(screen)
    assert state.controller.looking
    press(state, pygame.K_ESCAPE)
    assert not state.controller.looking and not state.controller.paused


def test_the_spellbook_takes_letters_and_arrows(machine):
    state = advance(machine, PlayingState)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    book = state.session.world.player.spellbook
    for key in list(state.session.rules.content.spells)[:3]:
        book.learn(key)
    press(state, pygame.K_m)
    state.draw(screen)
    first = state.spellbook._spells[0].spell_key
    for key in (pygame.K_a, pygame.K_RETURN):
        before = first in state.session.world.player.spellbook.memorized
        press(state, key)
        assert (first in state.session.world.player.spellbook.memorized) != before
    press(state, pygame.K_DOWN)
    state.draw(screen)
    press(state, pygame.K_m)
    assert not state.controller.spellbook_open and state.spellbook.pointer.pos is None


def test_escape_closes_every_open_window(machine):
    state = advance(machine, PlayingState)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    state.session.world.player.inventory.cells[0] = "potion_haste"
    for key in (pygame.K_i, pygame.K_m, pygame.K_v, pygame.K_x, pygame.K_F1):
        press(state, key)
        state.draw(screen)
        assert state.mode is not state._field
        press(state, pygame.K_ESCAPE)
        assert state.mode is state._field, pygame.key.name(key)
    press(state, pygame.K_i)
    press(state, pygame.K_a)
    press(state, pygame.K_ESCAPE)
    assert state.mode is state._bag, "the first Escape only closes the item's menu"
    press(state, pygame.K_ESCAPE)
    assert state.mode is state._field
    press(state, pygame.K_ESCAPE)
    state.controller.settings_open = True
    for mode in (state._pause, state._field):
        press(state, pygame.K_ESCAPE)
        assert state.mode is mode


def test_closing_the_bag_ends_the_news(machine):
    state = advance(machine, PlayingState)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    world = state.session.world
    world.floor_items[world.player.position.point] = "potion_haste"
    press(state, pygame.K_g)
    assert state.inventory.marks.waiting
    state.draw(screen)
    press(state, pygame.K_i)
    state.draw(screen)
    press(state, pygame.K_i)
    assert not state.controller.inventory_open and not state.inventory.marks.waiting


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


def test_a_level_up_waits_for_a_talent_to_be_chosen(machine):
    pygame.init()
    state = advance(machine, PlayingState)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    state.controller.use_slot("closed:5")
    progression = state.session.world.player.progression
    if not state.session.world.content.path(progression.class_key).steps:
        progression.class_key = "warrior"
    progression.level = 10
    for key, pressed in (("lunge", pygame.K_2), ("swift_fate", pygame.K_2), ("rhythm", pygame.K_1)):
        state.draw(screen)
        press(state, pygame.K_PERIOD)
        assert state.session.world.turn == 0
        state.talent_overlay._shown_at = -10_000
        press(state, pressed)
        assert state.session.world.player.progression.talents[-1] == key
    state.draw(screen)
    press(state, pygame.K_PERIOD)
    assert state.session.world.turn == 1


def test_the_large_map_opens_closes_and_travels(machine):
    state = advance(machine, PlayingState)
    press(state, pygame.K_v)
    assert state.controller.map_open and state.session.world.turn == 0
    state.draw(pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)))
    press(state, pygame.K_ESCAPE)
    assert not state.controller.map_open and not state.controller.paused

    world, explored = state.session.world, state.session.explored
    here = world.player.position.point
    goals = [
        (int(x), int(y))
        for x, y in zip(*(explored & world.game_map.walkable).nonzero())
        if len(state.controller.travel.path_to((int(x), int(y)))) >= 2
    ]
    assert goals and here not in goals
    layout = state.view.minimap.layout(world)
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=layout.center(goals[0]))
    state.handle_event(click)
    assert state.controller.autopilot.path


def test_labels_show_only_while_alt_is_held_and_never_stop_a_walk(machine):
    state = advance(machine, PlayingState)
    controller = state.controller
    controller.autopilot.exploring = True
    state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LALT, mod=0))
    assert controller.labels_held and controller.autopilot.exploring
    state.draw(pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)))
    state.handle_event(pygame.event.Event(pygame.KEYUP, key=pygame.K_LALT, mod=0))
    assert not controller.labels_held


def test_sort_button_and_used_item_name_work_with_the_bag_open(machine):
    state = advance(machine, PlayingState)
    cells = state.session.world.player.inventory.cells
    cells[:] = [None] * len(cells)
    cells[5], cells[9] = "potion_haste", "hide_boots"
    press(state, pygame.K_i)
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=SORT_BUTTON.center)
    state.handle_event(click)
    assert cells[:3] == ["hide_boots", "potion_haste", None]
    state.inventory.use(1)
    notice = state.session.notice
    assert state.controller.inventory_open and notice.visible
    assert notice.name == state.session.rules.content.item("potion_haste").name
    state.draw(pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)))
    state.session.notice.update(10)
    assert not notice.visible


def test_settings_open_from_the_pause_menu_and_take_effect(machine):
    state = advance(machine, PlayingState)
    services, surface = state._services, pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    press(state, pygame.K_ESCAPE)
    state.view.pause.menu.selected = state.view.pause.menu.options.index(SETTINGS)
    press(state, pygame.K_RETURN)
    assert state.controller.settings_open
    press(state, pygame.K_LEFT)
    assert services.audio.volumes == (0.9, 1.0, 1.0)
    settings = services.settings.settings
    settings.large_text, settings.screen_shake = True, False
    settings.keys.rebind("bag", pygame.K_x)
    services.settings.changed()
    assert services.theme.reading.large
    state.draw(surface)
    press(state, pygame.K_ESCAPE)
    assert state.controller.paused and not state.controller.settings_open
    press(state, pygame.K_ESCAPE)
    press(state, pygame.K_x)
    assert state.controller.inventory_open
    state.draw(surface)
    press(state, pygame.K_x)
    assert not state.controller.inventory_open


def test_a_hidden_tab_saves_a_living_run_and_forgets_a_dead_one(machine):
    state = advance(machine, PlayingState)
    saves = state._services.saves
    press(state, pygame.K_PERIOD)
    state.suspend()
    end = time.monotonic() + 5
    while not saves.has_valid_save() and time.monotonic() < end:
        time.sleep(0.002)
    assert saves.has_valid_save()
    press(state, pygame.K_PERIOD)
    assert state.session.world.turn == 2, "the run goes on after the tab comes back"
    state.session.world.player.alive = False
    state.suspend()
    while saves.has_valid_save() and time.monotonic() < end:
        time.sleep(0.002)
    assert not saves.has_valid_save()
