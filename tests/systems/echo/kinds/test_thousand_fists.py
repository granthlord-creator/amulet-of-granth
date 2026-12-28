"""
Classes or Structs:
    None (tests for the Monk's Echo).

Purpose:
    These tests make sure that many copies strike at once and use each enemy as a weapon.
    Two or more enemies crash together, while a lone one takes every blow.
    A copy that stays behind is the only thing left after the first moment.

Description:
    The enemies stand on different sides of the Monk, so the crash has to bring them together.
    Every copy publishes an event, which the tests count.
    The upgrades add a copy, a choice, wider damage or time.
"""

from __future__ import annotations

from aog.events.shadow_struck_event import ShadowStruckEvent
from systems.echo.echo_field import field, foe, lost, rewind


def strike(kit, tl, turns=3):
    rewind(kit, tl, *((("wait",),) * turns))
    events = kit.step(tl, "wait")
    return [e.target for e in events if isinstance(e, ShadowStruckEvent)]


def test_each_copy_takes_another_enemy_and_they_crash_together(kit):
    tl = field(kit, "monk")
    foes = [foe(kit, tl, 4), foe(kit, tl, -4), foe(kit, tl, 0, 4)]
    struck = strike(kit, tl)
    assert sorted(struck) == [m.eid for m in foes]
    spots = [tl.world.entity(m.eid).position for m in foes]
    assert all(a.distance_to(b) <= 2 for a in spots for b in spots)
    assert all(lost(tl, m) for m in foes)
    kit.step(tl, "wait")
    assert not tl.world.echo.active


def test_one_rewound_turn_is_one_copy(kit):
    tl = field(kit, "monk")
    foe(kit, tl, 2), foe(kit, tl, -2)
    assert len(strike(kit, tl, 1)) == 1


def test_a_lone_enemy_takes_every_blow_but_no_kick(kit):
    tl = field(kit, "monk")
    lone = foe(kit, tl, 3)
    place = lone.position.point
    assert strike(kit, tl) == [lone.eid] * 3
    assert tl.world.entity(lone.eid).position.point == place


def test_a_crash_costs_a_turn(kit):
    tl = field(kit, "monk")
    walkers = [foe(kit, tl, 5, still=False), foe(kit, tl, -5, still=False)]
    strike(kit, tl)
    spots = [tl.world.entity(m.eid).position for m in walkers]
    assert spots[0].distance_to(spots[1]) == 1


def test_a_fourth_shadow_strikes_too(kit):
    tl = field(kit, "monk", "fourth_shadow")
    foe(kit, tl, 3)
    assert len(strike(kit, tl)) == 4


def test_an_open_palm_chooses_the_place(kit):
    tl = field(kit, "monk", "open_palm")
    foes = [foe(kit, tl, 3), foe(kit, tl, -3)]
    x, y = tl.world.player.position.point
    rewind(kit, tl, ("wait",), ("wait",))
    assert kit.step(tl, "send_echo", x, y + 5) is not None
    kit.step(tl, "wait")
    for monster in foes:
        spot = tl.world.entity(monster.eid).position
        assert max(abs(spot.x - x), abs(spot.y - y - 5)) <= 1


def test_a_collapse_hurts_the_ones_beside_it(kit):
    hurt = []
    for talents in ((), ("collapse",)):
        tl = field(kit, "monk", *talents)
        foe(kit, tl, 3), foe(kit, tl, -3)
        x, y = tl.world.player.position.point
        far = [foe(kit, tl, dx, 7) for dx in range(-3, 4)]
        rewind(kit, tl, ("wait",), ("wait",))
        tl.world.echo_aim = (x, y + 6)
        kit.step(tl, "wait")
        hurt.append(sum(lost(tl, m) > 0 for m in far))
    assert hurt[0] == 0 < hurt[1]


def test_the_last_shadow_fights_on(kit):
    tl = field(kit, "monk", "last_shadow")
    lone = foe(kit, tl, 3)
    strike(kit, tl)
    before = lost(tl, lone)
    assert tl.world.echo.active and tl.world.echo.left == 3
    for _ in range(6):
        kit.step(tl, "wait")
    assert not tl.world.echo.active and lost(tl, lone) > before
