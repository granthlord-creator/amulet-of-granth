"""
Classes or Structs:
    None: Tests for the drawings of the Queen's hall.

Purpose:
    These tests check that the barrier can be seen where it is.
    They also check that her candles go out one after the other.
    Neither may change anything about the rules.

Description:
    The renderer draws onto a small surface without a window.
    Pixels are compared with an empty picture.
    The clock is a plain number, so no test waits.
"""

from __future__ import annotations

import numpy as np
import pygame
import pytest

from aog.rendering.constants import TILE
from aog.rendering.court_renderer import CourtRenderer
from aog.rendering.lighting.candle_snuffer import EVERY, FIRST_AFTER, FLAMES, CandleSnuffer
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.rendering.sprites.prop_painter import PropPainter
from aog.rendering.visual_tracker import VisualTracker
from systems.court.court_rig import CourtRig


@pytest.fixture
def rig(kit):
    pygame.init()
    pygame.display.set_mode((64, 64))
    rig = CourtRig.create(kit)
    rig.place_hero((36, 20))
    rig.settle()
    return rig


def drawn(world, draw):
    width, height = world.game_map.walkable.shape
    screen = pygame.Surface((width * TILE, height * TILE))
    draw(screen)
    return {
        (x, y)
        for x in range(width)
        for y in range(height)
        if any(screen.get_at((x * TILE + d, y * TILE + 16))[:3] != (0, 0, 0) for d in (4, 16))
    }


def test_the_barrier_moves_from_the_coffins_to_her(rig):
    visuals, renderer = VisualTracker(), CourtRenderer()
    visuals.sync(rig.world, True)

    def paint(screen):
        renderer.draw_barrier(screen, rig.world, visuals, (0, 0), 0.0)

    rig.world.visible[:] = True
    before = drawn(rig.world, paint)
    assert set(rig.court.coffins) <= before and rig.queen.position.point not in before
    rig.hurt(9999)
    after = drawn(rig.world, paint)
    assert rig.queen.position.point in after and not set(rig.court.coffins) & after


def test_broken_coffins_stay_as_shells(rig):
    explored = np.ones_like(rig.world.visible)
    props = PropPainter()

    def paint(screen):
        CourtRenderer.draw_coffins(screen, rig.world, explored, props, (0, 0))

    rig.hurt(9999)
    assert not drawn(rig.world, paint)
    tile = sorted(rig.court.coffins)[0]
    rig.break_coffin()
    assert tile in drawn(rig.world, paint)


def test_candles_go_out_one_by_one():
    candles = tuple(LightFixture(FixtureKind.CANDLES, x, 1) for x in range(3))
    lights = (*candles, LightFixture(FixtureKind.TORCH, 9, 1))
    snuffer = CandleSnuffer()
    assert snuffer.burning(lights, False, 5.0) == lights
    assert snuffer.burning(lights, True, 10.0) == lights
    counts = [
        len(snuffer.burning(lights, True, 10.0 + FIRST_AFTER + EVERY * (n + 0.5))) for n in range(5)
    ]
    assert counts == [3, 2, 1, 1, 1]


def test_a_dead_candle_has_no_flame():
    candle = LightFixture(FixtureKind.CANDLES, 1, 1)
    picture = pygame.Surface((TILE * 3, TILE * 3))
    picture.set_at((TILE + 10, TILE + 10), FLAMES[0])
    CandleSnuffer().darken(picture, (candle,), ())
    assert picture.get_at((TILE + 10, TILE + 10))[:3] != FLAMES[0]
