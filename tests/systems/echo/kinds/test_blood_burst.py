"""
Classes or Structs:
    None (tests for the Blood Warlock's Echo).

Purpose:
    These tests make sure that the end of this Echo is worth waiting for.
    The burst must come whether the Echo faded or was cut down, and only once.
    It really heals, unlike everything else a Blood Warlock does.

Description:
    The Echo waits one turn beside an enemy and then ends.
    Healing is measured on a hero who lacks most of the health.
    The upgrades change the reach, the healing or the curses.
"""

from __future__ import annotations

from aog.systems.crafts.curse_rules import CurseRules
from systems.echo.echo_field import field, foe, lost, rewind


def burst(kit, *talents, gap=2, fall=False):
    tl = field(kit, "blood_warlock", *talents)
    victim = foe(kit, tl, gap)
    tl.world.player.health.hp = 5
    rewind(kit, tl, ("wait",), ("wait",))
    kit.step(tl, "wait")
    if fall:
        tl.world.echo.body.alive = False
    kit.step(tl, "wait")
    kit.step(tl, "wait")
    return tl, tl.world.entity(victim.eid)


def test_it_bursts_and_really_heals(kit):
    for fall in (False, True):
        tl, victim = burst(kit, fall=fall)
        dealt = lost(tl, victim)
        assert dealt > 0
        assert tl.world.player.health.hp >= 5 + dealt // 2


def test_the_reach_is_two_tiles_and_three_with_blood_rain(kit):
    assert lost(*burst(kit, gap=3)) == 0
    assert lost(*burst(kit, "red_rain", gap=3)) > 0


def test_a_feast_heals_for_everything(kit):
    healed = [burst(kit, *t)[0].world.player.health.hp for t in ((), ("feast",))]
    assert healed[1] > healed[0]


def test_open_veins_curse_the_survivors(kit):
    assert not CurseRules.is_cursed(burst(kit)[1])
    assert CurseRules.is_cursed(burst(kit, "open_veins")[1])


def test_a_blood_twin_harvests_without_ending_the_curses(kit):
    tl, victim = burst(kit, "open_veins", "blood_twin")
    assert CurseRules.is_cursed(victim)
    assert lost(tl, victim) > lost(*burst(kit, "open_veins"))
