"""
Classes or Structs:
    None

Purpose:
    These tests run the real playing screen in every lighting mode.
    The mode may change the picture, but the run itself must stay the same.
    Overlays such as aiming must not show what the hero has never seen.

Description:
    Sessions of the same seed are played with the same moves and compared as save records.
    A steady picture is drawn twice at different times to prove that its light stands still.
    The screen is a plain surface, so no window is needed.
"""

from __future__ import annotations

import random

import pygame
import pytest

from aog.commands.command_factory import CommandFactory
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from aog.settings.game_settings import GameSettings
from aog.settings.lighting_mode import LightingMode
from aog.states.playing.playing_state import PlayingState

from tests.states.playing.test_screen_modes import advance, machine  # noqa: F401


def play(state, turns=40):
    rng, surface = random.Random(2), pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for _ in range(turns):
        state.session.act(CommandFactory.from_record(["move", rng.randint(-1, 1), 1]))
        for _ in range(4):
            state.update(1 / 60)
            state.draw(surface)
    return surface


def test_every_mode_plays_the_same_run(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    serializer = state._services.assets.serializer
    start = serializer.to_record(state.session.timeline)
    records = []
    for mode in LightingMode:
        state.session.timeline = serializer.restore(start)
        state.session.check_floor()
        state._services.settings.settings.lighting = mode
        play(state)
        records.append(serializer.to_record(state.session.timeline))
    assert records[0] == records[1] == records[2]


def test_light_covers_overlays_on_unseen_tiles(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    session, view = state.session, state.view
    state.draw(surface)
    offset = session.camera.offset()
    scene = view.scene(session)
    surface.fill((255, 0, 0))
    view._world.draw_fog(surface, scene, offset, overlays=True)
    for (x, y), known in [((x, y), session.explored[x, y]) for x in range(10) for y in range(10)]:
        spot = (x * TILE + offset[0] + 16, y * TILE + offset[1] + 16)
        if surface.get_rect().collidepoint(spot):
            assert (surface.get_at(spot)[0] == 255) == bool(known)


def test_steady_light_stands_still(machine):  # noqa: F811
    state = advance(machine, PlayingState)
    state._services.settings.settings.lighting = LightingMode.STEADY
    view, session = state.view, state.session
    pictures = []
    for clock in (10.0, 13.7):
        light = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        light.fill((90, 90, 90))
        view._world.map_surface(session.world)
        view._world._veil.update(1, session.world.visible, session.explored, 1.0)
        view._world._draw_light(light, view.scene(session), session.camera.offset(), clock)
        pictures.append(pygame.image.tobytes(light, "RGB"))
    assert pictures[0] == pictures[1]


@pytest.mark.parametrize("bad", ["neon", 3, None, []])
def test_the_mode_is_saved_and_bad_values_are_ignored(bad):
    settings = GameSettings(lighting=LightingMode.STEADY)
    assert GameSettings.from_record(settings.to_record()).lighting is LightingMode.STEADY
    assert GameSettings.from_record({"lighting": bad}).lighting is LightingMode.FULL
    settings.restore_defaults(with_pickup=False)
    assert settings.lighting is LightingMode.FULL
