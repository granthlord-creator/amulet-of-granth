"""
Classes or Structs:
    None: Tests for the five attacks of Queen Ossaria.

Purpose:
    These tests check that every attack can be read and answered.
    Stepping out of the marks must always save the hero.
    Her calm turns between two attacks are part of the promise.

Description:
    Attacks are started directly and then played out with real turns.
    The Queen is kept from acting where only the attack itself matters.
    The runs are seeded and therefore always the same.
"""

from __future__ import annotations

import pytest

from aog.ai.behaviours.queen_behaviour import QueenBehaviour
from aog.systems.court import constants as c
from aog.systems.court.queen_attacks import QueenAttacks
from systems.court.court_rig import CourtRig


@pytest.fixture
def rig(kit):
    rig = CourtRig.create(kit)
    rig.queen.position.move_to(36, 22)
    rig.place_hero((36, 24))
    rig.settle()
    return rig


@pytest.fixture
def attacks(rig):
    return QueenAttacks(rig.kit.rules.zones, rig.kit.rules.projectiles)


def wait(rig, turns):
    """Let turns pass while the Queen herself does nothing."""
    before = rig.world.player.health.hp
    for _ in range(turns):
        rig.queen.energy.energy = -1000
        rig.court.until_spawn = 99
        rig.kit.step(rig.timeline, "wait")
    return before - rig.world.player.health.hp


def test_the_sweep_marks_every_tile_around_her(rig, attacks):
    attacks.sweep(rig.world, rig.queen, [])
    zone = next(z for z in rig.world.zones if z.effect_key == c.SWEEP_ZONE)
    assert len(zone.tiles) == 8 and rig.queen.position.point not in zone.tiles
    assert attacks.busy(rig.world, rig.queen)
    assert wait(rig, c.SWEEP_TURNS + 1) == 0


def test_the_sweep_hits_whoever_stays(rig, attacks):
    rig.place_hero((36, 23))
    attacks.sweep(rig.world, rig.queen, [])
    assert wait(rig, c.SWEEP_TURNS - 1) == 0
    assert wait(rig, 1) > 0


def test_grave_hands_hold_the_hero(rig, attacks):
    attacks.hands(rig.world, rig.queen, [])
    assert wait(rig, c.HANDS_TURNS) > 0
    assert "rooted" in rig.world.player.status.buffs
    here = rig.world.player.position.point
    rig.queen.energy.energy = -1000
    rig.kit.step(rig.timeline, "move", 0, 1)
    assert rig.world.player.position.point == here


def test_the_veil_spares_whoever_hides(rig, attacks):
    rig.queen.position.move_to(36, 14)
    seen = attacks.seen_from(rig.world, rig.queen.position.point)
    hall = [(x, y) for y in range(14, 28) for x in range(28, 45)]
    hidden = next(p for p in hall if rig.world.game_map.walkable[p] and p not in seen)
    rig.place_hero(hidden)
    attacks.veil(rig.world, rig.queen, [])
    assert wait(rig, c.VEIL_TURNS + 1) == 0
    rig.place_hero((36, 20))
    attacks.veil(rig.world, rig.queen, [])
    assert wait(rig, c.VEIL_TURNS) == c.VEIL_POWER
    assert "sloth" in rig.world.player.status.buffs


def test_roses_leave_the_hero_one_action(rig, attacks):
    rig.place_hero((36, 27))
    attacks.roses(rig.world, rig.queen, [])
    assert len(rig.world.projectiles) == 3
    rig.world.player.position.move_to(35, 28)
    assert wait(rig, 4) == 0
    rig.place_hero((36, 27))
    attacks.roses(rig.world, rig.queen, [])
    assert wait(rig, 3) > 0


def test_flame_bursts_where_the_hero_stood(rig, attacks):
    rig.place_hero((36, 26))
    attacks.flame(rig.world, rig.queen, [])
    rig.place_hero((37, 26))
    assert wait(rig, 5) > 0


def test_veil_and_flame_wait_for_their_stage(rig, attacks):
    behaviour = QueenBehaviour(attacks)
    names = {a.__name__ for a in behaviour._choices(rig.world, rig.queen)}
    assert names == {"roses", "hands"}
    rig.court.waves = c.VEIL_AFTER
    assert [a.__name__ for a in behaviour._choices(rig.world, rig.queen)] == ["veil"]
    rig.queen.status.buffs[c.VEIL_KEY] = 5
    names = {a.__name__ for a in behaviour._choices(rig.world, rig.queen)}
    assert names == {"roses", "hands", "flame"}
    rig.court.shielded = True
    names = {a.__name__ for a in behaviour._choices(rig.world, rig.queen)}
    assert names == {"roses", "hands"}


def test_she_rests_between_two_attacks(rig, attacks):
    behaviour = QueenBehaviour(attacks)
    assert behaviour.try_act(rig.world, rig.queen, [])
    assert rig.queen.status.buffs[c.CALM_KEY] > c.CALM_TURNS
    assert not behaviour.try_act(rig.world, rig.queen, [])
