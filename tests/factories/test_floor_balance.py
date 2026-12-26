"""
Classes or Structs:
    None

Purpose:
    This module guards the balance between variety and numbers on every floor.
    Early floors must stay small and mixed, and crowds may only grow with depth.
    New monsters should replace others instead of piling up on top of them.

Description:
    Several whole dungeons are generated once and counted by monster kind.
    Packs, vault guards and single monsters all count towards the size in floors json.
    The limits leave room for luck but catch a floor that one kind has taken over.
"""

from __future__ import annotations

from collections import Counter

import pytest

SEEDS = 12


@pytest.fixture(scope="module")
def floors(kit):
    out = {number: [] for number in kit.content.branch_floors(1)[:-1]}
    for seed in range(SEEDS):
        for number, state in kit.world(seed).floors.items():
            if number in out:
                out[number].append(Counter(m.monster.kind for m in state.monsters))
    return out


def test_floors_start_small_and_grow_slowly(kit, floors):
    means = [sum(c.total() for c in floors[n]) / SEEDS for n in sorted(floors)]
    assert means[0] <= 10 and means[4] <= 18 and means[9] <= 26 and means[13] <= 34, means
    assert all(a < b for a, b in zip(means, means[2:])), means
    for number, counts in floors.items():
        size = kit.content.floors[number - 1].size
        assert max(c.total() for c in counts) <= size * 1.15 + 6, number


def test_no_kind_takes_over_and_variety_grows(floors):
    for number, counts in floors.items():
        total = sum(counts, Counter())
        share = total.most_common(1)[0][1] / total.total()
        assert share <= (0.5 if number <= 2 else 0.4), (number, total)
    kinds = [sum(len(c) for c in floors[n]) / SEEDS for n in sorted(floors)]
    assert kinds[3] >= 4 and min(kinds[5:]) >= 6, kinds


def test_foreign_monsters_stay_out_and_deadly_ones_wait(floors):
    seen = {n: set(sum(c, Counter())) for n, c in floors.items()}
    everywhere = set().union(*seen.values())
    assert not everywhere & {"cultist", "pyromancer", "frost_shaman", "storm_caller"}
    assert {"goblin_shieldbearer", "goblin_pickpocket", "orc", "skeleton"} <= everywhere
    for number in (1, 2, 3, 4):
        assert not seen[number] & {"deathadder", "hunter", "troll", "orc", "orc_drummer"}
    for counts in floors.values():
        assert max(c["goblin_pickpocket"] for c in counts) <= 1
