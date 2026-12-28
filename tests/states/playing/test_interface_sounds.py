"""
Classes or Structs:
    None

Purpose:
    This module checks that buttons and panels answer the player with a sound.
    Every way of opening or closing a panel must click exactly once.
    Refused actions must knock instead of staying silent.

Description:
    The tests drive a real PlayingState with key events and read the NullAudioService log.
    The audio log is cleared before each step, so each assertion covers one key press.
    No sound device is needed because nothing is really played.
"""

from __future__ import annotations

import pygame
import pytest

from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.app.game_assets import GameAssets
from aog.audio.sound_cue import SoundCue
from aog.concurrency.task_runner import TaskRunner
from aog.core.event_bus import EventBus
from aog.persistence.save_repository import SaveRepository
from aog.rendering.font_book import FontBook
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.playing_state import PlayingState
from aog.states.state_factory import StateFactory
from aog.ui.theme import UiTheme


@pytest.fixture
def state(tmp_path, kit):
    pygame.init()  # the bag asks whether Shift is held
    fonts = FontBook()
    services = AppServices(
        runner=TaskRunner(),
        bus=EventBus(),
        fonts=fonts,
        theme=UiTheme.build(fonts),
        saves=SaveRepository(tmp_path / "save.json"),
        options=LaunchOptions(seed=3, max_frames=1),
    )
    services.install_assets(GameAssets.build(kit.content))
    machine = GameStateMachine()
    yield PlayingState(services, machine, StateFactory(services, machine), kit.timeline(3))
    services.runner.shutdown(wait=True)


def heard(state, key):
    played = state._services.audio.played
    played.clear()
    state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0))
    return list(played)


@pytest.mark.parametrize("key", [pygame.K_i, pygame.K_m, pygame.K_F1, pygame.K_ESCAPE])
def test_panels_click_open_and_closed(state, key) -> None:
    assert heard(state, key) == [SoundCue.UI_PRESS]
    assert heard(state, pygame.K_ESCAPE) == [SoundCue.UI_BACK]


def test_pause_menu_moves_and_confirms_with_one_sound_each(state) -> None:
    heard(state, pygame.K_ESCAPE)
    assert heard(state, pygame.K_DOWN) == [SoundCue.UI_MOVE]
    assert heard(state, pygame.K_UP) == [SoundCue.UI_MOVE]
    assert heard(state, pygame.K_RETURN) == [SoundCue.UI_PRESS]


def test_refused_action_knocks(state) -> None:
    state.session.world.floor_items.clear()
    state.controller.pick_up()
    assert state._services.audio.played[-1] is SoundCue.UI_DENIED


def test_grabbing_an_item_in_the_bag_is_heard(state, kit) -> None:
    index = kit.put(state.session.world, "iron_mace")
    heard(state, pygame.K_i)
    pos = state.inventory.layout.bag_rect(index).center
    state._services.audio.played.clear()
    state.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    assert state._services.audio.played == [SoundCue.TAKE_BLUNT]
