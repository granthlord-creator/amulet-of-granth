"""
Classes or Structs:
    None

Purpose:
    This module tests derived character numbers and combat over time.
    Classes must feel different, and speed must change how often you act.
    Poison must stack and bleeding must scale with maximum health.

Description:
    Tests read derived numbers from the StatsSystem in GameRules.
    Monsters are built with the MonsterFactory and attack through the CombatSystem.
    Attributes are changed directly on components to set up each case.
"""

from __future__ import annotations


def test_classes_differ(kit):
    stats = kit.rules.stats
    warrior = stats.derive(kit.world(1, "warrior").player)
    rogue = stats.derive(kit.world(1, "rogue").player)
    assert warrior.max_hp > rogue.max_hp
    assert rogue.dodge > warrior.dodge and rogue.crit > warrior.crit


def test_speed_fast_player_moves_twice_per_slow_monster_turn(kit):
    world = kit.world(3, "rogue")
    stats, monsters = kit.rules.stats, kit.rules.monsters
    world.player.progression.stats["spd"] = 20
    assert stats.move_time(world.player) == 50
    goblin = monsters.create("goblin", (0, 0), 99)
    assert stats.move_time(goblin) == 100
    hunter = monsters.create("hunter", (0, 0), 98)
    assert stats.attack_time(hunter) > stats.move_time(hunter) > stats.move_time(goblin)


def test_poison_stacks_and_bleed_scales_with_max_hp(kit):
    world = kit.world(3)
    player = world.player
    x, y = player.position.point
    adder = kit.rules.monsters.create("deathadder", (x + 1, y), len(world.entities))
    world.entities.append(adder)
    player.progression.stats["dex"] = 0
    for _ in range(3):
        kit.rules.combat.monster_attack(world, adder, player, [])
    assert player.status.poison == 4  # two doses at most
    player.status.bleed = 2
    small = kit.rules.stats.bleed_damage(player)
    player.progression.stats["vit"] += 40
    assert kit.rules.stats.bleed_damage(player) > small
