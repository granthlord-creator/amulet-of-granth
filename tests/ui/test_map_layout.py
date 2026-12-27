"""
Classes or Structs:
    None

Purpose:
    This module tests that map clicks land on the tile that was drawn there.
    An off-by-one here would send the hero to the wrong side of a wall.
    Clicks outside the map must be recognized as such.

Description:
    A layout is fitted into the minimap plate and the large map plate for one floor size.
    Every tile's centre is converted to pixels and back.
    No window is needed because MapLayout is pure arithmetic.
"""

from __future__ import annotations

import pytest

from aog.ui.constants import LARGE_MAP_PLATE, MINIMAP_PLATE
from aog.ui.map_layout import MapLayout


@pytest.mark.parametrize("plate", [MINIMAP_PLATE, LARGE_MAP_PLATE])
def test_every_tile_survives_the_trip_to_pixels_and_back(plate):
    layout = MapLayout.fit(plate, (60, 40))
    for x in range(60):
        for y in range(40):
            center = layout.center((x, y))
            assert plate.collidepoint(center)
            assert layout.tile_at(center) == (x, y)
    assert layout.tile_at((layout.left - 1, layout.top)) is None
    assert layout.tile_at((layout.left, layout.top + 40 * layout.unit)) is None
