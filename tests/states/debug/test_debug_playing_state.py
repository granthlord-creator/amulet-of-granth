"""
Classes or Structs:
    RecordingStates: Minimal StateFactoryProtocol double that records which screen was asked for.

Purpose:
    This module tests the debug arena's playing screen without a real second window.
    Input must be routed by window, and a pending tile pick must take the next game click.
    Leaving or quitting a debug run must never write, overwrite or delete the save file.

Description:
    Real AppServices are built with the dummy video driver, a temporary save path and real assets.
    An OffscreenDebugWindow is injected through the window factory, as the screen allows.
    The save file is pre-filled and its bytes are compared after every exit path.
"""

from __future__ import annotations

import pygame
import pytest

from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.app.game_assets import GameAssets
from aog.commands.command_factory import CommandFactory
from aog.concurrency.task_runner import TaskRunner
from aog.content.character_choice import CharacterChoice
from aog.core.event_bus import EventBus
from aog.persistence.save_repository import SaveRepository
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.states.base_game_state import BaseGameState
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.states.debug.debug_playing_state import DebugPlayingState
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.play_outcome import PlayOutcome
from aog.ui.debug.offscreen_debug_window import OffscreenDebugWindow
from aog.ui.theme import UiTheme

SAVE_BYTES = b'{"untouched": true}'


class RecordingStates:
    def __init__(self) -> None:
        self.asked: list[str] = []

    def __getattr__(self, name: str):
        def make(*args) -> BaseGameState:
            self.asked.append(name)
            return BlankState()

        return make


class BlankState(BaseGameState):
    def handle_event(self, event: pygame.event.Event) -> None:
        """Nothing to do."""

    def update(self, dt: float) -> None:
        """Nothing to do."""

    def draw(self, screen: pygame.Surface) -> None:
        """Nothing to do."""


@pytest.fixture()
def arena_state(kit, tmp_path):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    fonts = FontBook()
    save_path = tmp_path / "save.json"
    save_path.write_bytes(SAVE_BYTES)
    runner = TaskRunner()
    services = AppServices(
        runner=runner,
        bus=EventBus(),
        fonts=fonts,
        theme=UiTheme.build(fonts),
        saves=SaveRepository(save_path),
        options=LaunchOptions(),
    )
    services.install_assets(GameAssets.build(kit.content))
    timeline = ArenaTimelineFactory(kit.rules).create(7, CharacterChoice("warrior", "human"))
    machine, states = GameStateMachine(), RecordingStates()
    windows: list[OffscreenDebugWindow] = []

    def open_window() -> OffscreenDebugWindow:
        windows.append(OffscreenDebugWindow())
        return windows[-1]

    state = DebugPlayingState(services, machine, states, timeline, open_window)
    machine.change(state)
    machine.apply_pending()
    yield state, machine, states, windows, screen, save_path
    runner.shutdown(wait=True)


def frame(state, screen):
    state.update(0.016)
    state.draw(screen)


def test_window_opens_draws_and_closes_without_quitting(arena_state):
    state, machine, states, windows, screen, _ = arena_state
    frame(state, screen)
    assert windows[0].flips == 1
    state.handle_event(pygame.event.Event(pygame.WINDOWCLOSE, window=windows[0]))
    assert windows[0].closed and state.window is None and machine.running
    state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F12, mod=0, unicode=""))
    assert len(windows) == 2 and state.window is windows[1]


def test_debug_window_input_does_not_reach_the_game(arena_state):
    state, _, _, windows, screen, _ = arena_state
    turn = state.session.world.turn
    key = pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" ", window=windows[0]
    )
    state.handle_event(key)
    frame(state, screen)
    assert state.session.world.turn == turn and state.session.timeline.history == []


def test_pick_mode_spawns_on_the_clicked_game_tile(arena_state):
    state, _, _, _, screen, _ = arena_state
    frame(state, screen)
    px, py = state.session.world.player.position.point
    target = (px + 4, py + 1)
    state.debug.begin_pick("goblin")
    pos = None
    for x in range(0, SCREEN_WIDTH, 8):
        for y in range(0, SCREEN_HEIGHT, 8):
            if state.session.camera.screen_to_tile(x, y) == target:
                pos = (x, y)
                break
        if pos:
            break
    assert pos is not None
    state.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    monster = state.session.world.blocker_at(*target)
    assert monster is not None and monster.monster.kind == "goblin"
    assert state.debug.pending is None


def test_debug_runs_never_touch_the_save(arena_state):
    state, machine, states, windows, _, save_path = arena_state
    state.save()
    state.finish(PlayOutcome.QUIT)
    state._services.runner.shutdown(wait=True)
    assert save_path.read_bytes() == SAVE_BYTES
    assert states.asked == ["title"] and windows[0].closed and machine.running


def test_quit_event_quits_without_saving(arena_state):
    state, machine, _, _, _, save_path = arena_state
    state.handle_event(pygame.event.Event(pygame.QUIT))
    state._services.runner.shutdown(wait=True)
    assert not machine.running and save_path.read_bytes() == SAVE_BYTES


def test_a_boss_killed_in_the_arena_prints_a_test_achievement_only(arena_state, kit, capsys):
    state, machine, *_ = arena_state
    world = state.session.world
    boss = kit.spawn(world, "grumhold")
    boss.health.hp = 1
    dx, dy = (b - a for a, b in zip(world.player.position.point, boss.position.point))
    for _ in range(40):
        world.player.health.hp = 30
        state.controller.act(CommandFactory.from_record(["move", dx, dy]))
        if not boss.alive:
            break
    assert not boss.alive
    assert "[Test run] Unlocked: The Troll King Falls" in capsys.readouterr().out
    assert not state._services.achievements.is_unlocked("slay_grumhold")
    machine.close()
    assert machine.current is None
