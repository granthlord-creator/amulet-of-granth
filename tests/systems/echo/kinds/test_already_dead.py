"""
Classes or Structs:
    None (tests for the Warrior's Echo).

Purpose:
    These tests make sure that the Warrior's Echo keeps its promise and no more.
    One doomed enemy dies on time wherever it went, and all others survive.
    An enemy that lives on because the Echo fell is part of the bargain.

Description:
    Enemies have so little health that every recorded blow kills one.
    Afterwards they get their health back, so only the doom itself can kill them.
    The upgrades are tested with the same fight.
"""

from __future__ import annotations

from aog.systems.crafts.foe_strength import FoeStrength
from aog.systems.echo.constants import DEAD_MAN, DOOMED
from systems.echo.echo_field import field, foe, rewind


def killing(kit, *talents, count=2):
    """A Warrior who killed enemies on both sides, one each turn, and took it all back."""
    tl = field(kit, "warrior", *talents)
    foes = [foe(kit, tl, dx, hp=hp) for dx, hp in ((1, 1), (-1, 2))[:count]]
    for monster, tough in zip(foes, (90, 60)):
        monster.health.base_max_hp = tough
    rewind(kit, tl, *(("move", 1, 0), ("move", -1, 0))[:count])
    for monster in foes:
        tl.world.entity(monster.eid).health.hp = 90
        tl.world.entity(monster.eid).combat.base_defense = 0
    return tl, [m.eid for m in foes]


def test_only_the_toughest_victim_dies_even_after_it_moved(kit):
    tl, (tough, weak) = killing(kit)
    x, y = tl.world.player.position.point
    tl.world.entity(tough).position.move_to(x + 5, y + 3)
    kit.step(tl, "wait")
    assert not tl.world.entity(tough).alive
    kit.step(tl, "wait")
    assert tl.world.entity(weak).alive and tl.world.entity(weak).health.hp < 90
    assert tl.world.kills == 1 and tl.world.player.progression.xp > 0


def test_the_kill_comes_in_the_same_turn_as_before(kit):
    tl = field(kit, "warrior")
    victim = foe(kit, tl, 1, hp=1)
    rewind(kit, tl, ("wait",), ("wait",), ("move", 1, 0))
    for alive in (True, True, False):
        kit.step(tl, "wait")
        assert tl.world.entity(victim.eid).alive is alive


def test_a_fallen_echo_loses_its_kill(kit):
    tl = field(kit, "warrior")
    victim = foe(kit, tl, 1, hp=1)
    rewind(kit, tl, ("wait",), ("move", 1, 0))
    kit.step(tl, "wait")
    assert DOOMED in tl.world.entity(victim.eid).status.buffs
    tl.world.echo.body.alive = False
    kit.step(tl, "wait")
    assert tl.world.echo.over and tl.world.entity(victim.eid).alive
    assert DOOMED not in tl.world.entity(victim.eid).status.buffs


def test_two_graves_dooms_both(kit):
    tl, foes = killing(kit, "two_graves")
    kit.step(tl, "wait")
    kit.step(tl, "wait")
    assert not any(tl.world.entity(eid).alive for eid in foes)


def test_swift_fate_kills_at_once(kit):
    tl = field(kit, "warrior", "swift_fate")
    victim = foe(kit, tl, 1, hp=1)
    rewind(kit, tl, ("wait",), ("wait",), ("move", 1, 0))
    kit.step(tl, "wait")
    assert not tl.world.entity(victim.eid).alive


def test_a_dead_man_walking_hits_half_as_hard(kit):
    tl = field(kit, "warrior", "dead_man_walking")
    victim = foe(kit, tl, 1, hp=1)
    rewind(kit, tl, ("wait",), ("move", 1, 0))
    kit.step(tl, "wait")
    monster = tl.world.entity(victim.eid)
    assert DEAD_MAN in monster.status.buffs
    assert FoeStrength.soften(monster, 40) == 20


def test_a_stand_in_fights_on_for_three_turns(kit):
    tl = field(kit, "warrior", "stand_in")
    foe(kit, tl, 1, hp=1)
    other = foe(kit, tl, 2, 1)
    rewind(kit, tl, ("move", 1, 0))
    kit.step(tl, "wait")
    assert tl.world.echo.active and tl.world.echo.left == 3
    for _ in range(6):
        kit.step(tl, "wait")
    assert not tl.world.echo.active and tl.world.entity(other.eid).health.hp < 500
