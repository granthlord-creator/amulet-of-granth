"""
Classes or Structs:
    None

Purpose:
    These tests protect the name tags over items on the floor.
    Tags of neighbouring items must stay readable instead of covering each other.
    Items on unexplored tiles must stay secret.

Description:
    The stacking rule is checked with plain rectangles.
    Drawing uses a real world, a real theme and an empty surface.
    A blank surface afterwards proves that nothing was drawn.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from aog.rendering.font_book import FontBook
from aog.ui.item_describer import ItemDescriber
from aog.ui.item_label_layer import ItemLabelLayer
from aog.ui.theme import UiTheme


def test_tags_never_overlap():
    rects = [pygame.Rect(100 + i * 20, 300 - i % 3 * 10, 90, 24) for i in range(12)]
    placed = ItemLabelLayer.stack(rects)
    assert placed[0] == rects[0]
    assert not any(a.colliderect(b) for a, b in combinations(placed, 2))


def test_only_explored_items_get_a_tag(kit):
    world = kit.world(1)
    x, y = world.player.position.point
    world.floor_items = {(x, y): "iron_greatsword"}
    layer = ItemLabelLayer(
        UiTheme.build(FontBook()), ItemDescriber(kit.content, kit.rules.naming)
    )
    offset = (400 - x * TILE, 300 - y * TILE)
    for known in (False, True):
        screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        layer.draw(screen, world, np.full(world.visible.shape, known), offset)
        assert bool(pygame.mask.from_threshold(screen, (0, 0, 0), (1, 1, 1)).count()
                    < SCREEN_WIDTH * SCREEN_HEIGHT) is known
