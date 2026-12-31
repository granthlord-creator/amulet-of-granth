"""
Classes or Structs:
    None (pytest test functions for the practice floor and its way in from the title).

Purpose:
    This module proves that a new player can finish the practice by following the bubbles.
    It checks that falling restarts a room and that a real save is never touched.
    It also checks that New game offers the practice exactly once.

Description:
    The screens are real, with the dummy video driver and a save file in a temporary folder.
    An ObedientPlayer sends real events, and a RecordingStates double notes the next screen.
    Several seeds are played, because fights go differently each time.
"""

from __future__ import annotations

import time

import pygame
import pytest

from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.app.game_assets import GameAssets
from aog.concurrency.task_runner import TaskRunner
from aog.core.event_bus import EventBus
from aog.factories.practice_plan_loader import PracticePlanLoader
from aog.persistence.save_repository import SaveRepository
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.settings.game_settings import GameSettings
from aog.states.game_state_machine import GameStateMachine
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.practice.lessons import LESSONS
from aog.states.practice.practice_playing_state import PracticePlayingState
from aog.states.practice.practice_timeline_factory import PracticeTimelineFactory
from aog.states.title_state import NEW_GAME, PRACTICE, TitleState
from aog.ui.constants import HUD_PLATES
from aog.ui.cue import Cue
from aog.ui.cue_bubble import CueBubble
from aog.ui.practice_offer import LEARN, SKIP
from aog.ui.theme import UiTheme
from obedient_player import ObedientPlayer

SAVE_BYTES = b'{"untouched": true}'
PLAN = PracticePlanLoader().load()
LAST_ROOM = len(PLAN.rooms) - 1


class RecordingStates:
    def __init__(self) -> None:
        self.asked: list[tuple] = []

    def __getattr__(self, name: str):
        def make(*args, **options):
            self.asked.append((name, *options.values()))
            return self

        return make


class StillMachine(GameStateMachine):
    """Never changes the screen, so a test can go on looking at the old one."""

    def change(self, state) -> None:
        self.wanted = state


@pytest.fixture()
def services(kit, tmp_path):
    pygame.init()
    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    fonts, runner = FontBook(), TaskRunner()
    path = tmp_path / "save.json"
    path.write_bytes(SAVE_BYTES)
    made = AppServices(
        runner=runner,
        bus=EventBus(),
        fonts=fonts,
        theme=UiTheme.build(fonts),
        saves=SaveRepository(path),
        options=LaunchOptions(),
    )
    made.install_assets(GameAssets.build(kit.content))
    yield made
    runner.shutdown(wait=True)
    assert path.read_bytes() == SAVE_BYTES


def practice(services, seed=7, first_run=True):
    timeline = PracticeTimelineFactory(services.assets.rules).create(seed, PLAN)
    states = RecordingStates()
    state = PracticePlayingState(services, StillMachine(), states, timeline, PLAN, first_run)
    return state, ObedientPlayer(state, pygame.display.get_surface()), states


@pytest.mark.parametrize("seed", [7, 1, 3])
def test_following_the_bubbles_finishes_the_practice(services, seed):
    state, player, states = practice(services, seed)
    assert player.play(400)
    assert states.asked[-1] == ("character_select",)
    lessons = ("Move", "Pick up", "Wear", "Attack", "Undo", "1 Time Sand", "Hold", "Step off")
    for text in (*lessons, "Hit them all", "Rest", "It can't see", "Sneak out", "Explore", "Go down"):
        assert any(seen.startswith(text) for seen in player.seen), text
    assert "This way" not in player.seen
    assert all(len(text.split()) <= 6 for text in player.seen)


def test_the_menu_entry_leads_back_to_the_title(services):
    state, player, states = practice(services, first_run=False)
    assert player.play(400) and states.asked[-1] == ("title",)


def test_falling_starts_the_same_room_again(services):
    state, player, _ = practice(services)
    while state.guide._scene.room < 2:
        player.play(1)
    here = state.guide._entered.hero.position.point
    player.play(4)
    hero = state.session.world.hero
    hero.health.hp, hero.alive = 0, False
    player.frame()
    world, timeline = state.session.world, state.session.timeline
    assert world.hero.alive and world.hero.position.point == here
    assert world.hero.health.hp == state.session.rules.stats.max_hp(world.hero)
    assert timeline.sand == timeline.max_sand and not timeline.can_rewind()
    assert timeline.dreams == timeline.max_dreams
    assert player.play(400)


def test_resting_fills_the_hero_up_for_one_dream_sand(services):
    state, player, _ = practice(services)
    while not any(text.startswith("Rest") for text in player.seen):
        assert not player.play(1)
    hero, timeline = state.session.world.hero, state.session.timeline
    assert hero.health.hp == state.session.rules.stats.max_hp(hero)
    assert timeline.dreams == timeline.max_dreams - 1
    player.frame()
    assert state.guide.lesson is None and not state.cues()


def test_leaving_never_touches_the_save(services):
    state, _, states = practice(services)
    state.save()
    state.autosave()
    state.finish(PlayOutcome.TITLE)
    assert states.asked == [("title",)]


def test_a_hidden_tab_leaves_the_real_save_alone(services):
    state, _, _ = practice(services)
    state.suspend()
    state.session.world.hero.alive = False
    state.suspend()


def test_the_plan_fits_the_rules(kit):
    assert set(LESSONS) == {key for room in PLAN.rooms for key in room.lessons}
    assert len({len(row) for row in PLAN.rows}) == 1
    timeline = PracticeTimelineFactory(kit.rules).create(7, PLAN)
    world = timeline.world
    walkable = world.game_map.walkable
    assert all(walkable[room.door] for room in PLAN.rooms[1:])
    assert all(walkable[room.middle] for room in PLAN.rooms[:LAST_ROOM])
    assert [m.position.point for m in world.monsters()] == [s.point for s in PLAN.spawns]
    progress, table = world.hero.progression, kit.content.progression.xp_table
    xp = sum(kit.content.monsters[spawn.kind].xp for spawn in PLAN.spawns)
    # A level-up card would interrupt the lessons.
    assert progress.xp + xp * 1.5 < table[progress.level + 1]


def test_bubbles_stay_on_screen_and_off_the_panels():
    bubble = CueBubble(UiTheme.build(FontBook()))
    size = bubble.size(Cue("Hold: see the future", ("peek",)))
    window = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    for x in range(0, SCREEN_WIDTH, 40):
        for y in range(0, SCREEN_HEIGHT, 40):
            target = pygame.Rect(x, y, 32, 32)
            plate, _ = bubble.place(target, size, HUD_PLATES)
            assert window.contains(plate), target
            if target.collidelist(HUD_PLATES) < 0:
                assert not plate.colliderect(target), target


def title(services):
    states = RecordingStates()
    state = TitleState(services, StillMachine(), states)
    state.enter()
    end = time.monotonic() + 10
    while not state.menu.options and time.monotonic() < end:
        state.update(0.02)
        time.sleep(0.005)
    state._saved = None
    return state, states


@pytest.mark.parametrize(
    "answer, screen", [(LEARN, ("practice", True)), (SKIP, ("character_select",))]
)
def test_new_game_offers_the_practice_once(services, answer, screen):
    state, states = title(services)
    state.choose(NEW_GAME)
    assert state.offer.is_open and not states.asked
    state.draw(pygame.display.get_surface())
    keys = [pygame.K_RETURN] if answer == LEARN else [pygame.K_DOWN, pygame.K_RETURN]
    for key in keys:
        state.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode=""))
    assert states.asked == [screen] and not state.offer.is_open
    state.choose(NEW_GAME)
    assert states.asked[-1] == ("character_select",)
    state.choose(PRACTICE)
    assert states.asked[-1] == ("practice", False)


def test_the_answer_outlives_the_visit_and_the_defaults():
    settings = GameSettings()
    settings.practice_offered = True
    settings.restore_defaults(with_pickup=True)
    assert GameSettings.from_record(settings.to_record()).practice_offered
