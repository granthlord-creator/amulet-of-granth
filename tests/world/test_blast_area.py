"""
Classes or Structs:
    None

Purpose:
    These tests pin down where a blast can go and where a wall stops it.
    Damage, warnings and pictures all rely on this one answer.
    Pillars, corners and areas aimed straight at a wall are the difficult cases.

Description:
    Each test draws a tiny map as text and compares the reached tiles with it.
    A hash is a wall, an o is a pillar and a dot is floor.
    No world or content is needed, so the tests are very fast.
"""

from __future__ import annotations

from aog.world.blast_area import BlastArea
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

SIGNS = {"#": TileType.WALL, ".": TileType.FLOOR, "o": TileType.OBSTACLE, "b": TileType.BRAZIER}


def build(*rows: str) -> GameMap:
    game_map = GameMap(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, sign in enumerate(row):
            game_map.tiles[x, y] = SIGNS[sign]
    game_map.finalize()
    return game_map


def test_the_open_square_is_full_and_ordered():
    game_map = build(*["....."] * 5)
    area = BlastArea.square(game_map, (2, 2), 1)
    assert area == tuple((x, y) for y in (1, 2, 3) for x in (1, 2, 3))


def test_a_wall_protects_the_next_room():
    game_map = build("..#..", "..#..", "..#..")
    assert {x for x, _ in BlastArea.square(game_map, (1, 1), 2)} == {0, 1}


def test_a_blast_flows_around_a_pillar_and_through_a_gap():
    game_map = build(".....", "..o..", ".....")
    area = BlastArea.square(game_map, (1, 1), 2)
    assert (3, 1) in area and (2, 1) not in area
    assert (3, 1) in BlastArea.square(build("..#..", "..#..", "....."), (1, 1), 2)


def test_a_way_round_outside_the_square_does_not_count():
    game_map = build("..#..", "..#..", "..#..", ".....")
    assert (3, 1) in BlastArea.square(game_map, (1, 1), 2)
    assert (3, 0) not in BlastArea.square(game_map, (1, 0), 2)


def test_a_brazier_does_not_shelter():
    assert (3, 0) in BlastArea.square(build(".ob..", "#####"), (2, 0), 1)
    assert (4, 0) in BlastArea.square(build("..b.."), (2, 0), 2)


def test_an_area_aimed_at_a_wall_stays_on_its_side():
    game_map = build("..#..", "..#..", "..#..")
    assert {x for x, _ in BlastArea.square(game_map, (2, 1), 1, (0, 1))} == {1}
    assert {x for x, _ in BlastArea.square(game_map, (2, 1), 1, (4, 1))} == {3}
    assert BlastArea.square(game_map, (2, 1), 1) == ()
