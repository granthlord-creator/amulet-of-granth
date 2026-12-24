"""
Classes or Structs:
    None

Purpose:
    This module checks which monsters become Champions and how often.
    The first floor must stay calm, and later floors get exactly one Champion.
    Pointless mixes, such as a healing troll that also drinks blood, may never appear.

Description:
    Several whole dungeons are generated and every crowned monster is inspected.
    A second pass crowns many monsters directly to reach the rarer combinations.
    The data file is also compared with the traits that the rules know about.
"""

from __future__ import annotations

import random

import pytest

from aog.factories.champion_promoter import ChampionPromoter

SEEDS = 14


@pytest.fixture(scope="module")
def floors(kit):
    return [kit.world(seed).floors for seed in range(SEEDS)]


def champions(state):
    return [m for m in state.monsters if m.monster.champion is not None]


def test_one_champion_per_floor_after_a_calm_start(floors):
    counts = {n: [len(champions(run[n])) for run in floors] for n in range(1, 16)}
    assert set(counts[1]) == {0}
    assert set(counts[2]) == {0, 1}
    assert all(set(counts[n]) == {1} for n in range(3, 15)), counts
    assert set(counts[15]) == {0}


def test_champions_obey_every_limit(kit):
    book, rng = kit.content.champions, random.Random(1)
    promoter = ChampionPromoter(kit.content)
    seen = set()
    kinds = [k for k in kit.content.monsters if k not in book.never]
    for floor in (2, 3, 5, 8):
        for kind in kinds * 12:
            pack = rng.random() < 0.5
            group = [kit.rules.monsters.create(kind, floor, (i, 0), i) for i in range(1 + pack)]
            monster = None
            while monster is None:
                monster = promoter.promote([group], floor, rng)
            champion, template = monster.monster.champion, kit.content.monsters[kind]
            assert len(champion.modifiers) == 1
            for key in (champion.power, *champion.modifiers):
                trait = book.trait(key)
                assert trait.fits(template, floor, pack)
                assert champion.power not in trait.clashes
                assert trait.name in monster.name
                seen.add(key)
    assert seen == {t.key for t in (*book.modifiers, *book.powers)}


def test_special_monsters_never_become_champions(kit, floors):
    for run in floors:
        for state in run.values():
            assert not {m.monster.kind for m in champions(state)} & set(kit.content.champions.never)


def test_no_single_power_takes_over(kit, floors):
    crowned = [m for run in floors for state in run.values() for m in champions(state)]
    powers = [m.monster.champion.power for m in crowned]
    assert powers.count("volatile") / len(powers) < 0.3
    assert len(set(powers)) >= 6
