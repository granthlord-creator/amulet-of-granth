"""
Classes or Structs:
    None

Purpose:
    These tests protect the settings screen from the player's point of view.
    Every row must work with the mouse and with the keyboard.
    Both pages must fit on the screen without rows on top of each other.

Description:
    The screen is driven with plain pygame events and a silent audio service.
    A store without a file keeps the player's own settings safe.
    Drawing uses the real theme on an empty surface.
"""

from __future__ import annotations

from itertools import combinations

import pygame
import pytest

from aog.audio.interface_sounds import InterfaceSounds
from aog.audio.null_audio_service import NullAudioService
from aog.input.key_binding import BINDINGS
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.font_book import FontBook
from aog.settings.animation_speed import AnimationSpeed
from aog.settings.pickup_group import PickupGroup
from aog.settings.settings_store import SettingsStore
from aog.ui.settings import SettingsScreen
from aog.ui.settings.keys_page import WINDOW
from aog.ui.theme import UiTheme


@pytest.fixture
def store():
    return SettingsStore()


def build(store, in_run=True):
    audio, theme = NullAudioService(), UiTheme.build(FontBook())
    theme.keys.bindings = store.settings.keys
    return SettingsScreen(theme, InterfaceSounds(audio), audio, store, in_run)


def key(screen, code):
    alive = screen.handle_event(pygame.event.Event(pygame.KEYDOWN, key=code, mod=0))
    return screen.handle_event(pygame.event.Event(pygame.KEYUP, key=code, mod=0)) and alive


def click(screen, pos):
    down = screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
    return down


def index(screen, label):
    return next(i for i, row in enumerate(screen.main.rows) if row.label == label)


def test_pickup_rules_only_appear_during_a_run(store):
    labels = {row.label for row in build(store, in_run=False).main.rows}
    assert not labels & {group.label for group in PickupGroup}
    assert {group.label for group in PickupGroup} <= {row.label for row in build(store).main.rows}


def test_mouse_and_keyboard_change_the_values(store):
    screen, settings = build(store), store.settings
    bar = screen.main.bar(0)
    click(screen, (bar.x + bar.w // 2, bar.centery))
    assert settings.music == 5
    key(screen, pygame.K_LEFT)
    assert settings.music == 4
    click(screen, screen.main.rects[index(screen, "Animation speed")].center)
    assert settings.animation is AnimationSpeed.FAST
    click(screen, screen.main.rects[index(screen, "Potions")].center)
    assert settings.pickup == {PickupGroup.POTIONS}
    click(screen, screen.main.rects[index(screen, "Back to defaults")].center)
    assert settings.music == 10 and not settings.pickup
    assert not click(screen, screen.main.rects[index(screen, "Done")].center)


def test_a_key_is_changed_and_holding_enter_binds_nothing(store):
    screen, keys = build(store), store.settings.keys
    click(screen, screen.main.rects[index(screen, "Change keys")].center)
    assert screen.page is screen.keys
    enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
    screen.handle_event(enter)
    screen.handle_event(enter)
    assert screen.keys.waiting and keys.main("move_up") == pygame.K_w
    screen.handle_event(pygame.event.Event(pygame.KEYUP, key=pygame.K_RETURN, mod=0))
    key(screen, pygame.K_LSHIFT)
    assert screen.keys.waiting
    key(screen, pygame.K_x)
    assert not screen.keys.waiting and keys.main("move_up") == pygame.K_x
    click(screen, screen.keys.rects[len(BINDINGS)].center)
    assert keys.main("move_up") == pygame.K_w
    assert key(screen, pygame.K_ESCAPE) and screen.page is screen.main
    assert not key(screen, pygame.K_ESCAPE)


def test_both_pages_fit_on_the_screen(store):
    window, surface = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), pygame.Surface((1280, 720))
    for in_run in (False, True):
        screen = build(store, in_run)
        assert window.contains(screen.main.window)
        for page, frame in ((screen.main, screen.main.window), (screen.keys, WINDOW)):
            assert all(frame.contains(rect) for rect in page.rects)
            assert not any(a.colliderect(b) for a, b in combinations(page.rects, 2))
            screen.page = page
            screen.draw(surface)
