"""
Classes or Structs:
    None

Purpose:
    This module tests the sandstorm that is shown while a rewind is open.
    It has to thin out as turns are used and vanish afterwards.
    A storm that stays would hide the fight for the rest of the run.

Description:
    The renderer draws on a plain surface with a clock set by hand.
    Changed pixels are counted to compare a thick storm with a thin one.
    Nothing here needs a window or a running game.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.sand_swirl_renderer import SandSwirlRenderer


def painted(swirl: SandSwirlRenderer, grains: int, clock: float) -> int:
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    swirl.draw(screen, grains, (400, 300), clock)
    return int(np.count_nonzero(pygame.surfarray.array3d(screen).max(axis=2) > 60))


def test_the_storm_thins_with_every_turn_and_then_settles():
    swirl = SandSwirlRenderer()
    assert painted(swirl, 0, 1.0) == 0
    thick, thin = painted(swirl, 2, 5.0), painted(swirl, 1, 9.0)
    assert thick > thin > 0
    painted(swirl, 0, 13.0)
    assert painted(swirl, 0, 17.0) == 0
