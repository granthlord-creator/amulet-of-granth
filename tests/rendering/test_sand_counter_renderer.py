"""
Classes or Structs:
    None

Purpose:
    This module tests the glowing grains that count the turns left in a rewind.
    A used grain must crumble once and then be gone for good.
    Without an open rewind nothing may be drawn above the hero.

Description:
    The renderer draws on a plain surface with a clock set by hand.
    Lit pixels are counted instead of comparing pictures.
    Nothing here needs a window or a running game.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.rendering.sand_counter_renderer import CRUMBLE_TIME, SandCounterRenderer

HERO = (150, 150)


def lit(counter: SandCounterRenderer, grains: int, clock: float) -> int:
    screen = pygame.Surface((300, 300))
    counter.advance(grains, HERO, clock)
    counter.draw(screen, grains, HERO, clock)
    return int(np.count_nonzero(pygame.surfarray.array3d(screen).any(axis=2)))


def test_nothing_shows_without_an_open_rewind():
    assert lit(SandCounterRenderer(), 0, 1.0) == 0


def test_every_grain_left_adds_light():
    two, one = SandCounterRenderer(), SandCounterRenderer()
    lit(two, 2, 1.0)
    lit(one, 1, 1.0)
    assert lit(two, 2, 3.0) > lit(one, 1, 3.0) > 0


def test_breaking_a_sand_spends_its_first_grain():
    counter = SandCounterRenderer()
    lit(counter, 2, 1.0)
    assert counter.busy


def test_a_used_grain_crumbles_once_and_is_gone():
    counter = SandCounterRenderer()
    lit(counter, 1, 1.0)
    lit(counter, 1, 5.0)
    assert not counter.busy
    assert lit(counter, 0, 5.1) > 0 and counter.busy
    assert lit(counter, 0, 5.2 + CRUMBLE_TIME) == 0 and not counter.busy
