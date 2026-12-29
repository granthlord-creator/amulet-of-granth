"""
Classes or Structs:
    None

Purpose:
    This module tests everything that keeps a player from losing a run.
    Every new floor is saved, a failed save is reported and the explored map comes back.
    A new game asks first when another hero is still waiting.


Description:
    Tests drive the real screens through the state machine with a save file in a temporary folder.
    The launch options leave testing mode, because test runs never save by themselves.
    A repository that raises plays the full disk.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pygame
import pytest
from test_screen_modes import advance, machine, press  # noqa: F401

from aog.content.character_choice import CharacterChoice
from aog.persistence.save_summary import SaveSummary
from aog.states.character_select_state import CharacterSelectState
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.playing_state import PlayingState
from aog.states.playing.run_saver import WARNING
from aog.states.title_state import CONTINUE, NEW_GAME, TitleState
from aog.ui.new_game_warning import NewGameWarning


@pytest.fixture
def play(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    services = state._services
    services.options = replace(services.options, max_frames=None)
    return state


def settle(state):
    """Let every running save finish and be noticed."""
    for handle in list(state._saver._pending):
        handle.wait(10)
    state.update(0.01)


def go_down(state):
    world = state.session.world
    spots = np.argwhere(world.game_map.tiles == 3)
    world.player.position.move_to(*(int(v) for v in spots[0]))
    state.controller.take_stairs()


def test_every_new_floor_is_saved(play):
    saves = play._services.saves
    assert not saves.has_valid_save()
    go_down(play)
    settle(play)
    assert play.session.world.floor == 2 and saves.summary().floor == 2
    assert play._saver.sign_left > 0
    play.draw(pygame.Surface((1280, 720)))


def test_automatic_tests_leave_the_save_alone(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    go_down(state)
    settle(state)
    assert not state._services.saves.path.exists()


def test_a_failed_save_is_reported_and_keeps_the_run_open(machine, play, monkeypatch):  # noqa: F811
    def full_disk(*args):
        raise OSError("disk full")

    monkeypatch.setattr(play._services.saves, "write", full_disk)
    go_down(play)
    settle(play)
    assert play.session.banner.text == WARNING and play._saver.sign_left == 0
    play.session.banner.show("", 0)
    play.finish(PlayOutcome.TITLE)
    play._leaving.wait(10)
    play.update(0.01)
    machine.apply_pending()
    assert machine.current is play and play._leaving is None
    assert play.session.banner.text == WARNING


def test_continuing_remembers_the_map(machine, play):  # noqa: F811
    play.session.explored[:7, :5] = True
    play.session.exploration.seen_items(1).add((3, 3))
    before = play.session.explored.copy()
    play.finish(PlayOutcome.TITLE)
    title = advance(machine, TitleState)
    while not title.menu.options:
        title.update(0.01)
    title.choose(CONTINUE)
    again = advance(machine, PlayingState)
    assert again is not play and np.array_equal(again.session.explored, before)
    assert again.session.exploration.seen_items(1) == {(3, 3)}


def test_a_new_game_asks_before_it_replaces_a_hero(machine, play):  # noqa: F811
    play._services.settings.settings.practice_offered = True
    play.finish(PlayOutcome.TITLE)
    title = advance(machine, TitleState)
    while not title.menu.options:
        title.update(0.01)
    title.choose(NEW_GAME)
    machine.apply_pending()
    assert machine.current is title and title.warning.is_open
    title.draw(pygame.Surface((1280, 720)))
    press(title, pygame.K_RETURN)
    assert not title.warning.is_open and machine.current is title
    title.choose(NEW_GAME)
    press(title, pygame.K_ESCAPE)
    machine.apply_pending()
    assert not title.warning.is_open and machine.current is title
    title.choose(NEW_GAME)
    press(title, pygame.K_DOWN)
    press(title, pygame.K_RETURN)
    advance(machine, CharacterSelectState)
    assert title._services.saves.has_valid_save()


def test_a_new_game_starts_at_once_without_a_save(machine, play):  # noqa: F811
    play._services.settings.settings.practice_offered = True
    play.finish(PlayOutcome.FINISHED)
    title = advance(machine, TitleState)
    title.update(0.01)
    while not title.menu.options:
        title.update(0.01)
    title.choose(NEW_GAME)
    advance(machine, CharacterSelectState)


def test_the_warning_names_the_hero(kit):
    elf = CharacterChoice("monk", "high_elf")
    hero = SaveSummary(elf, 14, 18)
    assert NewGameWarning.describe(hero, kit.content) == "Elf Monk, level 14, Crypts 3"


def test_the_same_hero_starts_again_in_a_new_dungeon(machine, play):  # noqa: F811
    old = play.session.timeline
    old.choice = CharacterChoice("monk", "orc", sands_revive=True, name="Grumbold")
    again = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=pygame.KMOD_LSHIFT)
    play.handle_event(again)
    assert play._leaving is None  # nothing happens to a hero who still lives
    old.world.hero.alive = False
    play.handle_event(again)
    while machine.current is play:
        play.update(0.01)
        machine.apply_pending()
    fresh = advance(machine, PlayingState)
    assert fresh.session.timeline.choice == old.choice
    assert fresh.session.timeline.seed != old.seed and fresh.session.world.turn == 0
    fresh._services.runner.shutdown(wait=True)
    assert fresh._services.saves.summary().choice == old.choice
