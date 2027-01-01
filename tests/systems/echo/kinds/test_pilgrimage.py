"""
Classes or Structs:
    None (tests for the Paladin's Echo).

Purpose:
    These tests make sure that the walking Holy Ground arrives where the rewind began.
    Nothing may hurt or distract the Echo, because a pilgrimage that stops is worthless.
    Every talent for Holy Ground has to work on this ground too.

Description:
    The Echo walks four tiles over an empty field while the hero stays or follows.
    Enemies are frozen unless a test needs them to act.
    Talents are given directly, so no test depends on levels.
"""

from __future__ import annotations

import pytest

from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.constants import HOLY_BURN_PCT, HOLY_TURNS
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.crafts.pilgrim_ground import PilgrimGround
from aog.systems.crafts.shield_of_faith import ShieldOfFaith
from aog.systems.echo.foe_picker import FoePicker
from aog.systems.traits.guard_rules import GuardRules
from systems.echo.echo_field import field, foe, lost, rewind

STEP = ("move", 1, 0)


def pilgrim(kit, *talents, steps=3):
    """The hero walked to the right and took it back; no steps means they only waited."""
    tl = field(kit, "paladin", *talents)
    rewind(kit, tl, *((STEP,) * steps or (("wait",),)))
    return tl


def wait(kit, tl, turns=1):
    events = []
    for _ in range(turns):
        events += kit.step(tl, "wait")
    return events


def burn(kit, tl):
    return kit.rules.stats.max_hp(tl.world.player) * HOLY_BURN_PCT // 100


def lifetime(kit, tl):
    turns = 0
    while tl.world.echo is None or tl.world.echo.active:
        wait(kit, tl)
        turns += 1
        assert turns < 30
    return turns


def test_the_ground_walks_to_where_the_rewind_began_and_stays(kit):
    tl = pilgrim(kit)
    x, y = tl.world.player.position.point
    for reached in (1, 2, 3, 3):
        wait(kit, tl)
        assert tl.world.echo.body.position.point == (x + reached, y)
        square = {(x + reached + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        assert set(PilgrimGround.of(tl.world).tiles) == square


def test_without_a_step_it_kneels_at_once(kit):
    tl = pilgrim(kit, steps=0)
    wait(kit, tl)
    assert tl.world.echo.spent
    assert GuardRules.on_holy_ground(tl.world, tl.world.player)


def test_it_lasts_five_turns_and_burns_in_each_of_them(kit):
    tl = pilgrim(kit, steps=0)
    victim = foe(kit, tl, 1)
    assert lifetime(kit, tl) == 5
    assert lost(tl, victim) == 5 * burn(kit, tl)
    wait(kit, tl)
    assert lost(tl, victim) == 5 * burn(kit, tl) and PilgrimGround.of(tl.world) is None


def test_a_long_way_leaves_time_to_arrive(kit):
    tl = pilgrim(kit, steps=7)
    x, y = tl.world.player.position.point
    wait(kit, tl, 7)
    assert tl.world.echo.active and tl.world.echo.body.position.point == (x + 7, y)


def test_enemies_ignore_and_cannot_hurt_the_echo(kit):
    tl = pilgrim(kit)
    wait(kit, tl)
    hunter = foe(kit, tl, 2, 1, still=False)
    world = tl.world
    assert FoePicker.pick(world, hunter) is world.hero
    assert world.echo.body not in world.party()
    health = world.echo.body.health.hp
    wait(kit, tl, 3)
    assert tl.world.echo.active and tl.world.echo.body.health.hp == health


def test_it_burns_twice_where_both_grounds_meet(kit):
    tl = pilgrim(kit, steps=0)
    victim = foe(kit, tl, 1)
    assert kit.step(tl, "ability", "holy_ground") is not None
    assert lost(tl, victim) == 2 * burn(kit, tl)
    assert HolyGroundRules.of(tl.world, tl.world.player) is not None


def test_a_broken_oath_takes_the_light_away(kit):
    tl = pilgrim(kit)
    wait(kit, tl)
    kit.rules.abilities.get("holy_ground")._oath.break_it(tl.world, tl.world.player)
    assert PilgrimGround.of(tl.world) is None
    wait(kit, tl, 6)
    assert not tl.world.echo.active
    tl.sand = 9
    tl.rewind(1)
    assert "oath" in kit.rules.echoes.kind_of(tl.world).promise(tl.world, 1)
    wait(kit, tl)
    assert PilgrimGround.of(tl.world) is None


def test_wide_blessing_covers_five_tiles(kit):
    tl = pilgrim(kit, "wide_blessing")
    wait(kit, tl)
    assert len(PilgrimGround.of(tl.world).tiles) == 25


def test_faithful_shield_starts_its_time_again(kit):
    tl = pilgrim(kit, "faithful_shield", steps=0)
    wait(kit, tl, 3)
    assert kit.step(tl, "ability", "aegis") is not None
    assert tl.world.echo.left == 4
    assert lifetime(kit, tl) == 4


def test_chained_enemies_are_dragged_along(kit):
    tl = pilgrim(kit)
    wait(kit, tl)
    near, free = foe(kit, tl, 1, 1), foe(kit, tl, 1, -1)
    near.status.buffs["chained"] = 9
    x, y = tl.world.player.position.point
    wait(kit, tl, 2)
    assert tl.world.entity(near.eid).position.point == (x + 3, y + 1)
    assert tl.world.entity(free.eid).position.point == (x + 1, y - 1)


def test_shield_of_faith_covers_it_without_another_ground(kit):
    tl = pilgrim(kit, "shield_of_faith", steps=0)
    wait(kit, tl)
    assert kit.step(tl, "ability", "shield_of_faith") is not None
    x, y = tl.world.player.position.point
    assert ShieldOfFaith.blocks(tl.world, (x + 5, y), (x, y))


def test_a_crusader_is_followed_after_the_arrival(kit):
    tl = pilgrim(kit, "crusade", "long_road", steps=0)
    for _ in range(4):
        kit.step(tl, *STEP)
    assert tl.world.hero.position.distance_to(tl.world.echo.body.position) <= 1
    assert GuardRules.on_holy_ground(tl.world, tl.world.player)


def test_a_sanctuary_stays_until_you_leave_it(kit):
    tl = pilgrim(kit, "sanctuary", steps=0)
    victim = foe(kit, tl, 1, 1)
    wait(kit, tl, HOLY_TURNS + 4)
    assert tl.world.echo.active and GuardRules.on_holy_ground(tl.world, tl.world.player)
    assert lost(tl, victim) == 5 * burn(kit, tl)
    for _ in range(2):
        kit.step(tl, "move", -1, 0)
    assert PilgrimGround.of(tl.world) is None
    wait(kit, tl)
    assert not tl.world.echo.active


def test_a_long_road_lasts_eight_turns(kit):
    assert lifetime(kit, pilgrim(kit, "long_road")) == 8


def test_alms_heal_only_on_its_ground(kit):
    gained = []
    for steps in (0, 3):
        tl = pilgrim(kit, "alms", steps=steps)
        tl.world.player.health.hp = 100
        wait(kit, tl, 4)
        gained.append(tl.world.player.health.hp - 100)
    share = kit.rules.stats.max_hp(tl.world.player) * 3 // 100
    # Walking away, the Echo leaves the hero behind after its first step.
    assert gained == [4 * share, share]


@pytest.mark.parametrize("kind, moves", [("goblin", True), ("ogre", False)])
def test_make_way_throws_enemies_aside(kit, kind, moves):
    tl = pilgrim(kit, "make_way")
    blocker = foe(kit, tl, 2, kind=kind)
    start = blocker.position.point
    events = wait(kit, tl, 2)
    after = tl.world.entity(blocker.eid)
    assert (after.position.point != start) is moves
    stunned = [e for e in events if isinstance(e, StatusAppliedEvent)]
    assert (blocker.eid, "stunned") in [(e.eid, e.status) for e in stunned]
    if moves:
        assert after.position.y != start[1]


def test_the_journeys_end_burns_for_three_turns_at_once(kit):
    hurt = []
    for talents in ((), ("journeys_end",)):
        tl = pilgrim(kit, *talents, steps=0)
        victim = foe(kit, tl, 1)
        wait(kit, tl)
        hurt.append(lost(tl, victim))
    assert hurt == [burn(kit, tl), 4 * burn(kit, tl)]
