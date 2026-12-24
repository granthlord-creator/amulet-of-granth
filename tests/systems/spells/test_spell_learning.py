"""
Classes or Structs:
    None

Purpose:
    This module tests how spells are learned and placed on the hotbar.
    Tomes teach spells, duo tomes need both schools, and mastering two schools unlocks their duo.
    The memorize command must change the hotbar as a free, replayable action.

Description:
    Tests give tomes through real pick-up commands and read them with the use command record.
    A refused tome must stay in the bag, which proves nothing was consumed.
    Class starting spells are read straight from a fresh world.
"""

from __future__ import annotations

from aog.components.spellbook_component import MAX_MEMORIZED


def book(timeline):
    return timeline.world.player.spellbook


def read(kit, timeline, key: str):
    kit.give(timeline, key)
    index = timeline.world.player.inventory.cells.index(key)
    return kit.step(timeline, "use", index), index


def test_tome_teaches_its_spell(kit):
    tl = kit.timeline(6)
    events, index = read(kit, tl, "tome_firebolt")
    assert events is not None
    assert book(tl).knows("firebolt") and "firebolt" in book(tl).memorized
    assert tl.world.player.inventory.cells[index] is None


def test_duo_tome_needs_both_schools_and_is_not_consumed(kit):
    tl = kit.timeline(6)
    events, index = read(kit, tl, "tome_thermal_shock")
    assert events is None
    assert tl.world.player.inventory.cells[index] == "tome_thermal_shock"
    read(kit, tl, "tome_firebolt")
    read(kit, tl, "tome_frost_bolt")
    events = kit.step(tl, "use", index)
    assert events is not None and book(tl).knows("thermal_shock")


def test_mastering_two_schools_unlocks_their_duo(kit):
    tl = kit.timeline(6)
    for key in ("tome_firebolt", "tome_conflagrate", "tome_frost_bolt"):
        read(kit, tl, key)
    assert not book(tl).knows("thermal_shock")
    read(kit, tl, "tome_glacial_spike")
    assert book(tl).knows("thermal_shock")
    assert any("comprehend Thermal Shock" in m for m in tl.world.messages.recent(10))


def test_learning_everything_at_once_is_harmless(kit):
    world = kit.world(6)
    spellbook = world.player.spellbook
    for key in kit.rules.spells.keys:
        spellbook.learn(key)
    assert kit.rules.spells.learning.unlock_duos(world, world.player) == []
    assert len(spellbook.memorized) == MAX_MEMORIZED


def test_memorize_command_toggles_the_hotbar(kit):
    tl = kit.timeline(6)
    read(kit, tl, "tome_firebolt")
    time = tl.world.time
    assert kit.step(tl, "memorize", "firebolt") is not None
    assert "firebolt" not in book(tl).memorized
    assert kit.step(tl, "memorize", "firebolt") is not None
    assert "firebolt" in book(tl).memorized
    assert tl.world.time == time
    assert kit.step(tl, "memorize", "inferno") is None


def test_full_hotbar_refuses_memorizing(kit):
    tl = kit.timeline(6)
    spellbook = book(tl)
    for key in kit.rules.spells.keys[: MAX_MEMORIZED + 1]:
        spellbook.learn(key)
    extra = kit.rules.spells.keys[MAX_MEMORIZED]
    assert extra not in spellbook.memorized
    assert kit.step(tl, "memorize", extra) is None


def test_caster_classes_start_with_spells(kit):
    assert book(kit.timeline(1, "blood_warlock")).known == ["blood_bolt"]
    assert book(kit.timeline(1, "alchemist")).known == ["venom_bolt"]
    assert book(kit.timeline(1, "warrior")).known == []


def test_a_paladin_starts_without_spells(kit):
    assert book(kit.timeline(1, "paladin")).known == []
