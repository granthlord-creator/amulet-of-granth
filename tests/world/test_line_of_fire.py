"""
Classes or Structs:
    None

Purpose:
    This module tests the straight-line tracing used by every projectile and beam.
    Lines must pass the aimed tile and continue to their maximum range.
    Walls must stop a line so nothing is shot through rock.

Description:
    Tests use an open field from the GameKit and then raise a wall by editing the map masks.
    LineOfFire is a stateless helper, so each test only calls its static methods.
    Results are compared as plain tuples of points.
"""

from __future__ import annotations

from aog.world.line_of_fire import LineOfFire


def test_line_runs_past_the_aim_to_max_range(kit):
    world = kit.open_field(kit.world(3))
    px, py = world.player.position.point
    path = LineOfFire.trace(world.game_map, (px, py), (px + 2, py), 5)
    assert path == tuple((px + i, py) for i in range(1, 6))
    assert LineOfFire.until(path, (px + 2, py)) == ((px + 1, py), (px + 2, py))


def test_walls_stop_the_line(kit):
    world = kit.open_field(kit.world(3))
    px, py = world.player.position.point
    world.game_map.transparent[px + 3, py] = False
    path = LineOfFire.trace(world.game_map, (px, py), (px + 5, py), 8)
    assert path == ((px + 1, py), (px + 2, py))
    assert not LineOfFire.clear_shot(world.game_map, (px, py), (px + 5, py), 8)
