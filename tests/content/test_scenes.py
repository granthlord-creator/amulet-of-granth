"""
Classes or Structs:
    None

Purpose:
    This module checks every hand-made room before a player ever finds it.
    A misspelled letter or an unreachable corner would quietly spoil a story.
    New rooms are covered as soon as they are added to scenes json.

Description:
    The tests read the scenes from the loaded content and look at their rows and roles.
    Rooms are drawn on an empty map and flood filled from the door.
    Conversations need exactly two speakers who stand next to each other.
"""

from __future__ import annotations

import numpy as np

from aog.content.constants import ARGUING, PASTIMES, WORKING
from aog.world.game_map import GameMap
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.generators.set_piece_legend import (
    CELL_DECOR,
    CELL_PROPS,
    CELL_TILES,
    SetPieceLegend,
)
from aog.world.placed_scene import PlacedScene
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

KNOWN = {*CELL_DECOR, *CELL_PROPS, *CELL_TILES, *".+$*!"}
LIVED_IN = set("sBF")


def test_scenes_use_known_letters_and_monsters(kit):
    scenes = kit.content.scenes
    assert len(scenes) == 39
    for scene in scenes.values():
        cells = set("".join(scene.rows))
        assert set(scene.cast) <= cells <= KNOWN | set(scene.cast), scene.key
        for role in scene.cast.values():
            assert role.kind in kit.content.monsters, scene.key
            assert role.pastime in PASTIMES, scene.key
            assert (role.pastime == WORKING) == bool(role.look), scene.key


def test_everything_in_a_scene_can_be_reached(kit):
    for scene in kit.content.scenes.values():
        game_map = GameMap(scene.width + 2, scene.height + 2)
        for point, cell in PlacedScene(scene, 1, 1).cells():
            role = scene.cast.get(cell)
            SetPieceLegend.put(game_map, point, role.ground if role else cell)
        labels, sizes = ComponentLabeler.label(game_map.tiles == TileType.FLOOR, corners=False)
        assert len(sizes) == 2, scene.key
        for x, y in np.argwhere(game_map.prop == PropType.COFFIN).tolist():
            assert labels[x - 1 : x + 2, y - 1 : y + 2].any(), (scene.key, x, y)


def test_speakers_come_in_pairs_and_only_say_their_own_lines(kit):
    arguments = kit.content.arguments
    for scene in kit.content.scenes.values():
        spots = [
            point
            for point, cell in PlacedScene(scene, 0, 0).cells()
            if cell in scene.cast and scene.cast[cell].pastime == ARGUING
        ]
        assert len(spots) == (2 if scene.script >= 0 else 0), scene.key
        if spots:
            (ax, ay), (bx, by) = spots
            assert max(abs(ax - bx), abs(ay - by)) == 1, scene.key
            assert arguments[scene.script].staged
            assert not arguments[scene.script].suits("goblin", "goblin")


def test_nobody_speaks_or_camps_in_the_crypts(kit):
    for scene in kit.content.scenes.values():
        if scene.branch == "crypts":
            assert scene.script < 0, scene.key
            assert not LIVED_IN & set("".join(scene.rows)), scene.key
    branches = {biome.key: biome.branch for biome in kit.content.biomes}
    for biome, furnishing in kit.content.furnishings.items():
        cells = set(furnishing.loose) | {c for g in furnishing.groups for r in g.rows for c in r}
        assert cells <= KNOWN, biome
        assert branches[biome] == "dungeon" or not LIVED_IN & cells, biome
