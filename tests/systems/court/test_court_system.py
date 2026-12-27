"""
Classes or Structs:
    None: Tests for the stages of the fight against Queen Ossaria.

Purpose:
    These tests protect the rules of the last fight of the Crypts.
    The barrier must never be skipped, however hard a blow is.
    Leaving the hall must not be a way to farm experience.

Description:
    Each test drives the real CourtSystem through the CourtRig.
    The marks are read from the constants, so tuning them needs no change here.
    The runs are seeded and therefore always the same.
"""

from __future__ import annotations

import pytest

from aog.events.coffin_struck_event import CoffinStruckEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.monster_tolled_event import MonsterTolledEvent
from aog.events.queen_acted_event import QueenActedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.court.constants import (
    BURIAL_ACT,
    CRAWL_EVERY,
    CRAWL_LIMIT,
    MARKS,
    WAVES,
)
from aog.timeline.world_fingerprint import WorldFingerprint
from systems.court.court_rig import CourtRig


@pytest.fixture
def rig(kit):
    return CourtRig.create(kit)


def gates(rig):
    return [rig.queen.health.base_max_hp * mark // 100 for mark in MARKS]


def test_she_waits_alone_at_her_throne(rig):
    assert not rig.army() and BossRules.is_boss(rig.queen)
    rig.settle()
    assert len(rig.court.coffins) == len(MARKS) and not rig.court.shielded


def test_no_blow_takes_her_past_a_mark(rig):
    rig.settle()
    rig.hurt(9999)
    assert rig.queen.alive and rig.queen.health.hp == gates(rig)[0]
    assert rig.court.shielded
    assert sorted(m.monster.kind for m in rig.army()) == sorted(WAVES[0])


def test_nothing_hurts_her_behind_the_barrier(rig):
    rig.settle()
    rig.hurt(9999)
    before = rig.queen.health.hp
    rig.hurt(50)
    rig.queen.status.dots["burn"] = [5, 5]
    rig.settle()
    assert rig.queen.health.hp == before and not rig.queen.status.dots


def test_coffins_only_break_while_the_barrier_is_on_her(rig):
    rig.settle()
    tile = sorted(rig.court.coffins)[0]
    assert not rig.kit.rules.court.strike(rig.world, tile, [])
    rig.hurt(9999)
    events = rig.break_coffin()
    assert [e.broken for e in events if isinstance(e, CoffinStruckEvent)] == [False, False, True]
    assert tile not in rig.court.coffins and not rig.court.shielded
    assert rig.army(), "a coffin can be broken before the wave is dead"


def test_the_whole_fight_from_throne_to_grave(rig):
    rig.settle()
    for stage, gate in enumerate(gates(rig)):
        rig.hurt(9999)
        assert rig.queen.health.hp == gate and rig.court.waves == stage + 1
        for monster in rig.army()[:3]:
            rig.slay(monster)
        bodies = len(rig.world.remains())
        events = rig.break_coffin()
        bells = [e for e in events if isinstance(e, MonsterTolledEvent)]
        assert len(bells) == (stage == len(MARKS) - 1)
    assert bodies and len(rig.world.remains()) < bodies
    assert not rig.court.coffins and rig.queen.health.gate == 0
    queen, army = rig.queen, rig.army()
    assert army
    events = rig.hurt(9999)
    assert not queen.alive and not rig.world.monsters()
    fallen = {e.eid for e in events if isinstance(e, EntityDiedEvent)}
    assert {m.eid for m in army} <= fallen
    burials = [e for e in events if isinstance(e, QueenActedEvent) and e.act == BURIAL_ACT]
    assert len(burials) == 1 and burials[0].tiles


def test_the_run_is_won_when_she_falls(rig):
    rig.settle()
    for _ in MARKS:
        rig.hurt(9999)
        rig.break_coffin()
    rig.hurt(9999)
    rig.kit.step(rig.timeline, "wait")
    assert rig.world.won


def test_the_dead_crawl_out_slowly_and_pay_nothing(rig):
    rig.place_hero((36, 25))
    rig.settle()
    for _ in range(CRAWL_EVERY * (CRAWL_LIMIT + 2)):
        rig.kit.rules.court.tick(rig.world, [])
    assert len(rig.army()) == CRAWL_LIMIT
    assert {m.monster.kind for m in rig.army()} == {"skeleton"}
    kills = rig.world.kills
    victim = rig.army()[0]
    rig.slay(victim)
    assert not victim.alive and rig.world.kills == kills


def test_leaving_starts_over_but_never_pays_twice(rig):
    rig.settle()
    rig.hurt(9999)
    assert not any(m.monster.summoned for m in rig.army())
    rig.break_coffin()
    BossRules.reset(rig.world)
    assert not rig.army() and len(rig.court.coffins) == len(MARKS)
    assert rig.queen.health.hp == rig.queen.health.base_max_hp
    rig.hurt(9999)
    assert rig.army() and all(m.monster.summoned for m in rig.army())


def test_the_fight_always_plays_out_the_same(kit):
    prints = []
    for _ in range(2):
        rig = CourtRig.create(kit)
        rig.place_hero((36, 22))
        for turn in range(40):
            if turn == 12:
                rig.hurt(9999)
            kit.step(rig.timeline, "wait")
        prints.append(WorldFingerprint.of(rig.world))
    assert prints[0] == prints[1]
