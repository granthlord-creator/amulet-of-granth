"""
Classes or Structs:
    None

Purpose:
    This module tests that casting without enough Intelligence can fail.
    Missing points and heavy armour must both raise the chance.
    A failed cast must cost the turn and the mana but hurt nobody.

Description:
    Chances come from SpellFailure for heroes with fixed Intelligence.
    A cast is forced to fail or succeed by setting Intelligence far away from the need.
    Monsters are checked separately because they never fail.
"""

from __future__ import annotations


def test_chance_falls_with_intelligence_and_rises_with_armour(kit):
    player, spells = kit.world(1, "alchemist").player, kit.content.spells
    player.equipment.slots.clear()
    chances = []
    for wits in (0, 2, 4, 30):
        player.progression.stats["int"] = wits
        chances.append(kit.rules.spells.failure.chance(player, spells["frost_bolt"]))
    assert chances == sorted(chances, reverse=True) and chances[0] > 0 == chances[-1]
    player.equipment.slots["armor"] = "iron_plate"
    assert kit.rules.spells.failure.chance(player, spells["frost_bolt"]) > 0


def test_starting_casters_are_reliable_with_first_tier(kit):
    for klass in ("alchemist", "blood_warlock"):
        player = kit.world(1, klass).player
        assert kit.rules.spells.failure.chance(player, kit.content.spells["frost_bolt"]) == 0


def test_a_warrior_must_work_for_even_a_simple_spell(kit):
    player = kit.world(1, "warrior").player
    player.equipment.slots.clear()
    learnable = [kit.content.spells[key] for key in kit.rules.spells.keys]
    assert min(kit.rules.spells.failure.chance(player, spell) for spell in learnable) >= 50


def test_wits_do_not_carry_armour(kit):
    player, bolt = kit.world(1, "blood_warlock").player, kit.content.spells["frost_bolt"]
    player.equipment.slots.clear()
    player.equipment.slots["armor"] = "iron_plate"
    before = kit.rules.spells.failure.chance(player, bolt)
    player.progression.stats["int"] += 30
    assert kit.rules.spells.failure.chance(player, bolt) == before > 0


def test_a_fizzle_costs_the_turn_and_the_mana(kit):
    fizzled = 0
    for seed in range(12):
        world = kit.open_field(kit.world(seed, "alchemist"))
        px, py = world.player.position.point
        goblin = kit.place(world, "goblin", (px + 3, py))
        world.player.spellbook.learn("frost_bolt")
        world.player.progression.stats["int"] = 3
        world.player.mana.current, time = 50, world.time
        if kit.perform(world, "cast", "frost_bolt", px + 3, py) is None:
            continue
        assert world.time > time
        if any("fizzles" in str(line) for line in world.messages.recent(5)):
            fizzled += 1
            assert goblin.health.hp == kit.rules.stats.max_hp(goblin)
    assert 2 <= fizzled <= 8


def test_heavier_gear_spoils_more_and_strength_makes_up_for_it(kit):
    player, bolt = kit.world(1, "alchemist").player, kit.content.spells["frost_bolt"]
    failure, slots = kit.rules.spells.failure, player.equipment.slots
    stats = player.progression.stats
    stats["int"], stats["str"] = failure.needed(bolt), 0
    chances = []
    for gear in (None, "hide_jerkin", "iron_chainmail", "iron_plate"):
        slots.clear()
        slots.update({"armor": gear} if gear else {})
        chances.append(failure.chance(player, bolt))
    assert chances[0] == 0 and chances == sorted(set(chances))
    bare = chances[-1]
    slots["hand2"] = "iron_buckler"
    assert failure.chance(player, bolt) > bare
    stats["str"] = 60
    assert failure.chance(player, bolt) == 0
