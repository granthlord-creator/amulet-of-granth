"""
Classes or Structs:
    None

Purpose:
    These tests protect the player's settings and their file.
    Settings must survive a restart, and a broken file must never stop the game.
    Changing keys must never leave an action without a key.

Description:
    Files live in a temporary folder, so the player's own settings are never touched.
    Random rebinding checks that every key keeps exactly one owner.
    Broken records are fed to the loader directly.
"""

from __future__ import annotations

import random

import pygame

from aog.concurrency.task_runner import TaskRunner
from aog.input.key_binding import BINDINGS, RESERVED_KEYS
from aog.input.key_bindings import KeyBindings
from aog.settings.animation_speed import AnimationSpeed
from aog.settings.game_settings import MAX_VOLUME, GameSettings
from aog.settings.pickup_group import PickupGroup
from aog.settings.settings_repository import SettingsRepository
from aog.settings.settings_store import SettingsStore
from aog.settings.travel_speed import TravelSpeed


def test_settings_survive_a_restart(tmp_path):
    repository, runner = SettingsRepository(tmp_path / "settings.json"), TaskRunner()
    store = SettingsStore(repository, runner)
    heard = []
    store.listen(lambda settings: heard.append(settings.music))
    settings = store.settings
    settings.music, settings.animation, settings.large_text = 3, AnimationSpeed.FAST, True
    settings.explore_speed, settings.walk_speed = TravelSpeed.SLOW, TravelSpeed.INSTANT
    settings.pickup.add(PickupGroup.AMMO)
    settings.keys.rebind("explore", pygame.K_x)
    store.changed()
    store.save()
    runner.shutdown(wait=True)
    assert heard == [MAX_VOLUME, 3]
    again = SettingsStore(repository).settings
    assert again.to_record() == settings.to_record()
    assert again.keys.lookup(pygame.K_x).name == "explore"


def test_broken_files_fall_back_to_the_defaults(tmp_path):
    path, fresh = tmp_path / "settings.json", GameSettings().to_record()
    path.write_text("{ not json", encoding="utf-8")
    assert SettingsStore(SettingsRepository(path)).settings.to_record() == fresh
    worst = {"music": "loud", "animation": [], "walk_speed": 3, "pickup": 4, "keys": [1]}
    for bad in (None, [], worst):
        assert GameSettings.from_record(bad).to_record() == fresh
    assert GameSettings.from_record({"music": 99}).music == MAX_VOLUME


def test_a_file_without_travel_speeds_keeps_its_hurry():
    old = GameSettings.from_record({"animation": "instant"})
    assert old.explore_speed is old.walk_speed is TravelSpeed.INSTANT
    calm = GameSettings.from_record({"animation": "normal"})
    assert (calm.explore_speed, calm.walk_speed) == (TravelSpeed.FAST, TravelSpeed.NORMAL)


def test_default_keys_are_unique_and_free():
    keys = [key for binding in BINDINGS for key in binding.keys]
    assert len(keys) == len(set(keys)) and not set(keys) & RESERVED_KEYS


def test_taking_a_used_key_swaps_the_actions():
    keys = KeyBindings()
    assert keys.rebind("explore", pygame.K_g).name == "pick_up"
    assert keys.main("explore") == pygame.K_g and keys.main("pick_up") == pygame.K_o
    assert keys.rebind("explore", pygame.K_UP) is None
    assert keys.main("move_up") == pygame.K_w
    assert not keys.triggers("move_up", pygame.K_UP)


def test_no_action_ever_loses_its_key():
    keys, rng = KeyBindings(), random.Random(4)
    pool = [key for binding in BINDINGS for key in binding.keys] + [pygame.K_x, pygame.K_t]
    for _ in range(500):
        keys.rebind(rng.choice(BINDINGS).name, rng.choice(pool))
        used = [key for row in keys.to_record().values() for key in row]
        assert len(used) == len(set(used))
        assert all(keys.main(binding.name) is not None for binding in BINDINGS)
    copy = KeyBindings()
    copy.load(keys.to_record())
    assert copy.to_record() == keys.to_record()
