"""
Classes or Structs:
    None. This module holds test functions for the Ranger and their level choices.

Purpose:
    These tests check the class itself and every choice a Ranger can make up to level 20.
    They look at distance, arrows, the falcon, quick feet and the special shots.
    Plain shooting has its own tests, because every class can do that.

Description:
    Each test puts a few tough enemies on an open field.
    Arrows really fly here, so most checks let one turn pass first.
    The enemies have so much health that nothing dies by accident.
"""

from __future__ import annotations

import pytest

from aog.systems.ranged.constants import BLINDED, FALCON_MARK
from aog.systems.ranged.distance_rules import DistanceRules


def ranger(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "ranger"))
    player = world.player
    player.progression.talents.extend(talents)
    player.equipment.slots["hand1"] = "cracked_hunting_bow"
    player.progression.stats["vit"] = 200
    player.health.hp = kit.rules.stats.max_hp(player)
    world.floor_items.clear()
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", energy: int = -100000):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = 5000
    monster.awareness.notice((x, y))
    monster.energy.energy = energy
    return monster


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def arrows(kit, world) -> int:
    return kit.rules.ranged.stacks.count(world.player.equipment.slots.get("ammo"))


def test_a_ranger_starts_ready_to_shoot(kit):
    world = kit.world(1, "ranger")
    assert world.player.equipment.slots["hand1"] == "cracked_shortbow"
    assert kit.rules.ranged.damage_text(world.player)
    assert kit.rules.ranged.fire_label(world.player) == "Fire Bow" and arrows(kit, world) == 30
    assert "rusty_dagger" in world.player.inventory.cells
    assert kit.rules.abilities.for_player(world.player) == ("falcon", "disengage")


@pytest.mark.parametrize("tiles, pct", [(1, 60), (2, 100), (3, 100), (4, 110), (8, 150), (11, 150)])
def test_distance_decides_the_damage(kit, tiles, pct):
    mods = kit.rules.modifiers.of(ranger(kit).player)
    assert DistanceRules.pct(mods, (0, 0), (tiles, 0)) == pct
    other = kit.rules.modifiers.of(kit.world(1, "rogue").player)
    assert DistanceRules.pct(other, (0, 0), (tiles, 0)) == 100


def test_shots_from_afar_hurt_more(kit):
    dealt = {}
    for tiles in (1, 3, 7):
        world = ranger(kit)
        world.player.equipment.slots["hand1"] = "void_hunting_bow"
        world.player.progression.stats["dex"] = 0
        orc = foe(kit, world, tiles)
        for _ in range(8):
            assert kit.perform(world, "fire", *orc.position.point) is not None
        dealt[tiles] = lost(orc)
    assert dealt[1] < dealt[3] < dealt[7]


def test_melee_weapons_are_weak(kit):
    power = {}
    for key in ("ranger", "rogue"):
        player = kit.world(3, key).player
        player.equipment.slots = {"hand1": "void_sword"}
        player.progression.stats["str"] = 10
        power[key] = kit.rules.stats.derive(player).phys_min
    assert power["ranger"] == power["rogue"] * 75 // 100


def test_a_fletcher_only_fills_up_an_empty_quiver(kit):
    for held, after in ((30, 30), (25, 25), (15, 20), (4, 14), (0, 10)):
        world = ranger(kit)
        worn = world.player.equipment.slots
        worn["ammo"] = kit.rules.ranged.stacks.with_count("arrows", held)
        if not held:
            del worn["ammo"]
        kit.rules.floors.enter(world, 2)
        assert arrows(kit, world) == after
        kit.rules.floors.enter(world, 1)
        assert arrows(kit, world) == after


def test_a_blinded_enemy_loses_the_hero(kit):
    for falcon in (False, True):
        world = ranger(kit)
        orc = foe(kit, world, 6, energy=0)
        if falcon:
            assert kit.perform(world, "ability", "falcon", *orc.position.point) is not None
            assert orc.awareness.blind_goal is not None
        kit.perform(world, "move", 0, 1)
        orc.awareness.notice(world.player.position.point)
        orc.awareness.blind_goal = orc.position.point
        spot = orc.position.point
        kit.perform(world, "wait")
        assert (orc.position.point == spot) is falcon


def test_a_blinded_archer_cannot_shoot(kit):
    shots = {}
    for falcon in (False, True):
        world = ranger(kit)
        archer = foe(kit, world, 5, kind="skeleton_archer", energy=0)
        shots[falcon] = 0
        for _ in range(12):
            if falcon:
                archer.status.buffs[BLINDED] = 3
            kit.perform(world, "wait")
            shots[falcon] += sum(p.owner_eid == archer.eid for p in world.projectiles)
    assert shots[False] > 0 and not shots[True]


def test_the_falcon_blinds_bosses_for_two_turns(kit):
    world = ranger(kit)
    boss = foe(kit, world, 5)
    boss.monster.boss = True
    kit.rules.abilities.get("falcon").activate(world, world.player, [], boss.position.point)
    assert boss.status.buffs[BLINDED] == 2 and not lost(boss)


def test_a_keen_falcon_promises_one_crit(kit):
    world = ranger(kit, "keen_falcon")
    orc = foe(kit, world, 3)
    falcon = kit.rules.abilities.get("falcon")
    crits = []
    for _ in range(10):
        falcon.activate(world, world.player, [], orc.position.point)
        assert FALCON_MARK in orc.status.buffs
        events = kit.perform(world, "fire", *orc.position.point)
        crits += [e.crit for e in events if type(e).__name__ == "AttackHitEvent"]
        assert FALCON_MARK not in orc.status.buffs
    assert crits == [True] * 10


def test_disengage_shoots_and_leaps_away(kit):
    world = ranger(kit, "light_feet")
    player, orc = world.player, foe(kit, world, 1)
    speed = kit.rules.stats.speed(player)
    x, y = player.position.point
    assert kit.perform(world, "ability", "disengage", *orc.position.point) is not None
    assert player.position.point == (x - 3, y)
    assert lost(orc) > 0 and arrows(kit, world) == 29
    assert kit.rules.stats.speed(player) == speed + 5


def test_disengage_needs_somebody_close(kit):
    world = ranger(kit)
    orc = foe(kit, world, 2)
    assert kit.perform(world, "ability", "disengage", *orc.position.point) is None


def test_volley_hits_the_group_with_one_arrow(kit):
    world = ranger(kit, "volley")
    group = [foe(kit, world, 5, dy) for dy in (-1, 0, 1)]
    alone = foe(kit, world, 5, 3)
    tile = kit.rules.abilities.auto_tile(world, world.player, "volley")
    assert kit.perform(world, "ability", "volley", *tile) is not None
    assert all(map(lost, group)) and not lost(alone) and arrows(kit, world) == 29


def test_a_pinned_enemy_stays_where_it_is(kit):
    world = ranger(kit, "pinning_shot")
    orc = foe(kit, world, 6, energy=-120)
    spot = orc.position.point
    assert kit.perform(world, "ability", "pinning_shot", *spot) is not None
    for _ in range(3):
        kit.perform(world, "wait")
        assert orc.position.point == spot
    for _ in range(3):
        kit.perform(world, "wait")
    assert orc.position.point != spot


def test_a_boss_is_pinned_for_one_full_turn(kit):
    world = ranger(kit, "pinning_shot")
    boss = foe(kit, world, 6)
    boss.monster.boss = True
    assert kit.perform(world, "ability", "pinning_shot", *boss.position.point) is not None
    assert boss.status.buffs["rooted"] == 1


def test_ricochet_bounces_twice(kit):
    world = ranger(kit, "ricochet")
    world.player.equipment.slots["hand1"] = "void_hunting_bow"
    chain = [foe(kit, world, dx, dy) for dx, dy in ((4, 0), (5, 2), (4, 4), (4, 6))]
    assert kit.perform(world, "ability", "ricochet", *chain[0].position.point) is not None
    hurt = [lost(m) for m in chain]
    assert hurt[0] > hurt[1] > 0 and hurt[2] > 0 and hurt[3] == 0


def test_driving_shot_throws_an_enemy_back(kit):
    world = ranger(kit, "driving_shot")
    orc = foe(kit, world, 3)
    x, y = orc.position.point
    energy = orc.energy.energy
    assert kit.perform(world, "ability", "driving_shot", x, y) is not None
    assert orc.position.point == (x + 3, y) and orc.energy.energy - energy > 80


def test_driving_shot_stuns_whoever_crashes(kit):
    world = ranger(kit, "driving_shot")
    orc, wall = foe(kit, world, 3), foe(kit, world, 5)
    x, y = orc.position.point
    energy = orc.energy.energy
    assert kit.perform(world, "ability", "driving_shot", x, y) is not None
    # The shot took a whole turn, and the crash ate nearly all the time the orc got for it.
    assert orc.position.point == (x + 1, y) and orc.energy.energy - energy < 20
    assert wall.position.point == (x + 2, y)


def test_driving_shot_only_slows_giants(kit):
    world = ranger(kit, "driving_shot")
    troll = foe(kit, world, 3, kind="troll")
    spot = troll.position.point
    assert kit.perform(world, "ability", "driving_shot", *spot) is not None
    assert troll.position.point == spot and "slowed" in troll.status.buffs


def test_an_eagle_eye_sees_and_shoots_farther(kit):
    for talents, far in (((), 7), (("eagle_eye",), 10)):
        world = ranger(kit, *talents)
        kit.rules.fov.update(world)
        orc = foe(kit, world, 10)
        x, y = world.player.position.point
        assert world.is_visible(*orc.position.point) is bool(talents)
        assert kit.rules.ranged.unavailable(world, world.player, (x + far, y)) is None
        assert kit.rules.ranged.unavailable(world, world.player, (x + far + 1, y)) is not None
        orc.awareness.forget()
        assert kit.rules.stealth.notice_chance(world, orc) == 0


def test_a_skirmisher_shoots_fast_after_a_step(kit):
    world = ranger(kit, "skirmisher")
    orc = foe(kit, world, 5)

    def shoot() -> int:
        start = world.time
        assert kit.perform(world, "fire", *orc.position.point) is not None
        return world.time - start

    usual = shoot()
    kit.perform(world, "move", 0, 1)
    assert shoot() == usual // 2
    kit.perform(world, "move", 0, -1)
    assert shoot() == usual
    for _ in range(3):
        kit.perform(world, "wait")
    assert shoot() == usual
    kit.perform(world, "move", 0, 1)
    assert shoot() == usual // 2


def test_tricks_need_arrows(kit):
    world = ranger(kit, "volley")
    foe(kit, world, 5)
    del world.player.equipment.slots["ammo"]
    reason = kit.rules.abilities.unavailable(world, world.player, "volley")
    assert reason is not None and "arrows" in reason
