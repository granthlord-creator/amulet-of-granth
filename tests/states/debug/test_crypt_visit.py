"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the short way into the Crypts for ready-made heroes.
    Every hero must wear real gear and stand on the first Crypts floor.
    Such a visit must behave like a real run and never touch the save file.

Description:
    CryptVisitFactory is used directly for the world, with the shared GameKit rules.
    One test walks through the real menus with a StateFactory and a TaskRunner.
    The dummy video driver draws into memory only.
"""

from __future__ import annotations

import time

import pygame
import pytest

from aog.app.app_config import LaunchOptions
from aog.app.app_services import AppServices
from aog.concurrency.task_runner import TaskRunner
from aog.core.event_bus import EventBus
from aog.core.item_key import ItemKey
from aog.factories.ready_hero_loader import ReadyHeroLoader
from aog.persistence.save_repository import SaveRepository
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.states.debug.crypt_visit_factory import CryptVisitFactory
from aog.states.debug.debug_playing_state import DebugPlayingState
from aog.states.game_state_machine import GameStateMachine
from aog.states.state_factory import StateFactory
from aog.states.title_state import CRYPTS, TitleState
from aog.systems.bosses.boss_rules import BossRules
from aog.timeline.world_fingerprint import WorldFingerprint
from aog.ui.theme import UiTheme

HEROES = ReadyHeroLoader().load()


@pytest.mark.parametrize("hero", HEROES, ids=lambda h: h.key)
def test_a_hero_stands_in_the_crypts_ready_to_play(kit, hero):
    timeline = CryptVisitFactory(kit.rules).create(4, hero)
    world, player = timeline.world, timeline.world.player
    assert world.floor == 16 and kit.content.floors[world.floor - 1].biome.startswith("crypt")
    assert player.progression.level == 16
    while world.open_step is not None:  # the hero still picks what the class path offers
        assert kit.step(timeline, "talent", world.open_step.options[0].key) is not None
        world, player = timeline.world, timeline.world.player
    assert not world.choice_waiting
    assert player.health.hp == kit.rules.stats.max_hp(player)
    for gear in (hero.gear, hero.spare):
        for slot, key in gear.items():
            item = kit.content.item(key)
            assert slot in item.slots, key
            assert ItemKey.parse(key).plus == 0 or item.kind not in ("ring", "amulet")
    assert all(key in kit.content.items for key in hero.bag)
    assert all(key in kit.content.spells for key in hero.spells)
    kit.rules.gear_rules.strip(world, player)
    assert player.equipment.slots == hero.gear  # nothing the hero may not wear
    kit.play(timeline, 15)


def test_grumhold_is_dead_on_the_way_back(kit):
    world = CryptVisitFactory(kit.rules).create(4, HEROES[0]).world
    kit.rules.floors.enter(world, 15, arriving_from_below=True)
    assert not any(BossRules.is_boss(m) for m in world.monsters())


def test_the_same_seed_gives_the_same_visit(kit):
    factory = CryptVisitFactory(kit.rules)
    first, second = (WorldFingerprint.of(factory.create(9, HEROES[1]).world) for _ in range(2))
    assert first == second


def test_the_menus_lead_into_the_crypts_without_saving(tmp_path):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    fonts, save = FontBook(), tmp_path / "save.json"
    services = AppServices(
        runner=TaskRunner(),
        bus=EventBus(),
        fonts=fonts,
        theme=UiTheme.build(fonts),
        saves=SaveRepository(save),
        options=LaunchOptions(),
    )
    machine = GameStateMachine()
    machine.change(StateFactory(services, machine).boot())

    def advance(done):
        end = time.monotonic() + 30
        while time.monotonic() < end:
            machine.apply_pending()
            machine.current.update(1 / 60)
            machine.current.draw(screen)
            if done(machine.current):
                return machine.current
            time.sleep(0.002)
        raise AssertionError("the screen never came")

    title = advance(lambda s: isinstance(s, TitleState) and s.menu.options)
    title.choose(CRYPTS)
    menu = advance(lambda s: s is not title)
    menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
    menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    state = advance(lambda s: isinstance(s, DebugPlayingState))
    assert state.session.world.player.progression.class_key == "rogue"
    assert state.window is None and not save.exists()
    state.save()
    services.runner.shutdown(wait=True)
    assert not save.exists()
