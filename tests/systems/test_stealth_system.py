"""
Classes or Structs:
    None

Purpose:
    This module tests how likely monsters are to notice the player.
    Rogues must be hard to spot, plate wearers easy, and dogs sharper than skeletons.
    A hidden or unseen player must never be noticed.

Description:
    Chances come straight from StealthSystem on an open field from the GameKit.
    A long run of waits checks that the odds hold in real play.
    Distance, class and monster kind are varied one at a time.
"""

from __future__ import annotations


def chance(kit, klass: str = "rogue", kind: str = "goblin", distance: int = 3) -> float:
    world = kit.open_field(kit.world(7, klass))
    px, py = world.player.position.point
    return kit.rules.stealth.notice_chance(world, kit.place(world, kind, (px + distance, py)))


def test_rogues_are_harder_to_spot_and_dogs_spot_better(kit):
    assert chance(kit, "rogue") < chance(kit, "alchemist") * 0.8
    assert chance(kit, kind="skeleton") < chance(kit) < chance(kit, kind="dog")
    assert chance(kit, distance=8) < chance(kit, distance=4) < chance(kit, distance=1)
    assert chance(kit, distance=12) == 0


def test_heavy_armour_is_loud(kit):
    world = kit.world(7, "warrior")
    before = kit.rules.stats.derive(world.player).stealth
    world.player.equipment.slots["armor"] = "plate"
    assert kit.rules.stats.derive(world.player).stealth < before


def test_hidden_player_is_never_noticed(kit):
    world = kit.open_field(kit.world(7, "rogue"))
    px, py = world.player.position.point
    dog = kit.place(world, "dog", (px + 1, py))
    world.player.status.buffs["hidden"] = 5
    assert kit.rules.stealth.notice_chance(world, dog) == 0


def test_rogue_often_reaches_a_sleeping_goblin(kit):
    reached = 0
    for seed in range(60):
        world = kit.open_field(kit.world(seed, "rogue"))
        px, py = world.player.position.point
        goblin = kit.place(world, "goblin", (px + 6, py))
        for _ in range(5):
            kit.perform(world, "move", 1, 0)
        reached += not goblin.awareness.aware
    assert 15 <= reached <= 55
