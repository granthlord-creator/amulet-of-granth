"""
Classes or Structs:
    None

Purpose:
    This module checks that the halls look lived in and stay easy to walk.
    Furniture may never cut off a part of a floor or stand inside a hand-made room.
    Every biome must only show things from its own list.

Description:
    The tests furnish whole generated floors of every furnished biome.
    Reachability is measured from the arrival point with walking distances.
    Pictures are painted once to prove that every object and stain has one.
"""

from __future__ import annotations

import random

import pytest

from aog.rendering.sprites.decor_painter import DecorPainter
from aog.rendering.sprites.prop_painter import PropPainter
from aog.world.decor_type import DecorType
from aog.world.generators.set_piece_legend import CELL_PROPS
from aog.world.prop_type import PropType

HOUSEHOLD = range(PropType.CRATE, PropType.BROOM_AND_BUCKET + 1)


@pytest.mark.parametrize("key", ["dungeon", "crypt_tombs", "crypt_chapels", "crypt_royal"])
def test_floors_are_furnished_and_whole(kit, key):
    furnishing = kit.content.furnishings[key]
    letters = set(furnishing.loose) | {c for g in furnishing.groups for r in g.rows for c in r}
    allowed = {CELL_PROPS[c] for c in letters if c in CELL_PROPS}
    biome = kit.content.biome_index(key)
    for seed in range(8):
        game_map = kit.rules.levels.generate(random.Random(seed), biome, 5, up=True)
        found = [kind for kind in game_map.prop.ravel().tolist() if kind in HOUSEHOLD]
        assert len(found) >= 6, (key, seed)
        assert set(found) <= allowed, (key, seed)
        reach = game_map.distances_from(*game_map.start)
        assert not (game_map.walkable & (reach > 10**8)).any(), (key, seed)


def test_the_witch_only_moves_in_deeper_down(kit):
    biome = kit.content.biome_index("dungeon")
    for seed in range(12):
        game_map = kit.rules.levels.generate(random.Random(seed), biome, 2, up=True)
        assert not (game_map.prop == PropType.CAULDRON).any()


def test_everything_has_a_picture():
    props, decor = PropPainter(), DecorPainter()
    for kind in PropType:
        if kind is not PropType.NONE:
            assert props.prop(kind).get_bounding_rect().width > 4, kind
    for kind in DecorType:
        if kind is not DecorType.NONE:
            assert decor.paint(kind, 1) is not None, kind
