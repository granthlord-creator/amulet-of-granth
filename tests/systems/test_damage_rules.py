"""
Classes or Structs:
    None

Purpose:
    This module tests the damage rules of attributes, lifesteal and starting gear.
    Attributes may only increase damage that comes from gear or abilities.
    Lifesteal must be tiny early on and starting gear must be plain.

Description:
    Stats are derived by the real StatsSystem for heroes from the GameKit.
    Lifesteal is checked through CombatSystem.leech with fixed damage numbers.
    Starting gear is read from the class data and must hold no special bonuses.
"""

from __future__ import annotations



PLAIN = ("stats", "lifesteal", "elemental", "element", "resists", "thorns", "regen")


def test_intelligence_adds_no_flat_damage(kit):
    player = kit.world(1, "warrior").player
    before = kit.rules.stats.derive(player)
    player.progression.stats["int"] += 20
    after = kit.rules.stats.derive(player)
    assert (after.phys_min, after.phys_max) == (before.phys_min, before.phys_max)
    assert after.elemental == before.elemental
    assert kit.rules.stats.ability_damage(player, 10) == 10 + kit.rules.stats.ability_damage(
        kit.world(1, "warrior").player, 10
    )


def test_fighters_hit_harder_than_casters_on_floor_one(kit):
    derive = kit.rules.stats.derive
    power = {k: derive(kit.world(1, k).player).phys_max for k in kit.content.classes}
    casters = max(power["alchemist"], power["blood_warlock"])
    assert min(power["warrior"], power["berserker"]) > casters


def test_small_lifesteal_adds_up_slowly(kit):
    world = kit.world(1, "blood_warlock", "vampire")
    player, stats = world.player, kit.rules.stats.derive(world.player)
    assert 0 < stats.lifesteal <= 6
    player.health.hp = 1
    for _ in range(10):
        kit.rules.combat.leech(player, stats, 10, [])
    assert player.health.hp == 1 + stats.lifesteal


def test_starting_gear_is_plain_and_of_the_weakest_material(kit):
    items = kit.content.items
    for template in kit.content.classes.values():
        for key in template.gear.values():
            assert not any(getattr(items[key], name, None) for name in PLAIN), key
            plain = 0 if items[key].kind == "ammo" else 1
            assert items[key].tier == plain, key
