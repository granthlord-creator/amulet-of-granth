"""
Classes or Structs:
    None (tests for the Rogue's Echo).

Purpose:
    These tests make sure that the Fall Guy is a real way out of a fight.
    The enemies must follow the Echo and leave the Rogue alone.
    The Rogue's first stab must be a backstab, and nothing is free after that.

Description:
    The hunting enemies move for real, so the tests look at where they end up.
    The orders are given with the same command as a click.
    The upgrades are tested one by one.
"""

from __future__ import annotations

from aog.core.constants import TICK
from aog.events.attack_hit_event import AttackHitEvent
from aog.systems.echo.foe_picker import FoePicker
from systems.echo.echo_field import field, foe, lost, rewind


def sent(kit, *talents, to=(8, 0), still=False, at=(3, 0)):
    tl = field(kit, "rogue", *talents)
    hunter = foe(kit, tl, *at, still=still)
    rewind(kit, tl, ("wait",))
    x, y = tl.world.player.position.point
    assert kit.step(tl, "send_echo", x + to[0], y + to[1]) is not None
    return tl, tl.world.entity(hunter.eid)


def test_the_echo_runs_where_it_was_sent_and_takes_the_enemies_along(kit):
    tl, _ = sent(kit, at=(-3, 0))
    x, y = tl.world.player.position.point
    kit.step(tl, "wait")
    hero = tl.world.player
    assert "hidden" in hero.status.buffs and hero.health.hp == 300
    for _ in range(3):
        kit.step(tl, "wait")
    assert tl.world.echo.body.position.point == (x + 8, y)
    hunter = tl.world.monsters()[0]
    assert hunter.eid in tl.world.echo.foes
    assert FoePicker.pick(tl.world, hunter) is tl.world.echo.body
    assert hero.health.hp == 300


def test_it_fights_for_five_turns_and_the_hunters_lose_the_trail(kit):
    tl, hunter = sent(kit, to=(2, 1), at=(3, 1), still=True)
    start = tl.world.time
    while tl.world.echo is None or tl.world.echo.active:
        kit.step(tl, "wait")
    assert (tl.world.time - start - 1) // TICK == 5 and lost(tl, hunter) > 0


def test_the_first_stab_is_a_backstab_and_wakes_the_victim(kit):
    tl, hunter = sent(kit, still=True, at=(1, 0))
    kit.step(tl, "wait")
    events = kit.step(tl, "move", 1, 0)
    hero = tl.world.player.eid
    stabs = [e for e in events if isinstance(e, AttackHitEvent) and e.attacker == hero]
    assert stabs[0].backstab
    assert hunter.eid not in tl.world.echo.foes
    assert not {"hidden", "ambush"} & set(tl.world.player.status.buffs)


def test_an_order_must_be_a_tile_in_sight(kit):
    tl = field(kit, "rogue")
    rewind(kit, tl, ("wait",))
    x, y = tl.world.player.position.point
    assert kit.step(tl, "send_echo", x + 13, y) is None
    tl.world.game_map.walkable[x + 2, y] = False
    assert kit.step(tl, "send_echo", x + 2, y) is None
    assert kit.step(field(kit, "warrior"), "send_echo", x + 1, y) is None


def test_without_orders_it_runs_far_away(kit):
    tl = field(kit, "rogue")
    foe(kit, tl, 2)
    rewind(kit, tl, ("wait",))
    kit.step(tl, "wait")
    body, hero = tl.world.echo.body, tl.world.player
    assert body.position.distance_to(hero.position) == 2


def test_loud_mouth_calls_the_ones_who_never_saw_you(kit):
    for talents in ((), ("loud_mouth",)):
        tl = field(kit, "rogue", *talents)
        sleeper = foe(kit, tl, 6, aware=False)
        rewind(kit, tl, ("wait",))
        kit.step(tl, "wait")
        assert (sleeper.eid in tl.world.echo.foes) is bool(talents)


def test_loaded_sleeves_throw_kunai_at_the_hunters(kit):
    tl, hunter = sent(kit, "loaded_sleeves", still=True, at=(5, 3), to=(0, 6))
    held = tl.world.player.craft.kunai
    for _ in range(3):
        kit.step(tl, "wait")
    assert lost(tl, hunter) > 0 and tl.world.player.craft.kunai == held


def test_a_long_con_hides_you_as_long_as_the_echo_lives(kit):
    hidden = {}
    for talents in ((), ("long_con",)):
        tl, _ = sent(kit, *talents, still=True, at=(6, 6))
        for _ in range(4):
            kit.step(tl, "wait")
        assert tl.world.echo.active
        hidden[talents] = "hidden" in tl.world.player.status.buffs
    assert hidden == {(): False, ("long_con",): True}


def test_the_last_laugh_poisons_whoever_hit_the_echo(kit):
    tl, hunter = sent(kit, "last_laugh", to=(2, 1), at=(3, 1), still=True)
    kit.step(tl, "wait")
    tl.world.echo.hitters.append(hunter.eid)
    tl.world.echo.body.alive = False
    kit.step(tl, "wait")
    assert "venom" in tl.world.entity(hunter.eid).status.dots
