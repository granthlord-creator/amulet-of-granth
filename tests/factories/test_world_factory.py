"""
Classes or Structs:
    None

Purpose:
    This module tests how new runs are created from a seed.
    The same seed must always build the same dungeon, monsters and item disguises.
    Every floor of the biome is generated up front and deeper floors hold more monsters.

Description:
    Tests build worlds through the GameKit fixture and compare them with WorldFingerprint.
    Unidentified consumable names come from the ItemNamingSystem.
    Floor contents are read from the world's floor dictionary.
"""

from __future__ import annotations

import numpy as np

from aog.timeline.world_fingerprint import WorldFingerprint


def test_same_seed_same_world(kit):
    a, b = kit.world(123), kit.world(123)
    assert WorldFingerprint.of(a) == WorldFingerprint.of(b)
    assert np.array_equal(a.game_map.tiles, b.game_map.tiles)


def test_whole_biome_generated_up_front_and_same_for_same_seed(kit):
    a, b = kit.world(11), kit.world(11)
    assert set(a.floors) == set(range(1, 16))
    for number in a.floors:
        assert np.array_equal(a.floors[number].game_map.tiles, b.floors[number].game_map.tiles)


def test_more_monsters_deeper(kit):
    world = kit.world(12)
    assert len(world.floors[14].monsters) > len(world.floors[1].monsters) + 8


def test_consumables_start_unknown_and_differ_per_seed(kit):
    a, b = kit.world(1), kit.world(2)
    naming = kit.rules.naming
    keys = [k for k in kit.content.consumable_keys if kit.content.items[k].kind != "tome"]
    for known in ("scroll_acquirement", "scroll_transfer", "potion_mana"):
        keys.remove(known)  # everyone recognises them
    assert all(not naming.is_known(a, k) for k in keys)
    assert naming.name(a, "potion_healing") != "Potion of Healing"
    names_a = [naming.name(a, k) for k in keys]
    assert len(set(names_a)) == len(names_a)
    assert names_a != [naming.name(b, k) for k in keys]
