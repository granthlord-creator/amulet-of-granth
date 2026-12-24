"""
Classes or Structs:
    None

Purpose:
    This module tests the labelling of separate open areas.
    A wrong label could leave stairs or loot out of reach.
    Diagonal contact must count as connected because the player can move diagonally.

Description:
    Random masks are labelled and compared with a plain flood fill.
    Two tiles must share a label exactly when the flood fill reaches both.
    Small hand-made masks cover the diagonal and the empty case.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.generators.component_labeler import ComponentLabeler


def flood(mask: np.ndarray, start: tuple[int, int]) -> set[tuple[int, int]]:
    found, stack = {start}, [start]
    while stack:
        x, y = stack.pop()
        for spot in ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            inside = 0 <= spot[0] < mask.shape[0] and 0 <= spot[1] < mask.shape[1]
            if inside and mask[spot] and spot not in found:
                found.add(spot)
                stack.append(spot)
    return found


def test_labels_match_a_flood_fill():
    for seed in range(60):
        rng = random.Random(seed)
        fill = rng.uniform(0.2, 0.7)
        mask = np.array([[rng.random() < fill for _ in range(17)] for _ in range(23)])
        labels, sizes = ComponentLabeler.label(mask)
        assert ((labels > 0) == mask).all() and sum(sizes) == mask.sum()
        for number in range(1, len(sizes)):
            tiles = {(int(x), int(y)) for x, y in np.argwhere(labels == number)}
            assert len(tiles) == sizes[number] and flood(mask, min(tiles)) == tiles


def test_diagonals_connect_and_empty_maps_have_no_areas():
    assert ComponentLabeler.label(np.eye(4, dtype=bool))[1] == [0, 4]
    assert ComponentLabeler.label(np.zeros((3, 3), dtype=bool))[1] == [0]
