"""
Classes or Structs:
    None

Purpose:
    This module tests both spell delivery types in a controlled open field.
    Instant spells must strike at once through anything, single target or area.
    Projectile spells must fly over several turns, stop at the first enemy or pierce a line.

Description:
    Each test builds an open field world from the GameKit and teaches the player one spell.
    Casting goes through the replayable cast command record, exactly like the mouse would.
    Monster health, conditions, zones and projectiles are checked after the cast.
"""

from __future__ import annotations


def setup(kit, key: str, seed: int = 3):
    world = kit.open_field(kit.world(seed, "blood_warlock"))
    world.player.progression.stats["int"] = 30
    world.player.spellbook.learn(key)
    return world, world.player.position.point


def test_instant_single_target_burns(kit):
    world, (px, py) = setup(kit, "conflagrate")
    hunter = kit.place(world, "hunter", (px + 4, py))
    before = hunter.health.hp
    assert kit.perform(world, "cast", "conflagrate", px + 4, py) is not None
    assert hunter.health.hp < before
    assert "burn" in hunter.status.dots or not hunter.alive


def test_instant_area_hits_everyone_inside(kit):
    world, (px, py) = setup(kit, "inferno")
    world.player.mana.maximum = world.player.mana.current = 999
    inside = [kit.place(world, "hunter", (px + 4, py + dy)) for dy in (-1, 0, 1)]
    outside = kit.place(world, "hunter", (px + 4, py + 4))
    assert kit.perform(world, "cast", "inferno", px + 4, py) is not None
    assert all(h.health.hp < h.health.base_max_hp for h in inside)
    assert outside.health.hp == outside.health.base_max_hp


def test_zone_lingers_slows_and_hurts(kit):
    world, (px, py) = setup(kit, "fetid_hands")
    hunter = kit.place(world, "hunter", (px + 5, py))
    hunter.status.buffs["rooted"] = 10
    assert kit.perform(world, "cast", "fetid_hands", px + 5, py) is not None
    assert world.zones
    for _ in range(2):
        kit.perform(world, "wait")
    assert hunter.health.hp < hunter.health.base_max_hp
    assert "slowed" in hunter.status.buffs


def test_projectile_flies_and_hits_the_first_enemy(kit):
    world, (px, py) = setup(kit, "firebolt")
    first = kit.place(world, "hunter", (px + 6, py))
    second = kit.place(world, "hunter", (px + 7, py))
    for monster in (first, second):
        monster.status.buffs["frozen"] = 20
    kit.perform(world, "cast", "firebolt", px + 7, py)
    assert world.projectiles, "the bolt should still be in flight after one turn"
    for _ in range(3):
        kit.perform(world, "wait")
    assert first.health.hp < first.health.base_max_hp
    assert second.health.hp == second.health.base_max_hp


def test_beam_pierces_every_enemy_in_line(kit):
    world, (px, py) = setup(kit, "disintegrate")
    hunters = [kit.place(world, "hunter", (px + d, py)) for d in (2, 4, 6)]
    kit.perform(world, "cast", "disintegrate", px + 6, py)
    for _ in range(2):
        kit.perform(world, "wait")
    assert all(h.health.hp < h.health.base_max_hp for h in hunters)


def test_chain_lightning_jumps_between_monsters(kit):
    world, (px, py) = setup(kit, "chain_lightning")
    hunters = [kit.place(world, "hunter", (px + 4, py + dy)) for dy in (0, 2, 4)]
    kit.perform(world, "cast", "chain_lightning", px + 4, py)
    assert all(h.health.hp < h.health.base_max_hp for h in hunters)


def test_gust_pushes_the_target_back(kit):
    world, (px, py) = setup(kit, "gust")
    hunter = kit.place(world, "hunter", (px + 3, py))
    hunter.status.buffs["frozen"] = 10
    kit.perform(world, "cast", "gust", px + 3, py)
    kit.perform(world, "wait")
    assert hunter.position.x > px + 3


def test_self_buff_raises_defense(kit):
    world, _ = setup(kit, "stone_ward")
    before = kit.rules.stats.derive(world.player).defense
    px, py = world.player.position.point
    assert kit.perform(world, "cast", "stone_ward", px, py) is not None
    assert kit.rules.stats.derive(world.player).defense == before + 15
