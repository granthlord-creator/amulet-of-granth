"""
Classes or Structs:
    None (tests for the Ranger's Echo).

Purpose:
    These tests make sure that the quad-shot works without any recorded shot.
    Every enemy may only get one arrow, and no arrow may miss or strike the wrong one.
    The volley has to stay free, whatever the Ranger holds.

Description:
    The Ranger only waits in the erased turns, which used to make this Echo useless.
    Enemies are frozen, so each test decides where they stand.
    Hits are counted from the events, because damage depends on the dice.
"""

from __future__ import annotations

import pytest

from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from systems.echo.echo_field import field, foe, lost, rewind

SPOTS = ((3, 0), (-3, 1), (0, 4), (2, -3), (5, 5), (-5, -4), (6, 1))


def waiting(kit, *talents, foes=1, **options):
    tl = field(kit, "ranger", *talents)
    targets = [foe(kit, tl, *spot, **options) for spot in SPOTS[:foes]]
    rewind(kit, tl, ("wait",))
    return tl, [m.eid for m in targets]


def hits(kit, tl, waits=1):
    events = [e for _ in range(waits) for e in kit.step(tl, "wait")]
    assert not any(isinstance(e, AttackMissedEvent) for e in events)
    return [e.defender for e in events if isinstance(e, AttackHitEvent)]


def wall(tl, dx):
    """A wall from top to bottom with one gap far from the hero."""
    x, y = tl.world.player.position.point
    game_map = tl.world.game_map
    for dy in range(-4, 5):
        game_map.walkable[x + dx, y + dy] = game_map.transparent[x + dx, y + dy] = False


@pytest.mark.parametrize("foes, arrows", [(1, 1), (3, 3), (6, 4)])
def test_each_enemy_gets_one_of_four_arrows(kit, foes, arrows):
    tl, eids = waiting(kit, foes=foes)
    found = hits(kit, tl, 3)
    assert len(found) == len(set(found)) == arrows and set(found) <= set(eids)
    assert not tl.world.echo.active


def test_the_volley_is_free_and_needs_no_arrows(kit):
    tl, _ = waiting(kit)
    ammo = tl.world.player.equipment.slots.get("ammo")
    assert len(hits(kit, tl)) == 1
    assert tl.world.player.equipment.slots.get("ammo") == ammo
    tl = field(kit, "ranger")
    tl.world.player.equipment.slots.pop("ammo")
    foe(kit, tl, 3)
    rewind(kit, tl, ("wait",))
    assert len(hits(kit, tl)) == 1
    assert "ammo" not in tl.world.player.equipment.slots


def test_it_shoots_even_with_a_dagger_in_hand(kit):
    tl = field(kit, "ranger")
    slots = tl.world.player.equipment.slots
    bow = slots["hand1"]
    slots.pop("hand2", None)
    slots["hand1"] = "rusty_dagger"
    tl.world.player.inventory.cells[0] = bow
    foe(kit, tl, 3)
    rewind(kit, tl, ("wait",))
    assert len(hits(kit, tl)) == 1
    assert tl.world.player.equipment.slots["hand1"] == "rusty_dagger"


def test_an_arrow_finds_an_enemy_seen_in_the_erased_turns_around_a_corner(kit):
    found = []
    for before in (True, False):
        tl = field(kit, "ranger")
        if before:
            hidden = foe(kit, tl, 5)
        rewind(kit, tl, ("wait",))
        wall(tl, 3)
        if not before:
            hidden = foe(kit, tl, 5)
        found.append(hits(kit, tl) == [hidden.eid])
    assert found == [True, False]


def test_an_arrow_passes_everyone_but_its_target(kit):
    tl, _ = waiting(kit, foes=0)
    near, far = foe(kit, tl, 2), foe(kit, tl, 4)
    far.status.buffs["falcon_mark"] = 9
    others = [foe(kit, tl, 2, dy) for dy in (1, -1, 2)]
    found = hits(kit, tl)
    assert found.count(far.eid) == 1 and near.eid in found and len(found) == 4
    assert len([m for m in others if m.eid in found]) == 2


def test_the_distance_bonus_counts_up_close(kit):
    damage = []
    for gap in (1, 6):
        tl = field(kit, "ranger")
        target = foe(kit, tl, gap)
        rewind(kit, tl, ("wait",))
        tl.world.rng.seed(5)
        hits(kit, tl)
        damage.append(lost(tl, target))
    assert damage[0] == damage[1] > 0


def test_a_full_quiver_holds_six(kit):
    tl, _ = waiting(kit, "full_quiver", foes=7)
    assert len(set(hits(kit, tl))) == 6


def test_barbed_arrows_pin(kit):
    tl, (eid,) = waiting(kit, "barbed_arrows", still=False)
    place = tl.world.entity(eid).position.point
    hits(kit, tl)
    assert tl.world.entity(eid).position.point == place


def test_one_mark_sends_everything_to_the_toughest(kit):
    tl, eids = waiting(kit, "one_mark", foes=3)
    tl.world.entity(eids[1]).health.hp = 800
    assert hits(kit, tl) == [eids[1]] * 4
    tl, eids = waiting(kit, "one_mark", foes=3)
    tl.world.entity(eids[1]).health.hp = 800
    tl.world.entity(eids[2]).status.buffs["falcon_mark"] = 9
    assert hits(kit, tl) == [eids[2]] * 4


def test_later_arrows_of_one_mark_deal_half(kit):
    for seed in range(5):
        tl, _ = waiting(kit, "one_mark")
        tl.world.rng.seed(seed)
        found = [e for e in kit.step(tl, "wait") if isinstance(e, AttackHitEvent)]
        if not any(e.crit for e in found):
            first, *later = (e.damage for e in found)
            assert len(later) == 3 and all(damage < first for damage in later)
            return
    raise AssertionError("every volley had a crit")


def test_a_second_volley_follows_a_turn_later(kit):
    tl, eids = waiting(kit, "second_volley", foes=2)
    assert sorted(hits(kit, tl)) == sorted(eids)
    assert sorted(hits(kit, tl)) == sorted(eids)
    assert not hits(kit, tl)
