"""
Classes or Structs:
    None. This module contains tests for what a Warrior learns up to level 20.

Purpose:
    These tests pin down the four new abilities and the four upgrades of the Warrior.
    Hurled weapons must always come back, and no upgrade may work for free twice.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts a Warrior with the wanted talents into an open field.
    Enemies get plenty of health, so one lucky crit never ends a test early.
    Damage is compared by standing in for the CombatSystem's attack where luck would matter.
"""

from __future__ import annotations

import pytest

from aog.systems.combat_system import CombatSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules


def warrior(kit, *talents: str, seed: int = 7, race: str = "human"):
    world = kit.open_field(kit.world(seed, "warrior", race))
    world.player.progression.talents.extend(talents)
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", hp: int = 500):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.awareness.notice((x, y))
    return monster


@pytest.fixture
def blows(kit, monkeypatch):
    """Records the multiplier of every melee hit the hero lands."""
    seen, real = [], CombatSystem.player_attack

    def spy(self, world, player, target, events, multiplier=1.0):
        seen.append(multiplier)
        real(self, world, player, target, events, multiplier)

    monkeypatch.setattr(CombatSystem, "player_attack", spy)
    counter = kit.rules.combat._counter
    monkeypatch.setattr(counter, "_strike", kit.rules.combat.player_attack)
    return seen


def test_a_hurled_weapon_comes_back_when_walked_over(kit, blows):
    world = warrior(kit, "weapon_throw")
    player, target = world.player, foe(kit, world, 4)
    gear, spot = player.equipment, target.position.point
    sword, shield = gear.slots["hand1"], gear.slots["hand2"]
    world.floor_items.clear()
    assert kit.perform(world, "ability", "weapon_throw", *spot) is not None
    assert blows == [1.5] and target.health.hp < 500
    assert gear.slots["hand1"] == "rusty_greatsword" and gear.spare == {"hand2": shield}
    assert "opening_blow" not in player.status.buffs
    lying = next(point for point, key in world.floor_items.items() if key == sword)
    assert max(abs(lying[0] - spot[0]), abs(lying[1] - spot[1])) <= 1
    kit.clear_monsters(world)
    player.position.move_to(lying[0] - 1, lying[1])
    assert kit.perform(world, "move", 1, 0) is not None
    assert gear.spare == {"hand1": sword, "hand2": shield}
    assert lying not in world.floor_items and not player.craft.thrown


def test_a_switched_warrior_gets_the_weapon_back_in_hand(kit):
    world = warrior(kit, "weapon_throw")
    player, target = world.player, foe(kit, world, 3)
    sword = player.equipment.slots["hand1"]
    kit.perform(world, "ability", "weapon_throw", *target.position.point)
    assert kit.perform(world, "ability", "switch") is not None
    assert "hand1" not in player.equipment.slots
    kit.clear_monsters(world)
    player.position.move_to(*player.craft.thrown[0][1])
    kit.perform(world, "wait")
    assert player.equipment.slots["hand1"] == sword


def test_a_taken_place_sends_the_weapon_to_the_bag(kit):
    world = warrior(kit, "weapon_throw")
    player, target = world.player, foe(kit, world, 3)
    sword = player.equipment.slots["hand1"]
    kit.perform(world, "ability", "weapon_throw", *target.position.point)
    kit.clear_monsters(world)
    player.equipment.spare["hand1"] = "iron_sword"
    player.position.move_to(*player.craft.thrown[0][1])
    kit.perform(world, "wait")
    assert sword in player.inventory.cells and player.equipment.spare["hand1"] == "iron_sword"


def test_the_stairs_bring_a_hurled_weapon_along(kit):
    world = warrior(kit, "weapon_throw")
    player, target = world.player, foe(kit, world, 3)
    sword = player.equipment.slots["hand1"]
    world.floor_items.clear()
    kit.perform(world, "ability", "weapon_throw", *target.position.point)
    kit.rules.floors.enter(world, 2)
    kit.clear_monsters(world)
    kit.perform(world, "wait")
    assert player.equipment.spare["hand1"] == sword and not player.craft.thrown
    assert sword not in world.floors[1].items.values()


def test_a_throw_needs_a_second_weapon_and_hits_the_first_in_line(kit):
    world = warrior(kit, "weapon_throw")
    near, far = foe(kit, world, 2), foe(kit, world, 4)
    assert kit.perform(world, "ability", "weapon_throw", *far.position.point) is not None
    assert near.health.hp < 500 and far.health.hp == 500
    world = warrior(kit, "weapon_throw")
    target = foe(kit, world, 2)
    world.player.equipment.spare.clear()
    assert kit.perform(world, "ability", "weapon_throw", *target.position.point) is None


def test_lunge_crosses_three_tiles_and_no_further(kit, blows):
    world = warrior(kit, "lunge")
    x, y = world.player.position.point
    far, target = foe(kit, world, 5), foe(kit, world, 0, 4)
    assert kit.perform(world, "ability", "lunge", *far.position.point) is None
    assert kit.perform(world, "ability", "lunge", *target.position.point) is not None
    assert world.player.position.point == (x, y + 3) and blows == [1.25]


def test_lunge_needs_a_free_way_and_free_feet(kit):
    world = warrior(kit, "lunge")
    foe(kit, world, 2)
    behind = foe(kit, world, 4)
    assert kit.perform(world, "ability", "lunge", *behind.position.point) is None
    world.player.status.buffs["rooted"] = 2
    assert kit.rules.abilities.unavailable(world, world.player, "lunge") is not None


@pytest.mark.parametrize("ability", ["cleave", "shield_bash"])
def test_rhythm_readies_switch(kit, ability):
    for talents, wait in ((("rhythm",), 0), ((), 9)):
        world = warrior(kit, *talents)
        target = foe(kit, world, 1)
        world.cooldowns["switch"] = 9
        registry, player = kit.rules.abilities, world.player
        registry.get(ability).activate(world, player, [], target.position.point)
        assert world.cooldowns["switch"] == wait


@pytest.mark.parametrize("ability", ["cleave", "shield_bash"])
def test_sunder_halves_defense_for_a_while(kit, ability):
    world = warrior(kit, "sunder")
    target = foe(kit, world, 1)
    target.combat.base_defense = 40
    kit.rules.abilities.get(ability).activate(world, world.player, [], target.position.point)
    assert kit.rules.stats.defense(target) == 20 and target.status.buffs["sundered"] == 4


def test_execute_only_takes_the_weak_and_readies_the_rest(kit, blows):
    world = warrior(kit, "weapon_throw", "execute")
    target = foe(kit, world, 1, hp=300)
    tile = target.position.point
    target.health.hp = 100
    assert kit.perform(world, "ability", "execute", *tile) is None
    target.health.hp = 1
    world.cooldowns.update({"brace": 15, "switch": 3, "shield_bash": 4, "weapon_throw": 7})
    kit.perform(world, "ability", "execute", *tile)
    assert blows == [2.5] and not target.alive
    assert all(not world.cooldowns[k] for k in ("brace", "switch", "shield_bash", "weapon_throw"))
    assert world.cooldowns["execute"] > 0


def test_execute_readies_nothing_when_the_enemy_lives(kit):
    world = warrior(kit, "execute")
    target = foe(kit, world, 1, hp=5000)
    target.health.hp = 1000
    world.cooldowns["brace"] = 15
    kit.perform(world, "ability", "execute", *target.position.point)
    assert target.alive and world.cooldowns["brace"] > 0


def test_disarm_halves_blows_and_stops_arrows(kit):
    world = warrior(kit, "disarm")
    archer = foe(kit, world, 1, kind="goblin_archer")
    kit.rules.abilities.get("disarm").activate(world, world.player, [], archer.position.point)
    assert archer.status.buffs["disarmed"] == 5
    archer.position.move_to(archer.position.x + 3, archer.position.y)
    assert not any(kit.rules.spells.try_cast(world, archer, []) for _ in range(200))
    del archer.status.buffs["disarmed"]
    assert any(kit.rules.spells.try_cast(world, archer, []) for _ in range(200))


def test_a_disarmed_enemy_hits_for_half(kit):
    def harm(disarmed: bool) -> int:
        world = warrior(kit)
        ogre = foe(kit, world, 1)
        ogre.combat.base_attack = 200
        world.player.equipment.slots.clear()
        world.player.health.hp = world.player.health.base_max_hp = 100_000
        if disarmed:
            ogre.status.buffs["disarmed"] = 5
        for _ in range(60):
            kit.rules.combat.monster_attack(world, ogre, world.player, [])
        return 100_000 - world.player.health.hp

    assert 0.4 < harm(True) / harm(False) < 0.6


def test_bosses_are_disarmed_for_two_turns(kit):
    world = warrior(kit, "disarm")
    boss = foe(kit, world, 1)
    boss.monster.boss = True
    kit.rules.abilities.get("disarm").activate(world, world.player, [], boss.position.point)
    assert boss.status.buffs["disarmed"] == 2


def test_zwerchhau_answers_each_enemy_once_a_turn(kit, blows):
    world = warrior(kit, "zwerchhau")
    player, combat = world.player, kit.rules.combat
    player.health.hp = 10_000
    one, other = foe(kit, world, 1), foe(kit, world, -1)
    player.status.buffs["brace"] = 5
    for _ in range(12):
        combat.monster_attack(world, one, player, [])
        combat.monster_attack(world, other, player, [])
    assert blows == [1.0, 1.0]
    world.ticks += 1
    for _ in range(12):
        combat.monster_attack(world, one, player, [])
    assert len(blows) == 3


def test_zwerchhau_covers_four_of_the_five_turns_of_brace(kit, blows):
    world = warrior(kit, "zwerchhau")
    player, combat = world.player, kit.rules.combat
    target = foe(kit, world, 1)
    for left, answers in ((2, True), (1, False), (0, False)):
        blows.clear()
        world.ticks += 1
        player.health.hp = 10_000
        player.status.buffs["brace_firm"] = left
        for _ in range(12):
            combat.monster_attack(world, target, player, [])
        assert bool(blows) is answers, left


def test_a_blocked_blow_is_answered_too(kit, blows, monkeypatch):
    world = warrior(kit, "zwerchhau")
    target = foe(kit, world, 1)
    world.player.status.buffs["brace"] = 5
    monkeypatch.setattr(IncomingHitRules, "avoid", staticmethod(lambda *a: None))
    monkeypatch.setattr(IncomingHitRules, "blocks", staticmethod(lambda *a: True))
    kit.rules.combat.monster_attack(world, target, world.player, [])
    assert blows == [1.0]


def test_zwerchhau_replaces_the_headbutt(kit, monkeypatch):
    world = warrior(kit, "zwerchhau", race="minotaur")
    target = foe(kit, world, 1)
    player = world.player
    player.health.hp = 10_000
    asked = []
    real = kit.rules.combat._retaliation.answer

    def spy(*args, headbutt=True):
        asked.append(headbutt)
        real(*args, headbutt=headbutt)

    monkeypatch.setattr(kit.rules.combat._retaliation, "answer", spy)
    monkeypatch.setattr(IncomingHitRules, "avoid", staticmethod(lambda *a: None))
    monkeypatch.setattr(IncomingHitRules, "blocks", staticmethod(lambda *a: False))
    player.status.buffs["brace"] = 5
    for _ in range(2):
        kit.rules.combat.monster_attack(world, target, player, [])
    assert asked == [False, True]


def test_follow_up_covers_two_blows(kit):
    world = warrior(kit, "follow_up")
    player, target = world.player, foe(kit, world, 1)
    kit.perform(world, "ability", "switch")
    left = []
    for _ in range(3):
        kit.rules.combat.player_attack(world, player, target, [])
        left.append(player.status.buffs.get("opening_blow", 0))
    assert left == [1, 0, 0]


def test_one_cleave_counts_as_one_blow_of_follow_up(kit):
    world = warrior(kit, "follow_up")
    for dx in (1, -1):
        foe(kit, world, dx)
    kit.perform(world, "ability", "switch")
    kit.rules.abilities.get("cleave").activate(world, world.player, [])
    assert world.player.status.buffs["opening_blow"] == 1
