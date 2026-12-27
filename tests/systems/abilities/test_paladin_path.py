"""
Classes or Structs:
    None. This module contains tests for the abilities a Paladin learns.

Purpose:
    These tests pin down the four abilities that a Paladin can learn up to level 20.
    Two of them bring enemies onto Holy Ground, and two keep the hero alive on it.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts a Paladin with the wanted talents into an open field.
    Enemies get plenty of health and no energy, unless the test needs them to act.
    Turns pass by waiting, so the real clock moves the zones, the buffs and the recharges.
"""

from __future__ import annotations

import pytest

from aog.ai.chase_ai import ChaseAi
from aog.ai.flee_ai import FleeAi
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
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


def test_judgement_drags_an_enemy_all_the_way(kit):
    world = paladin(kit, "judgement")
    x, y = world.player.position.point
    archer = foe(kit, world, 6, kind="goblin_archer")
    assert kit.perform(world, "ability", "judgement", x + 6, y) is not None
    assert archer.position.point == (x + 1, y)


@pytest.mark.parametrize("kind", ["troll", "ogre", "grumhold"])
def test_judgement_moves_the_heavy_only_two_tiles(kit, kind):
    world = paladin(kit, "judgement")
    x, y = world.player.position.point
    heavy = foe(kit, world, 5, kind=kind)
    assert kit.perform(world, "ability", "judgement", x + 5, y) is not None
    assert heavy.position.point == (x + 3, y)


def test_judgement_needs_a_free_line(kit):
    world = paladin(kit, "judgement")
    x, y = world.player.position.point
    foe(kit, world, 3)
    foe(kit, world, 5)
    foe(kit, world, -1)
    foe(kit, world, 0, 7)

    def reason(tile):
        return kit.rules.abilities.preview(world, world.player, "judgement", tile).reason

    assert reason((x + 5, y)) == "Something is in the way"
    assert reason((x - 1, y)) == "Already next to you"
    assert reason((x, y + 7)) == "Too far away"
    assert kit.rules.abilities.auto_tile(world, world.player, "judgement") == (x + 3, y)


@pytest.mark.parametrize("holy, share", [(False, 20), (True, 40)])
def test_lay_on_hands_heals_more_on_holy_ground(kit, holy, share):
    world = paladin(kit, "lay_on_hands")
    if holy:
        bless(kit, world)
    player, most = world.player, kit.rules.stats.max_hp(world.player)
    assert kit.perform(world, "ability", "lay_on_hands") is None  # nothing to heal
    player.health.hp = most // 2
    kit.rules.abilities.get("lay_on_hands").activate(world, player, [])
    assert player.health.hp == most // 2 + most * share // 100


def test_only_a_new_floor_brings_lay_on_hands_back(kit):
    world = paladin(kit, "lay_on_hands")
    player, floors = world.player, kit.rules.floors

    def used() -> bool:
        player.health.hp = 10
        reason = kit.rules.abilities.unavailable(world, player, "lay_on_hands")
        return reason == "Already used on this floor"

    player.health.hp = 10
    assert kit.perform(world, "ability", "lay_on_hands") is not None
    assert used()
    floors.enter(world, 2)
    assert not used()
    assert kit.perform(world, "ability", "lay_on_hands") is not None
    floors.enter(world, 1, arriving_from_below=True)
    assert used()
    floors.enter(world, 2)
    assert used()


def test_chains_keep_enemies_on_the_ground(kit):
    world = paladin(kit, "chains_of_light", "wide_blessing")
    assert kit.rules.abilities.unavailable(world, world.player, "chains_of_light")
    bless(kit, world)
    held, free = foe(kit, world, 2), foe(kit, world, 4)
    assert kit.perform(world, "ability", "chains_of_light") is not None
    assert "chained" in held.status.buffs and "chained" not in free.status.buffs
    x, y = held.position.point
    held.status.buffs["chained"] = 2
    assert not FleeAi.try_flee(world, held, [])
    ChaseAi.step_toward(world, held, (x + 4, y), [])
    assert held.position.point == (x, y)
    ChaseAi.step_toward(world, held, (x - 1, y + 2), [])
    assert held.position.point != (x, y)  # it may still walk about on the ground
    assert GuardRules.on_holy_ground(world, held)
    del held.status.buffs["chained"]
    for _ in range(3):
        FleeAi.try_flee(world, held, [])
    assert not GuardRules.on_holy_ground(world, held)


def test_chains_hold_three_turns_and_bosses_one(kit):
    world = paladin(kit, "chains_of_light")
    bless(kit, world)
    orc, king = foe(kit, world, 1), foe(kit, world, -1, kind="grumhold")
    kit.rules.abilities.get("chains_of_light").activate(world, world.player, [])
    assert (orc.status.buffs["chained"], king.status.buffs["chained"]) == (3, 1)


def shoot(kit, world, archer) -> int:
    """Let one arrow fly at the hero, and return the damage it did."""
    here, aim = archer.position.point, world.player.position.point
    step = 1 if here[0] < aim[0] else -1
    path = tuple((x, aim[1]) for x in range(here[0] + step, aim[0] + step, step))
    before = world.player.health.hp
    kit.rules.projectiles.launch(
        world,
        archer,
        "spell_missile",
        path,
        12,
        [],
        power=100,
        data={"spell": "goblin_arrow"},
    )
    kit.rules.projectiles.release(world)
    kit.rules.projectiles.advance(world, 400, [])
    return before - world.player.health.hp


def test_arrows_break_on_a_shield_of_faith(kit):
    world = paladin(kit, "shield_of_faith")
    world.player.progression.stats["dex"] = -50
    world.player.equipment.slots.pop("hand2", None)
    archer = foe(kit, world, 5, kind="goblin_archer")
    reason = kit.rules.abilities.unavailable(world, world.player, "shield_of_faith")
    assert reason == "You have no Holy Ground"
    bless(kit, world)
    assert shoot(kit, world, archer) > 0
    kit.rules.abilities.get("shield_of_faith").activate(world, world.player, [])
    assert shoot(kit, world, archer) == 0
    assert not world.projectiles
    x, y = world.player.position.point
    archer.position.move_to(x + 1, y)
    assert shoot(kit, world, archer) > 0  # from inside the ground


def test_spells_from_outside_do_not_reach_in(kit):
    world = paladin(kit, "shield_of_faith")
    shaman = foe(kit, world, 2, kind="goblin_archer")
    bless(kit, world)
    kit.rules.abilities.get("shield_of_faith").activate(world, world.player, [])
    nova = kit.rules.spells.get("frost_nova")
    before = world.player.health.hp
    nova.cast(world, shaman, world.player.position.point, [])
    assert world.player.health.hp == before
    del world.player.status.buffs["shield_of_faith"]
    nova.cast(world, shaman, world.player.position.point, [])
    assert world.player.health.hp < before
