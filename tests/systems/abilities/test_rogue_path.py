"""
Classes or Structs:
    None. This module contains tests for what a Rogue learns up to level 20.

Purpose:
    These tests pin down the four new abilities and the four upgrades of the Rogue.
    Enemies must really lose the Rogue in smoke, and no poison may jump or ready the blade twice.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts a Rogue with the wanted talents into an open field.
    Enemies get plenty of health, unless the test needs them to die.
    Poison is put on by hand where the way it got there doesn't matter.
"""

from __future__ import annotations

import pytest

from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import BLADE_POISON, CALTROPS, DECOY


def rogue(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "rogue", "human"))
    world.player.progression.talents.extend(talents)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", hp: int = 500, aware: bool = True):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    if aware:
        monster.awareness.notice((x, y))
    return monster


def poison(monster, power: int = 2, turns: int = 12):
    monster.status.dots[BLADE_POISON] = [power, turns]
    monster.status.poison_trail = monster.position.point


def test_smoke_on_yourself_makes_everyone_lose_you(kit):
    world = rogue(kit, "smoke_bomb")
    near, far = foe(kit, world, 1), foe(kit, world, 6)
    tile = kit.rules.abilities.auto_tile(world, world.player, "smoke_bomb")
    assert tile == world.player.position.point
    assert kit.perform(world, "ability", "smoke_bomb", *tile) is not None
    assert not near.awareness.aware and not far.awareness.aware
    assert kit.rules.stealth.notice_chance(world, near) == 0
    kit.perform(world, "wait")
    assert not near.awareness.aware
    for _ in range(3):
        assert world.fog
        kit.perform(world, "wait")
    assert not world.fog


def test_smoke_on_others_only_fools_those_behind_it(kit):
    world = rogue(kit, "smoke_bomb")
    x, y = world.player.position.point
    inside, beside = foe(kit, world, 4), foe(kit, world, 0, 4)
    assert kit.perform(world, "ability", "smoke_bomb", x + 4, y) is not None
    assert not inside.awareness.aware and beside.awareness.aware
    assert kit.perform(world, "ability", "smoke_bomb", x, y) is None


def test_the_second_backstab_finds_a_wary_enemy(kit):
    world = rogue(kit)
    player, target = world.player, foe(kit, world, 1, aware=False)
    stats = kit.rules.stats.derive(player)

    def factor():
        return kit.rules.combat.outgoing.boost(world, player, target, stats, True).factor

    assert factor() == pytest.approx(3.0)
    kit.rules.combat.player_attack(world, player, target, [])
    assert target.awareness.wary and factor() == pytest.approx(1.0)
    target.awareness.forget()
    assert factor() == pytest.approx(2.0)


def test_each_step_onto_caltrops_hurts_and_drives_the_poison(kit):
    world = rogue(kit, "caltrops")
    x, y = world.player.position.point
    target = foe(kit, world, 5)
    assert kit.perform(world, "ability", "caltrops", x + 3, y) is not None
    zone = next(z for z in world.zones if z.effect_key == CALTROPS)
    assert len(zone.tiles) == 9
    while target.health.hp == 500:
        kit.rules.time.advance(world, 100, [])
    assert target.position.point in zone.tiles
    step = 500 - target.health.hp
    target.status.dots.clear()
    poison(target)
    before, spot = target.health.hp, target.position.point
    target.energy.energy, world.tick_accumulator = 60, 0
    kit.rules.time.advance(world, 100, [])
    assert target.position.point != spot
    assert before - target.health.hp == step + 2 * 3  # the turn, the step and the spikes


def test_standing_on_caltrops_is_harmless_and_the_hero_is_safe(kit):
    world = rogue(kit, "caltrops")
    x, y = world.player.position.point
    target = foe(kit, world, 1)
    kit.perform(world, "ability", "caltrops", x, y)
    assert target.health.hp == 500 and target.position.point == (x + 1, y)
    kit.clear_monsters(world)
    health = world.player.health.hp
    kit.perform(world, "move", 0, 1)
    assert world.player.health.hp == health


@pytest.mark.parametrize("talent, poisoned", [("coated_kunai", True), ("cruel_venom", False)])
def test_only_a_coated_kunai_carries_the_poison(kit, talent, poisoned):
    world = rogue(kit, talent)
    target = foe(kit, world, 3)
    kit.perform(world, "ability", "poisoned_blade")
    kit.perform(world, "ability", "kunai", *target.position.point)
    kit.perform(world, "wait")
    assert (BLADE_POISON in target.status.dots) is poisoned
    assert ("poisoned_blade" in world.player.status.buffs) is not poisoned


@pytest.mark.parametrize("talents, felt", [((), 25), (("coated_kunai",), 63)])
def test_venom_talents_bite_through_half_the_resistance(kit, talents, felt):
    world = rogue(kit, *talents)
    target = foe(kit, world, 1, kind="skeleton")
    world.player.status.buffs["poisoned_blade"] = 1
    kit.rules.combat.player_attack(world, world.player, target, [])
    target.status.dots[BLADE_POISON][0] = 100
    before = target.health.hp
    kit.rules.status._afflictions.tick_dots(world, target, [])
    assert before - target.health.hp == felt


@pytest.mark.parametrize("turns", [5, 1])
def test_cruel_venom_readies_the_blade_even_on_its_last_turn(kit, turns):
    world = rogue(kit, "cruel_venom")
    target = foe(kit, world, 4, hp=1)
    poison(target, turns=turns)
    world.cooldowns["poisoned_blade"] = 12
    kit.rules.status.tick(world, [])
    assert not target.alive and world.cooldowns["poisoned_blade"] == 0


def test_poison_jumps_once_to_the_nearest_enemy(kit):
    world = rogue(kit, "cruel_venom", "spreading_venom")
    first, second, third = (foe(kit, world, dx) for dx in (3, 5, 8))
    poison(first, power=3, turns=7)
    kit.rules.combat._death.kill(world, first, [])
    assert second.status.dots[BLADE_POISON] == [3, 7] and not third.status.dots
    world.cooldowns["poisoned_blade"] = 9
    kit.rules.combat._death.kill(world, second, [])
    assert not third.status.dots and world.cooldowns["poisoned_blade"] == 9


def test_poison_does_not_jump_further_than_three_tiles(kit):
    world = rogue(kit, "spreading_venom")
    first, second = foe(kit, world, 2), foe(kit, world, 6)
    poison(first)
    kit.rules.combat._death.kill(world, first, [])
    assert not second.status.dots


def test_shadowstep_lands_behind_and_hides_nobody(kit):
    world = rogue(kit, "shadowstep")
    x, y = world.player.position.point
    target = foe(kit, world, 4)
    assert kit.perform(world, "ability", "shadowstep", x + 4, y) is not None
    assert world.player.position.point == (x + 5, y) and target.awareness.aware
    far = foe(kit, world, -7)
    world.cooldowns.clear()
    assert kit.perform(world, "ability", "shadowstep", *far.position.point) is None


@pytest.mark.parametrize("kind, fooled", [("orc", 4), ("goblin_archer", 4), ("grumhold", 2)])
def test_enemies_attack_the_decoy_and_not_the_hero(kit, monkeypatch, kind, fooled):
    world = rogue(kit, "decoy")
    x, y = world.player.position.point
    foe(kit, world, 1, kind=kind)
    turns = []
    real = CombatSystem.monster_attack

    def spy(self, world, *rest):
        turns.append(world.ticks)
        return real(self, world, *rest)

    monkeypatch.setattr(CombatSystem, "monster_attack", spy)
    assert kit.perform(world, "ability", "decoy", x, y + 1) is not None
    start = world.ticks - 1
    for _ in range(6):
        world.player.health.hp = 500
        kit.perform(world, "wait")
    assert not turns or min(turns) - start >= fooled
    if kind == "orc":
        assert turns
    assert not any(z.effect_key == DECOY for z in world.zones)


def test_nobody_unaware_falls_for_a_decoy_and_no_backstab_comes_of_it(kit):
    world = rogue(kit, "decoy")
    x, y = world.player.position.point
    calm, angry = foe(kit, world, 5, aware=False), foe(kit, world, 0, -3)
    spot = calm.position.point
    world.debug = None
    kit.rules.zones.create(world, world.player, DECOY, ((x + 1, y),), 4, [])
    kit.rules.time._run_monsters(world, 150, [])
    assert calm.position.point == spot and angry.position.point != (x, y - 3)
    assert angry.awareness.aware


def test_unseen_hides_after_a_silent_kill_only(kit):
    world = rogue(kit, "unseen")
    foe(kit, world, 1, hp=1, aware=False)
    kit.rules.combat.player_attack(world, world.player, world.monsters()[0], [])
    assert world.player.status.buffs["hidden"] == 3
    world = rogue(kit, "unseen")
    foe(kit, world, 1, hp=1)
    kit.rules.combat.player_attack(world, world.player, world.monsters()[0], [])
    assert "hidden" not in world.player.status.buffs
