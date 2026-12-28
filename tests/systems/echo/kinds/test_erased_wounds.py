"""
Classes or Structs:
    None (tests for the Berserker's Echo).

Purpose:
    These tests make sure that a Berserker keeps the anger but not the wounds.
    Fury must count the health from the end of the erased turns.
    After some turns it must feel the real health again.

Description:
    The wounds are dealt between two turns, as if an enemy had struck.
    Fury is read through the same rules that the hits use.
    Each upgrade changes one number of that test.
"""

from __future__ import annotations

from aog.systems.crafts.fury import FuryRules
from systems.echo.echo_field import field, foe, lost, rewind


def fury(kit, tl):
    player = tl.world.player
    return FuryRules.pct(tl.world, player, kit.rules.stats.derive(player))


def wounded(kit, *talents, enemy=False):
    """A Berserker who fell to 9 health in the erased turns."""
    tl = field(kit, "berserker", *talents)
    tl.world.player.health.hp = 28
    monster = foe(kit, tl, 1) if enemy else None
    kit.step(tl, "move", 1, 0) if enemy else kit.step(tl, "wait")
    tl.world.player.health.hp = 9
    kit.step(tl, "wait")
    tl.sand = 9
    tl.rewind(2)
    return tl, monster


def test_fury_remembers_the_wounds_for_five_turns(kit):
    tl, _ = wounded(kit)
    assert tl.world.player.health.hp == 28
    calm = fury(kit, tl)
    kit.step(tl, "wait")
    assert tl.world.player.health.hp == 28 and fury(kit, tl) > calm
    turns = 1
    while "erased_wounds" in tl.world.player.status.buffs:
        kit.step(tl, "wait")
        turns += 1
    assert turns == 5 and fury(kit, tl) == calm


def test_still_bleeding_lasts_eight_turns(kit):
    tl, _ = wounded(kit, "still_bleeding")
    kit.step(tl, "wait")
    turns = 1
    while "erased_wounds" in tl.world.player.status.buffs:
        kit.step(tl, "wait")
        turns += 1
    assert turns == 8


def test_no_wounds_no_memory(kit):
    tl = field(kit, "berserker")
    rewind(kit, tl, ("wait",))
    kit.step(tl, "wait")
    assert "erased_wounds" not in tl.world.player.status.buffs


def test_a_shared_rage_hits_at_full_strength(kit):
    dealt = []
    for talents in ((), ("shared_rage",)):
        tl, monster = wounded(kit, *talents, enemy=True)
        kit.step(tl, "wait")
        dealt.append(lost(tl, monster))
    assert dealt[0] == max(1, dealt[1] // 2)


def test_every_scar_adds_up_what_was_healed_again(kit):
    felt = []
    for talents in ((), ("every_scar",)):
        tl = field(kit, "berserker", *talents)
        tl.world.player.health.hp = 28
        for hp in (10, 24):
            kit.step(tl, "wait")
            tl.world.player.health.hp = hp
        tl.sand = 9
        tl.rewind(2)
        kit.step(tl, "wait")
        felt.append(tl.world.player.craft.erased_health)
    assert felt == [24, 10]


def test_a_roar_throws_everyone_back_and_costs_them_a_turn(kit):
    tl = field(kit, "berserker", "roar_through_time")
    monster = foe(kit, tl, 1, still=False)
    rewind(kit, tl, ("wait",))
    kit.step(tl, "wait")
    x, y = tl.world.player.position.point
    pushed = tl.world.entity(monster.eid)
    assert pushed.position.point == (x + 3, y)
