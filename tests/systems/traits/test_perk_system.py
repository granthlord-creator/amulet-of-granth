"""
Classes or Structs:
    None

Purpose:
    This module tests perk offers, perk choices, combo perks and saving them.
    Reaching every third level must offer perks fitting the race and class.
    A chosen perk is saved as a command, and race and class survive a save and reload.

Description:
    Experience is given through ExperienceSystem via the rules' DeathSystem collaborator.
    Choices are made with the perk command record so they go through the Timeline.
    The serializer round trip is compared with WorldFingerprint and the perk lists.
"""

from __future__ import annotations

from aog.persistence.save_record import SaveRecord
from aog.timeline.world_fingerprint import WorldFingerprint


def level_to(kit, timeline, level: int) -> None:
    world = timeline.world
    need = kit.content.progression.xp_table[level] - world.player.progression.xp
    kit.rules.combat._death._experience.gain(world, need, [])


def test_level_three_offers_perks(kit):
    timeline = kit.timeline(21, "rogue", "halfling")
    level_to(kit, timeline, 3)
    offers = timeline.world.perk_offers
    assert len(offers) == 1 and len(offers[0]) == 3
    assert offers[0][0] == "shadow_kin"
    for key in offers[0]:
        perk = kit.content.perks[key]
        assert not perk.mutation and perk.allowed_for("halfling", "rogue")


def test_humans_get_four_choices(kit):
    timeline = kit.timeline(21, "warrior", "human")
    level_to(kit, timeline, 3)
    assert len(timeline.world.perk_offers[0]) == 4


def test_choosing_applies_and_saves(kit):
    timeline = kit.timeline(22, "warrior", "dwarf")
    level_to(kit, timeline, 3)
    world = timeline.world
    choice = world.perk_offers[0][0]
    assert kit.step(timeline, "perk", "not_offered") is None
    before = kit.rules.stats.derive(world.player)
    assert kit.step(timeline, "perk", choice) is not None
    assert world.perk_offers == [] and world.player.progression.perks == [choice]
    assert kit.rules.stats.derive(world.player) != before
    record = SaveRecord.from_json(kit.serializer.to_record(timeline).to_json())
    assert record.race_key == "dwarf" and ("perk", choice) in record.actions


def test_race_round_trips_through_saves(kit):
    timeline = kit.timeline(25, "monk", "gargoyle")
    kit.play(timeline, 40, seed=4)
    record = SaveRecord.from_json(kit.serializer.to_record(timeline).to_json())
    again = kit.serializer.restore(record)
    assert again.choice == timeline.choice
    assert WorldFingerprint.of(again.world) == WorldFingerprint.of(timeline.world)


def test_ashborn_mutate_every_five_levels(kit):
    timeline = kit.timeline(23, "warrior", "ashborn")
    perks = timeline.world.player.progression.perks
    assert len(perks) == 1
    level_to(kit, timeline, 5)
    mutations = [k for k in perks if kit.content.perks[k].mutation]
    assert len(mutations) == 2 and len(set(mutations)) == 2


def test_horns_take_the_helmet_off(kit):
    timeline = kit.timeline(24, "paladin", "human")
    world = timeline.world
    world.player.equipment.slots["helmet"] = "iron_cap"
    kit.rules.perks.apply(world, kit.content.perks["horns"])
    assert "helmet" not in world.player.equipment.slots
    assert "iron_cap" in world.player.inventory.cells
