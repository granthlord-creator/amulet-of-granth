"""
Classes or Structs:
    None

Purpose:
    These tests check what each bow and crossbow does on top of its damage.
    Longbows open a fight, repeating crossbows run empty and heavy bolts go through a line.
    Shots of abilities must stay as they were.

Description:
    Every test shoots through the real fire command and waits until the missile has landed.
    Crits are switched off, and enemies are frozen so they stay in line.
    The magazine is checked by the time that each command takes.
"""

from __future__ import annotations

import pytest

from aog.systems.habits.magazine import Magazine
from aog.systems.ranged.trick_shot import TrickShot
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules


@pytest.fixture(autouse=True)
def steady_dice(monkeypatch):
    monkeypatch.setattr(OutgoingDamageRules, "is_crit", staticmethod(lambda *_: False))


def field(kit, launcher: str, ammo: str = "", klass: str = "rogue"):
    world = kit.open_field(kit.world(3, klass))
    slots = world.player.equipment.slots
    slots.pop("hand1", None), slots.pop("hand2", None)
    slots["hand1"] = launcher
    slots["ammo"] = ammo or ("bolts*20" if "crossbow" in launcher else "arrows*20")
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int = 3, dy: int = 0, hp: int = 5000, key: str = "orc"):
    x, y = world.player.position.point
    monster = kit.place(world, key, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.combat.base_defense = 0
    monster.awareness.notice((x, y))
    monster.status.buffs["frozen"] = 99
    world.visible[:] = True
    return monster


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def shoot(kit, world, target) -> int:
    """Shoot, let the missile land and return the damage."""
    had = lost(target)
    assert kit.perform(world, "fire", *target.position.point) is not None
    while world.projectiles:
        kit.perform(world, "wait")
    return lost(target) - had


@pytest.mark.parametrize("launcher, more", [("elven_longbow", 1.5), ("elven_longbow+3", 1.75)])
def test_a_longbow_opens_the_fight(kit, launcher, more):
    world = field(kit, launcher)
    target = foe(kit, world)
    first, second = shoot(kit, world, target), shoot(kit, world, target)
    assert first == pytest.approx(second * more, rel=0.12)


def test_keen_eyes_forgive_a_scratch(kit):
    world = field(kit, "elven_longbow@awakened5.keen_eyed")
    target = foe(kit, world, hp=1000)
    target.health.hp = 760
    first = shoot(kit, world, target)
    target.health.hp = 700
    assert first == pytest.approx(shoot(kit, world, target) * 1.5, rel=0.12)


@pytest.mark.parametrize("launcher, loss", [("elven_heavy_crossbow", 0.8),
                                            ("elven_heavy_crossbow+3", 0.9),
                                            ("elven_heavy_crossbow@awakened5.spiteful", 1.15)])
def test_a_heavy_bolt_goes_through_the_line(kit, launcher, loss):
    world = field(kit, launcher)
    row = [foe(kit, world, dx) for dx in (2, 3, 4)]
    shoot(kit, world, row[0])
    hurt = [lost(m) for m in row]
    assert hurt[1] == pytest.approx(hurt[0] * loss, rel=0.12)
    assert hurt[2] == pytest.approx(hurt[1] * loss, rel=0.12)


@pytest.mark.parametrize("launcher, size", [("steel", 0), ("yew_repeating_crossbow", 3),
                                            ("yew_repeating_crossbow+3", 4),
                                            ("yew_repeating_crossbow@awakened3.talkative", 5)])
def test_a_repeating_crossbow_runs_empty(kit, launcher, size):
    if not size:
        launcher = "yew_light_crossbow"
    world = field(kit, launcher)
    target = foe(kit, world)
    mods = kit.rules.modifiers.of(world.player)
    if not size:
        assert Magazine.left(world, world.player, mods) is None
        return
    held = kit.rules.ranged.stacks.count
    for _ in range(size):
        kit.perform(world, "fire", *target.position.point)
    assert Magazine.left(world, world.player, mods) == 0
    ammo = held(world.player.equipment.slots["ammo"])
    kit.perform(world, "fire", *target.position.point)
    assert held(world.player.equipment.slots["ammo"]) == ammo  # That turn went into reloading.
    assert Magazine.left(world, world.player, mods) == size


def test_two_quiet_turns_reload_too(kit):
    world = field(kit, "yew_repeating_crossbow")
    target = foe(kit, world)
    mods = kit.rules.modifiers.of(world.player)
    kit.perform(world, "fire", *target.position.point)
    kit.perform(world, "fire", *target.position.point)
    assert Magazine.left(world, world.player, mods) == 1
    for _ in range(3):
        kit.perform(world, "wait")
    assert Magazine.left(world, world.player, mods) == 3


def test_a_light_crossbow_pushes_only_up_close(kit):
    for plus, dx, tiles in (("", 1, 2), ("+3", 1, 3), ("", 3, 0)):
        world = field(kit, f"yew_light_crossbow{plus}")
        target = foe(kit, world, dx)
        start = target.position.x
        shoot(kit, world, target)
        assert target.position.x - start == tiles


def test_a_light_crossbow_forgives_a_ranger_close_shots(kit):
    near, far = (
        shoot(kit, world, foe(kit, world, dx))
        for world, dx in ((field(kit, "elven_light_crossbow", klass="ranger"), d) for d in (1, 3))
    )
    assert near == pytest.approx(far, abs=3)


def test_a_hunting_bow_sharpens_special_arrows(kit):
    power = {}
    for bow in ("yew_shortbow", "yew_hunting_bow", "yew_hunting_bow+3"):
        world = field(kit, bow, "poison_arrows*20")
        target = foe(kit, world)
        shoot(kit, world, target)
        power[bow] = target.status.dots["poison_dot"][0]
    assert list(power.values()) == [2, 3, 4]


@pytest.mark.parametrize("bow, steps", [("yew_shortbow", 1), ("yew_shortbow+3", 2)])
def test_a_shortbow_makes_the_next_steps_quick(kit, bow, steps):
    world = field(kit, bow)
    target = foe(kit, world, 4)
    kit.perform(world, "fire", *target.position.point)
    whole = kit.rules.stats.move_time(world.player)
    for index in range(3):
        time = world.time
        kit.perform(world, "move", -1, 0)
        assert world.time - time == (whole // 2 if index < steps else whole)


def test_a_fleeting_bow_makes_a_step_free_now_and_then(kit):
    world = field(kit, "yew_shortbow@awakened3.fleeting")
    target = foe(kit, world, 5)
    free = []
    for _ in range(2):
        kit.perform(world, "fire", *target.position.point)
        time = world.time
        kit.perform(world, "move", 0, 1)
        free.append(world.time == time)
    assert free == [True, False]


def test_abilities_ignore_the_habits_of_a_launcher(kit):
    world = field(kit, "yew_repeating_crossbow")
    target = foe(kit, world)
    ranged, player = kit.rules.ranged, world.player
    cost = ranged.fire(world, player, target.position.point, [], TrickShot("none"))
    assert cost == kit.rules.stats.move_time(player) * 4 // 3
    assert Magazine.left(world, player, kit.rules.modifiers.of(player)) == 3
    assert "magazine" not in world.projectiles[-1].data
