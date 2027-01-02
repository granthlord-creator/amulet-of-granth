"""
Classes or Structs:
    None

Purpose:
    This module checks that no floor of the Dungeon becomes predictable.
    Special monsters may turn up on any floor that is not barred to them.
    Ordinary monsters must arrive on different floors in different runs.

Description:
    The planner is asked directly, thousands of times, with a fixed random stream.
    Shares are compared with the odds in floors json, with room for luck.
    The arrival test reads the first floor of each kind across many seeds.
"""

from __future__ import annotations

import random
from collections import Counter

import pytest

from aog.factories.encounter_planner import EncounterPlanner

ROLLS = 4000
DEADLY = {"deathadder", "orc_warband", "orc_warband_large", "hunter_pack", "troll"}


@pytest.fixture(scope="module")
def planner(kit):
    return EncounterPlanner(kit.content)


def shares(planner, floor):
    rng = random.Random(floor)
    found = Counter(key for _ in range(ROLLS) for key in planner.specials(floor, rng))
    return {key: count / ROLLS for key, count in found.items()}


def test_deadly_specials_stay_off_the_first_four_floors(planner):
    for floor in range(1, 5):
        assert not DEADLY & set(shares(planner, floor))


def test_every_special_can_appear_on_every_later_floor(planner, kit):
    spawns = kit.content.specials.spawns
    keys = {spawn.key for spawn in spawns if spawn.branch == "dungeon"}
    for floor in list(kit.content.branch_floors(1))[4:]:
        found = {key.removesuffix("_large") for key in shares(planner, floor)}
        assert found == keys, floor


def test_each_branch_draws_only_its_own_specials(planner, kit):
    crypts = {spawn.key for spawn in kit.content.specials.spawns if spawn.branch == "crypts"}
    assert "undead_wolf_pack" not in shares(planner, 16)
    assert set(shares(planner, 24)) == crypts
    rare = shares(planner, 24)
    assert max(rare["troll"], rare["orc_warband"]) < min(rare["funeral"], rare["guard_post"]) / 2


def test_depth_only_shifts_the_odds(planner):
    early, late = shares(planner, 5), shares(planner, 15)
    assert early["deathadder"] == pytest.approx(0.13, abs=0.03)
    assert early["troll"] < 0.03 and early["hunter_pack"] < 0.04
    assert late["troll"] == pytest.approx(0.33, abs=0.03)
    assert max(late.values()) < 0.4


def test_deathadders_and_hunters_become_ordinary_deep_down(planner):
    for seed in range(30):
        early = {m.key for n in range(1, 7) for m in planner.ordinary(seed, n)}
        assert not early & {"deathadder", "hunter"}
        for floor in range(10, 15):
            assert {"deathadder", "hunter"} <= {m.key for m in planner.ordinary(seed, floor)}


def test_a_floor_never_repeats_a_special(planner):
    rng = random.Random(3)
    for _ in range(ROLLS):
        drawn = [key.removesuffix("_large") for key in planner.specials(15, rng)]
        assert len(drawn) == len(set(drawn))


def test_ordinary_monsters_arrive_on_different_floors(planner, kit):
    def first(seed, key):
        floors = range(1, kit.content.last_floor + 1)
        return next(n for n in floors if key in {m.key for m in planner.ordinary(seed, n)})

    assert {first(seed, "skeleton") for seed in range(30)} == {4, 5, 6}
    assert {first(seed, "orc") for seed in range(30)} == {5, 6, 7}
    assert planner.ordinary(7, 6) == planner.ordinary(7, 6)
    for seed in range(30):
        assert all(planner.ordinary(seed, n) for n in range(1, 15))
    assert planner.ordinary(7, 15) == planner.ordinary(7, 25) == ()
    assert {first(seed, "frost_wraith") for seed in range(30)} == {18, 19, 20}
