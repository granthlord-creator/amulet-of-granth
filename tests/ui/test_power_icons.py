"""
Classes or Structs:
    None

Purpose:
    This module tests the pictures of the abilities and spells.
    Every power needs its own drawing, and no two drawings may look the same.
    A missing or broken drawing must be found here and not by a player.

Description:
    The keys of the PowerIconBook are compared with the loaded rules and content.
    Shapes are compared dot by dot while ignoring colour, with small shifts allowed.
    The painter is checked for its size, its cache and its grey version.
"""

from __future__ import annotations

from itertools import combinations, product

import pygame
import pytest

from aog.ui.theme.power_icon_book import POWER_DOTS, UNKNOWN, PowerIconBook
from aog.ui.theme.power_icon_painter import POWER_ICON_DOTS, PowerIconPainter

TOO_ALIKE = 0.94


@pytest.fixture(scope="module")
def book():
    return PowerIconBook()


def dots(book, key):
    rows = book.rows(key)
    return {(x, y) for y, row in enumerate(rows) for x, ink in enumerate(row) if ink != "."}


def alike(one, other):
    """The largest shared part of two shapes when one may slide by a dot."""
    slides = product((-1, 0, 1), repeat=2)
    moved = [{(x + dx, y + dy) for x, y in other} for dx, dy in slides]
    return max(len(one & shape) / len(one | shape) for shape in moved)


def test_every_ability_and_spell_has_a_drawing(kit, book):
    powers = {*kit.rules.abilities.keys, *kit.rules.spells.keys}
    assert powers <= set(book.keys)


def test_drawings_are_square_and_use_known_inks(book):
    for key in book.keys:
        rows = book.rows(key)
        assert len(rows) == POWER_DOTS and {len(row) for row in rows} == {POWER_DOTS}, key
        assert set("".join(rows)) <= {*book.inks, "."}, key


def test_no_two_shapes_are_the_same(book):
    shapes = {key: dots(book, key) for key in book.keys}
    for one, other in combinations(shapes, 2):
        assert alike(shapes[one], shapes[other]) < TOO_ALIKE, (one, other)


def test_the_painter_scales_caches_and_greys(book):
    painter = PowerIconPainter(book)
    icon = painter.icon("firebolt", 4)
    assert icon.get_size() == (POWER_ICON_DOTS * 4,) * 2 and painter.icon("firebolt", 4) is icon
    grey = painter.icon("firebolt", 4, usable=False)
    middle = grey.get_at((26, 26))
    assert max(middle[:3]) - min(middle[:3]) < 24 and grey is not icon
    unknown = pygame.image.tobytes(painter.icon("no_such_power"), "RGBA")
    assert unknown == pygame.image.tobytes(painter.icon(UNKNOWN), "RGBA")
