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
    assert chance(kit, "rogue") < chance(kit, "alchemist") < chance(kit, "warrior")
    assert chance(kit, kind="rat") < chance(kit) * 0.5 < chance(kit) < chance(kit, kind="dog")
    assert chance(kit, distance=8) < chance(kit, distance=4) < chance(kit, distance=1)
    assert chance(kit, distance=12) == 0


def test_heavy_armour_is_loud(kit):
    world = kit.world(7, "warrior")
    before = kit.rules.stats.derive(world.player).stealth
    world.player.equipment.slots["armor"] = "iron_plate"
    assert kit.rules.stats.derive(world.player).stealth < before


def test_hidden_player_is_never_noticed(kit):
    world = kit.open_field(kit.world(7, "rogue"))
    px, py = world.player.position.point
    dog = kit.place(world, "dog", (px + 1, py))
    world.player.status.buffs["hidden"] = 5
    assert kit.rules.stealth.notice_chance(world, dog) == 0


def sneaks(kit, kind: str) -> int:
    """How many of 60 approaches by the stealthiest hero arrive unseen."""
    base, reached = kit.open_field(kit.world(1, "rogue", "halfling")), 0
    px, py = base.player.position.point
    for seed in range(60):
        world = base.clone()
        world.rng.seed(seed)
        monster = kit.place(world, kind, (px + 8, py))
        for _ in range(7):
            kit.perform(world, "move", 1, 0)
            if monster.awareness.aware:
                break
        reached += not monster.awareness.aware
    return reached


def test_only_rats_can_be_reached_from_afar_early_on(kit):
    assert sneaks(kit, "rat") >= 5
    for kind in ("goblin", "skeleton", "cultist", "dog"):
        assert sneaks(kit, kind) <= 3, kind


def turns_unnoticed(kit, klass: str, seed: int) -> int:
    world = kit.open_field(kit.world(1, klass))
    world.rng.seed(seed)
    px, py = world.player.position.point
    goblin = kit.place(world, "goblin", (px + 8, py))
    for turn in range(12):
        kit.rules.stealth.watch(world, [])
        if goblin.awareness.aware:
            return turn
    return 12


def test_suspicion_ends_long_lucky_streaks(kit):
    loud = [turns_unnoticed(kit, "paladin", seed) for seed in range(40)]
    quiet = [turns_unnoticed(kit, "rogue", seed) for seed in range(40)]
    assert max(loud) <= 3 and sum(loud) < sum(quiet) and max(quiet) < 12


def test_suspicion_fades_out_of_sight_and_resets(kit):
    world = kit.open_field(kit.world(7, "rogue"))
    px, py = world.player.position.point
    goblin = kit.place(world, "goblin", (px + 12, py))
    goblin.awareness.suspicion = 40
    kit.rules.stealth.watch(world, [])
    assert goblin.awareness.suspicion == 25 and not goblin.awareness.aware
    goblin.awareness.forget()
    assert goblin.awareness.suspicion == 0


def test_loud_heroes_start_below_zero_and_quiet_gear_pays_it_off(kit):
    player = kit.world(1, "paladin").player
    derive = kit.rules.stats.derive
    player.equipment.slots.pop("armor")
    dexterity = derive(player).dexterity
    assert derive(player).stealth == dexterity - 10 < 0
    player.equipment.slots["cape"] = "smoke_shroud"
    assert derive(player).stealth == derive(player).dexterity


def test_only_chosen_classes_and_races_change_stealth(kit):
    quiet = {"rogue": 10, "monk": 5, "blood_warlock": 5, "vampire": 5, "halfling": 5}
    loud = ("warrior", "paladin", "berserker", "orc", "minotaur", "ashborn")
    expected = quiet | dict.fromkeys(loud, -10)
    templates = kit.content.classes | kit.content.races
    found = {key: item.mods["stealth"] for key, item in templates.items() if "stealth" in item.mods}
    assert found == expected
