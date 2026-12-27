"""
Classes or Structs:
    None. This module contains tests for the Holy Ground of a grown Paladin.

Purpose:
    These tests pin down everything that a Paladin's talents change about Holy Ground.
    A ground may be wide, renewed, moving or lasting, but there is never more than one.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts a Paladin with the wanted talents into an open field.
    Enemies get plenty of health and no energy, unless the test needs them to act.
    Turns pass by waiting, so the real clock moves the zones, the buffs and the recharges.
"""

from __future__ import annotations

import pytest

from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.crafts.holy_retribution import HolyRetribution
from aog.systems.traits.guard_rules import GuardRules


def paladin(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "paladin"))
    world.player.progression.talents.extend(talents)
    world.player.progression.stats["vit"] = 200
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", energy: int = -100000):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = 5000
    monster.awareness.notice((x, y))
    monster.energy.energy = energy
    return monster


def bless(kit, world):
    assert kit.perform(world, "ability", "holy_ground") is not None
    ground = HolyGroundRules.of(world, world.player)
    assert ground is not None
    return ground


def wait(kit, world, turns: int) -> None:
    for _ in range(turns):
        kit.perform(world, "wait")


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def test_the_unholy_burn_twice_as_hard(kit):
    world = paladin(kit)
    orc, bones = foe(kit, world, 1), foe(kit, world, -1, kind="skeleton")
    bless(kit, world)
    assert lost(orc) > 0 and lost(bones) == 2 * lost(orc)


def test_wide_blessing_covers_five_by_five(kit):
    assert len(bless(kit, paladin(kit)).tiles) == 9
    world = paladin(kit, "wide_blessing")
    edge, outside = foe(kit, world, 2, 2), foe(kit, world, 3)
    assert len(bless(kit, world).tiles) == 25
    assert lost(edge) and not lost(outside)


def test_faithful_shield_renews_only_the_ground_you_stand_on(kit):
    world = paladin(kit, "faithful_shield")
    ground = bless(kit, world)
    wait(kit, world, 4)
    left = ground.turns_left
    kit.rules.abilities.get("aegis").activate(world, world.player, [])
    assert left < ground.turns_left == 8
    wait(kit, world, 3)
    left = ground.turns_left
    x, y = world.player.position.point
    world.player.position.move_to(x + 4, y)
    kit.rules.abilities.get("aegis").activate(world, world.player, [])
    assert ground.turns_left == left


def test_aegis_alone_does_not_renew(kit):
    world = paladin(kit)
    ground = bless(kit, world)
    wait(kit, world, 3)
    left = ground.turns_left
    kit.rules.abilities.get("aegis").activate(world, world.player, [])
    assert ground.turns_left == left


def test_a_crusade_moves_with_the_hero_and_burns_for_half(kit):
    plain = bless(kit, paladin(kit))
    world = paladin(kit, "crusade")
    ground = bless(kit, world)
    assert ground.power == plain.power // 2
    for _ in range(3):
        assert kit.perform(world, "move", 1, 0) is not None
        assert ground.covers(world.player.position.point)
    x, y = world.player.position.point
    assert set(ground.tiles) == {(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    wait(kit, world, 8)
    assert not world.zones


def test_a_sanctuary_lasts_until_you_leave_it(kit):
    world = paladin(kit, "sanctuary")
    orc = foe(kit, world, 1)
    ground = bless(kit, world)
    full = world.cooldowns["holy_ground"]
    wait(kit, world, 9)
    burnt = lost(orc)
    wait(kit, world, 5)
    assert burnt == lost(orc) == 8 * ground.data["burn"]
    assert GuardRules.on_holy_ground(world, world.player)
    assert world.cooldowns["holy_ground"] == full
    for _ in range(3):
        kit.perform(world, "move", -1, 0)
    assert not world.zones
    assert world.cooldowns["holy_ground"] < full


def test_a_renewed_sanctuary_burns_again(kit):
    world = paladin(kit, "sanctuary", "faithful_shield")
    orc = foe(kit, world, 1)
    bless(kit, world)
    wait(kit, world, 12)
    burnt = lost(orc)
    assert kit.perform(world, "ability", "aegis") is not None
    assert lost(orc) > burnt


def test_there_is_never_a_second_holy_ground(kit):
    world = paladin(kit)
    bless(kit, world)
    world.cooldowns["holy_ground"] = 0
    bless(kit, world)
    assert len(world.zones) == 1


@pytest.mark.parametrize("talent", ["crusade", "sanctuary"])
def test_poison_ends_every_kind_of_holy_ground(kit, talent):
    world = paladin(kit, talent)
    bless(kit, world)
    assert kit.perform(world, "use", kit.put(world, "potion_poison")) is not None
    assert not world.zones


def test_retribution_never_beats_your_own_health(kit):
    assert HolyRetribution.power(30, 100) == 30
    assert HolyRetribution.power(400, 100) == 100
