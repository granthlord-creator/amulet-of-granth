"""
Classes or Structs:
    None

Purpose:
    This module checks that planned rooms really appear with their cast and their loot.
    Hand-placed monsters must stand where they were drawn and do what they were told.
    A run must never show the same room twice.

Description:
    The tests build several runs once and compare each floor with its placed scenes.
    Rat Court champions, coffins with loot and shared consumables get their own checks.
    Planning is tested directly, because it does not need any finished floors.
"""

from __future__ import annotations

from collections import Counter

import pytest

from aog.content.constants import ARGUING, PATROLLING, WORKING
from aog.content.scene_template import LAIR
from aog.factories.scene_planner import ScenePlanner
from aog.factories.theme_planner import FloorTheme, ThemePlanner
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

STAGES = ("dungeon", "crypt_tombs", "crypt_chapels", "crypt_royal")
SEEDS = 10


@pytest.fixture(scope="module")
def runs(kit):
    dungeon = kit.rules.floors._dungeon
    return [
        {n: f for stage in STAGES for n, f in dungeon.build_biome(seed, stage, set()).items()}
        for seed in range(SEEDS)
    ]


def scenes_of(runs):
    floors = [state for run in runs for state in run.values()]
    return [(state, scene) for state in floors for scene in state.game_map.scenes]


def test_no_scene_comes_twice_and_each_keeps_to_its_floors(kit):
    planner = ScenePlanner(kit.content)
    seen = Counter()
    for seed in range(60):
        for first in (1, 16):
            plan = planner.plan(seed, first)
            keys = [scene.key for scenes in plan.values() for scene in scenes]
            assert len(keys) == len(set(keys))
            seen.update(keys)
            for floor, scenes in plan.items():
                for scene in scenes:
                    low, high = scene.floors
                    assert low <= floor - first + 1 <= high, (floor, scene.key)
                    assert not kit.content.floors[floor - 1].boss
    assert set(seen) == set(kit.content.scenes)


def test_every_planned_scene_is_built(kit, runs):
    planner, themes = ScenePlanner(kit.content), ThemePlanner(kit.content)
    for seed, run in enumerate(runs):
        for floor, state in run.items():
            theme = themes.plan(seed, floor).get(floor, FloorTheme()).full
            kinds = themes.kinds(theme) if theme else set(kit.content.monsters)
            planned = {
                scene.key
                for scene in planner.on_floor(seed, floor)
                if theme is None or all(role.kind in kinds for role in scene.cast.values())
            }
            if theme is not None and "ghoul" not in kinds:
                scenes = kit.content.scenes
                planned = {k for k in planned if not any(LAIR in r for r in scenes[k].rows)}
            assert planned == {scene.template.key for scene in state.game_map.scenes}


def test_the_cast_stands_where_it_was_drawn(runs):
    for state, scene in scenes_of(runs):
        there = {m.position.point: m.monster for m in state.monsters}
        for point, cell in scene.cells():
            role = scene.template.cast.get(cell)
            if role is None:
                assert cell == "G" or point not in there, scene.template.key
                continue
            pastime = there[point].pastime
            assert there[point].kind == role.kind
            assert pastime.kind == role.pastime, scene.template.key
            assert (pastime.facing != (0, 0)) == (role.pastime == WORKING), scene.template.key
            if role.pastime == PATROLLING:
                assert all(state.game_map.reserved[tile] for tile in pastime.route)
            if role.pastime == ARGUING:
                assert pastime.script == scene.template.script and pastime.partner > 0


def test_promised_loot_is_always_there(runs):
    for state, scene in scenes_of(runs):
        for point, cell in scene.cells():
            assert (cell in "$*!") == (point in state.items), (scene.template.key, cell)
        filled = sum(bool(state.coffins.get(point)) for point, _ in scene.cells())
        assert filled == scene.template.coffin_items, scene.template.key


def test_a_leader_is_the_only_champion(runs):
    courts = 0
    for state, scene in scenes_of(runs):
        crowned = [m for m in state.monsters if m.monster.champion is not None]
        inside = [m for m in crowned if state.game_map.reserved[m.position.point]]
        leaders = [role.kind for role in scene.template.cast.values() if role.leader]
        if leaders:
            courts += 1
            assert [m.monster.kind for m in inside] == leaders and crowned == inside
    assert courts


def test_a_scene_has_one_door_and_the_player_arrives_elsewhere(runs):
    for state, scene in scenes_of(runs):
        game_map: GameMap = state.game_map
        assert not game_map.reserved[game_map.start]
        assert not game_map.reserved[game_map.stairs_down]
        assert game_map.walkable[scene.door] and game_map.walkable[scene.outside]
        for point, cell in scene.cells():
            assert cell not in "HhKJT" or game_map.prop[point] and not game_map.walkable[point]
            assert cell not in "HhKJT" or game_map.tiles[point] != TileType.WALL
        edge = game_map.walkable[scene.area].copy()
        edge[1:-1, 1:-1] = False
        assert edge.sum() == 1, scene.template.key
        assert game_map.distances_from(*game_map.start)[scene.door] >= 20
