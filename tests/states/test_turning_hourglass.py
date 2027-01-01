"""
Classes or Structs:
    None

Purpose:
    This module tests that the large hourglass of the title screen loops without a seam.
    Its sand used to jump when a new cycle began, which spoiled the first thing players see.
    Steady sand also has to move a little in nearly every frame.

Description:
    Pictures are compared pixel by pixel around the moments that used to jump.
    The number of grains is counted through a whole turn of the glass.
    No window is needed, because only the small art is painted.
"""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pygame

from aog.states.constants import GLASS_DOTS, SAND_CYCLE
from aog.states.flowing_sand import FlowingSand
from aog.states.glass_pose import GlassPose
from aog.states.turning_hourglass import TurningHourglass
from aog.ui.theme.hourglass_painter import HourglassPainter

FRAME = 1 / 60


def shown(glass: TurningHourglass, clock: float) -> np.ndarray:
    pose = GlassPose.at(clock, SAND_CYCLE)
    turned = pygame.transform.rotate(glass.picture(pose, 0.0), -round(pose.angle))
    return pygame.surfarray.array3d(turned)


def test_the_loop_has_no_seam(kit):
    pygame.display.init()
    pygame.display.set_mode((64, 64))
    glass = TurningHourglass(SimpleNamespace(hourglass=HourglassPainter()))
    before, after = shown(glass, SAND_CYCLE - 1e-4), shown(glass, SAND_CYCLE)
    assert before.shape == after.shape
    assert (before != after).any(axis=2).mean() < 0.01


def test_the_sand_only_slides_and_never_grows():
    sand = FlowingSand(*GLASS_DOTS)
    steps = int(SAND_CYCLE / FRAME)
    masks, angles = [], []
    for step in range(steps + 1):
        pose = GlassPose.at(step * FRAME, SAND_CYCLE)
        still = GlassPose(pose.top, pose.angle)
        masks.append(sand.mask(still, 0))
        angles.append(pose.angle)
    assert len({int(mask.sum()) for mask in masks}) == 1
    for one, two, a, b in zip(masks, masks[1:], angles, angles[1:]):
        two = two[::-1, ::-1] if b < a - 90 else two
        assert (one != two).sum() < one.sum() * 0.25


def test_sand_moves_steadily_while_it_runs():
    sand = FlowingSand(*GLASS_DOTS)
    masks = [sand.mask(GlassPose(1 - step / 300), 0) for step in range(300)]
    moved = [bool((a != b).any()) for a, b in zip(masks, masks[1:])]
    assert sum(moved) > 0.95 * len(moved)
