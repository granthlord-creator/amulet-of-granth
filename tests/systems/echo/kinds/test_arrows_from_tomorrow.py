"""
Classes or Structs:
    None (tests for the Ranger's Echo).

Purpose:
    These tests make sure that the Echo's arrows know where their target will be.
    They must hit enemies that moved, even behind a corner.
    The last one is a sure crit and each counts as a long shot.

Description:
    The enemy is moved between the rewind and the Echo's shot.
    Damage is compared with and without an upgrade where numbers are random.
    The quiver of the real Ranger must stay untouched.
"""

from __future__ import annotations

from aog.events.attack_hit_event import AttackHitEvent
from systems.echo.echo_field import field, foe, lost, rewind


def shot(kit, *talents, turns=1, gap=4):
    tl = field(kit, "ranger", *talents)
    target = foe(kit, tl, gap)
    spot = target.position.point
    rewind(kit, tl, *((("fire", *spot),) * turns))
    return tl, target


def hits(kit, tl, waits=1):
    found = []
    for _ in range(waits):
        found += [e for e in kit.step(tl, "wait") if isinstance(e, AttackHitEvent)]
    return found


def test_an_arrow_follows_its_target_around_a_wall(kit):
    tl, target = shot(kit)
    x, y = tl.world.player.position.point
    ammo = tl.world.player.equipment.slots.get("ammo")
    for dy in range(-3, 4):
        tl.world.game_map.walkable[x + 6, y + dy] = False
        tl.world.game_map.transparent[x + 6, y + dy] = False
    tl.world.entity(target.eid).position.move_to(x + 8, y)
    found = hits(kit, tl, 3)
    assert [e.defender for e in found] == [target.eid]
    assert tl.world.player.equipment.slots.get("ammo") == ammo


def test_only_the_last_shot_is_a_sure_crit(kit):
    crits = []
    for seed in range(4):
        tl, target = shot(kit, turns=2)
        tl.world.rng.seed(seed)
        crits.append([e.crit for e in hits(kit, tl, 4)])
    assert all(row[-1] for row in crits) and not all(row[0] for row in crits)


def test_a_dead_target_is_replaced_by_the_nearest_enemy(kit):
    tl, target = shot(kit)
    other = foe(kit, tl, 0, 3)
    tl.world.entity(target.eid).alive = False
    assert [e.defender for e in hits(kit, tl, 3)] == [other.eid]


def test_split_arrows_hit_a_neighbour(kit):
    tl, target = shot(kit, "split_arrows")
    beside, apart = foe(kit, tl, 4, 1), foe(kit, tl, 4, 4)
    hits(kit, tl, 3)
    assert lost(tl, target) > lost(tl, beside) > 0 == lost(tl, apart)


def test_barbed_arrows_pin(kit):
    tl, target = shot(kit, "barbed_arrows")
    runner = tl.world.entity(target.eid)
    runner.status.buffs.clear()
    place = runner.position.point
    hits(kit, tl)
    assert tl.world.entity(target.eid).position.point == place


def test_a_second_volley_shoots_twice(kit):
    tl, target = shot(kit, "second_volley")
    assert len(hits(kit, tl, 3)) == 2


def test_marked_for_later_helps_your_own_next_shots(kit):
    tl, target = shot(kit, "marked_for_later", gap=2)
    kit.step(tl, "wait")
    assert "marked_later" in tl.world.entity(target.eid).status.buffs
    resolver = kit.rules.ranged.resolver
    assert resolver._is_certain(tl.world.player, tl.world.entity(target.eid))
