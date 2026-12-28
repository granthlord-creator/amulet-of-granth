"""
Classes or Structs:
    None

Purpose:
    This module checks which floors become themed and what lives there.
    A run must keep its share of themed floors and never repeat one of them.
    Themed areas must be closed off in look, small in number and worth a visit.

Description:
    Planning is tested over many seeds, because it does not need finished floors.
    Whole branches are built for a few seeds to check monsters, borders and prizes.
    New monsters may only appear in the themes they were made for.
"""

from __future__ import annotations

import pytest

from aog.content.constants import SLEEPING
from aog.factories.theme_planner import ThemePlanner
from aog.world.tile_type import TileType

STAGES = ("dungeon", "crypt_tombs", "crypt_chapels", "crypt_royal")
HOMES = {
    "orc_netter": {"orc_camp"},
    "cave_spider": {"spider_nest"},
    "mourner": {"royal_graves"},
    "grave_twin": {"royal_graves"},
    "bone_collector": {"bone_crypt"},
}


@pytest.fixture(scope="module")
def built(kit):
    dungeon, planner, out = kit.rules.floors._dungeon, ThemePlanner(kit.content), []
    for seed in range(6):
        for stage in STAGES:
            for number, state in dungeon.build_biome(seed, stage, set()).items():
                out.append((number, state, planner.plan(seed, number).get(number)))
    return out


@pytest.mark.parametrize(("first", "full", "areas"), [(1, 3, 4), (16, 2, 2)])
def test_a_run_keeps_its_share_of_themes(kit, first, full, areas):
    planner = ThemePlanner(kit.content)
    for seed in range(80):
        plan = planner.plan(seed, first)
        themed = {n: t.full.key for n, t in plan.items() if t.full}
        assert len(themed) == full == len(set(themed.values()))
        assert not any(n + 1 in themed for n in themed)
        assert sum(t.area is not None for t in plan.values()) == areas
        assert 1 not in plan and not any(kit.content.floors[n - 1].boss for n in plan)
        assert all((t.full is None) != (t.area is None) for t in plan.values())


def test_every_theme_has_its_look_its_furniture_and_its_monsters(kit):
    content = kit.content
    biomes = {biome.key: biome for biome in content.biomes}
    for theme in content.themes.values():
        assert biomes[theme.key].branch == theme.branch
        assert theme.key in content.furnishings
        for member in (*theme.monsters, *theme.packs, *theme.area):
            assert all(k in content.monsters for k in content.group_members(member.key))
        low = theme.floors[0]
        for members in (theme.monsters, theme.packs, theme.area):
            assert min(m.min_floor for m in members) <= low or theme.key == "spider_nest"
        assert 3 <= min(len(content.group_members(m.key)) for m in theme.area)
        assert max(len(content.group_members(m.key)) for m in theme.area) <= 5


def test_plain_floors_change_their_look_every_few_floors(kit):
    looks = [kit.content.look_of(n) for n in range(1, 15)]
    runs = [looks.count(look) for look in dict.fromkeys(looks)]
    assert len(runs) == 4 and set(runs) <= {3, 4}


def test_floors_are_no_brighter_than_before(kit):
    for biome in kit.content.biomes:
        if biome.base:
            base = next(b for b in kit.content.biomes if b.key == biome.base)
            assert abs(sum(biome.floor) - sum(base.floor)) <= 45, biome.key
            red, green, blue = biome.floor
            assert red - max(green, blue) <= 12, biome.key


def test_new_monsters_keep_to_their_homes(built):
    for number, state, theme in built:
        here = {t.key for t in (theme.full, theme.area) if t} if theme else set()
        for monster in state.monsters:
            homes = HOMES.get(monster.monster.kind)
            assert homes is None or homes & here, (number, monster.monster.kind)


def test_an_area_has_a_border_a_group_and_a_prize(kit, built):
    seen = 0
    for number, state, theme in built:
        game_map = state.game_map
        if theme is None or theme.area is None:
            assert not game_map.area_ground
            continue
        ground = set(game_map.area_ground)
        assert ground, number
        seen += 1
        index = kit.content.biome_index(theme.area.key)
        assert all(game_map.biome[point] == index for point in ground)
        outside = game_map.walkable & (game_map.biome != index)
        assert outside.any()
        settlers = [
            m
            for m in state.monsters
            if m.position.point in ground and m.monster.pastime.kind != SLEEPING
        ]
        assert 3 <= len(settlers) <= 9, (number, theme.area.key)
        assert any(point in ground for point in state.items), number
        assert game_map.start not in ground
    assert seen >= 30


def test_everything_can_still_be_reached(built):
    for number, state, _ in built:
        game_map = state.game_map
        dist = game_map.distances_from(*game_map.start)
        for monster in state.monsters:
            point = monster.position.point
            if game_map.tiles[point] != TileType.FURNITURE:
                assert dist[point] < 10**8, number
        if game_map.stairs_down is not None:
            assert dist[game_map.stairs_down] < 10**8, number


def test_twins_always_come_in_pairs(built):
    found = 0
    for _, state, _ in built:
        twins = {m.eid: m for m in state.monsters if m.monster.kind == "grave_twin"}
        found += len(twins)
        for eid, twin in twins.items():
            assert twins[twin.monster.brain.twin].monster.brain.twin == eid
    assert found
