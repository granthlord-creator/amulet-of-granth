"""
Classes or Structs:
    None. This module contains tests for the Alchemist from level 1 to level 20.

Purpose:
    These tests pin down the bomber and the brute that an Alchemist can become.
    They also cover how potions are brewed, poured, left as clouds and drunk for longer.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts an Alchemist with the wanted talents into an open field.
    Enemies get plenty of health and no energy, unless the test needs them to walk.
    Bags are emptied first where the potions in them matter.
"""

from __future__ import annotations

import pytest

from aog.systems.crafts.mutagen_rules import MutagenRules


def alchemist(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "alchemist"))
    player = world.player
    player.progression.talents.extend(talents)
    player.progression.stats["vit"] = 200
    player.health.hp = kit.rules.stats.max_hp(player)
    player.inventory.cells[:] = [None] * len(player.inventory.cells)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", energy: int = -100000):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = 5000
    monster.awareness.notice((x, y))
    monster.energy.energy = energy
    return monster


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def use(kit, world, key: str, tile=None) -> None:
    kit.rules.abilities.get(key).activate(world, world.player, [], tile)


def zones(world) -> list[str]:
    return [zone.effect_key for zone in world.zones]


def test_tar_makes_steps_take_twice_as_long(kit):
    steps = {}
    for tar in (False, True):
        world = alchemist(kit, "tar_flask")
        x, y = world.player.position.point
        orc = foe(kit, world, 7, energy=0)
        if tar:
            use(kit, world, "tar_flask", (x + 6, y))
        for _ in range(4):
            kit.perform(world, "wait")
        steps[tar] = x + 7 - orc.position.x
    assert steps[False] >= 3 and steps[True] <= (steps[False] + 1) // 2
    assert steps[True] >= 1


def test_only_a_bomb_sets_tar_on_fire(kit):
    world = alchemist(kit, "tar_flask")
    x, y = world.player.position.point
    orc = foe(kit, world, 4)
    use(kit, world, "tar_flask", (x + 4, y))
    kit.perform(world, "wait")
    assert not lost(orc) and zones(world) == ["tar_flask"]
    use(kit, world, "bomb", (x + 6, y))  # the edge of the blast is enough
    assert not lost(orc) and zones(world) == ["burning_tar"]
    for _ in range(5):
        kit.perform(world, "wait")
    power = kit.rules.stats.ability_damage(world.player, 3)
    assert lost(orc) == 3 * power and not world.zones


def test_mutagen_turns_intelligence_into_blows(kit):
    world = alchemist(kit, "mutagen")
    player, stats = world.player, kit.rules.stats.derive(world.player)
    assert MutagenRules.factor(player, stats) == 1
    assert kit.perform(world, "ability", "mutagen") is not None
    assert MutagenRules.factor(player, stats) == pytest.approx(1 + stats.intelligence * 0.05)
    assert player.status.ward == stats.max_hp // 5
    for _ in range(8):
        kit.perform(world, "wait")
    assert MutagenRules.pct(player, stats) == 0 and player.status.ward == 0


@pytest.mark.parametrize("talents, bombs", [((), 3), (("strong_mixture",), 5)])
def test_strong_mixture_lasts_for_five_bombs(kit, talents, bombs):
    world = alchemist(kit, *talents)
    kit.perform(world, "pour", kit.put(world, "potion_might"))
    assert world.player.craft.brew_bombs == bombs


def test_fine_distilling_makes_what_you_have_drunk(kit):
    world = alchemist(kit, "tar_flask", "fine_distilling")
    distill, player = kit.rules.abilities.get("distill"), world.player
    kit.perform(world, "use", kit.put(world, "potion_might"))
    kit.perform(world, "use", kit.put(world, "potion_fortitude"))
    kit.put(world, "potion_sloth")
    kit.put(world, "potion_poison")
    assert distill.recipes(world, player) == ("potion_healing", "potion_might")
    assert kit.perform(world, "make", "distill", "potion_fortitude") is None
    assert kit.perform(world, "make", "distill", "potion_haste") is None
    assert kit.perform(world, "make", "distill", "potion_might") is not None
    assert [c for c in player.inventory.cells if c] == ["potion_might"]
    assert world.cooldowns["distill"] > 0


def test_distill_never_uses_up_healing(kit):
    world = alchemist(kit, "tar_flask", "fine_distilling")
    world.player.craft.tasted = ["potion_might"]
    kit.put(world, "potion_healing")
    kit.put(world, "potion_sloth")
    assert kit.rules.abilities.unavailable(world, world.player, "distill") is not None
    assert kit.perform(world, "make", "distill", "potion_might") is None


def test_acid_burns_and_halves_defense(kit):
    world = alchemist(kit, "acid_flask")
    orc = foe(kit, world, 3)
    defense = kit.rules.stats.defense(orc)
    use(kit, world, "acid_flask", orc.position.point)
    kit.perform(world, "wait")
    assert kit.rules.stats.defense(orc) == defense // 2
    for _ in range(6):
        kit.perform(world, "wait")
    assert lost(orc) == 4 * kit.rules.stats.ability_damage(world.player, 3)
    assert kit.rules.stats.defense(orc) == defense


def test_field_brew_offers_the_same_three_and_works_once(kit):
    world = alchemist(kit, "field_brew")
    brew, offers = kit.rules.abilities.get("field_brew"), set()
    for floor in range(1, 40):
        world.floor = floor
        found = brew.recipes(world, world.player)
        assert len(set(found)) == 3 and "potion_fortitude" not in found
        assert found == brew.recipes(world, world.player)
        offers.add(found)
    assert len(offers) > 10
    assert kit.perform(world, "make", "field_brew", found[1]) is not None
    assert found[1] in world.player.inventory.cells
    assert kit.perform(world, "make", "field_brew", found[0]) is None
    world.floor_counters.clear()
    assert kit.rules.abilities.unavailable(world, world.player, "field_brew") is None


@pytest.mark.parametrize("brew, stays", [("potion_poison", True), ("potion_might", False)])
def test_toxic_clouds_keep_the_potion_in_the_air(kit, brew, stays):
    world = alchemist(kit, "toxic_clouds")
    orc = foe(kit, world, 3)
    kit.rules.brews.pour(world.player, brew)
    use(kit, world, "bomb", orc.position.point)
    assert zones(world) == (["toxic_cloud"] if stays else [])
    if stays:
        dose = list(orc.status.dots["venom"])
        kit.perform(world, "wait")
        assert orc.status.dots["venom"] == dose  # renewed, but never doubled
        late = foe(kit, world, 4)
        kit.perform(world, "wait")
        assert "venom" in late.status.dots


def test_stone_holds_only_once_and_never_a_boss(kit):
    world = alchemist(kit)
    orc, king = foe(kit, world, 3), foe(kit, world, 3, 1, kind="grumhold")
    splash, energy = kit.rules.brews.splash, king.energy.energy
    for monster in (orc, orc, king):
        splash(monster, "potion_stoneskin", 1, [])
    assert orc.energy.energy == -100000 - kit.rules.stats.move_time(orc)
    assert king.energy.energy == energy and "slowed" in king.status.buffs


def test_long_brew_stretches_one_potion_at_a_time(kit):
    turns = {}
    for talents in ((), ("long_brew",)):
        world = alchemist(kit, *talents)
        for key in ("might", "haste", "stoneskin"):
            kit.rules.items.use(world, world.player, kit.put(world, f"potion_{key}"), (), [])
            turns[bool(talents), key] = world.player.status.buffs[key]
        kept = {"might", "haste", "stoneskin"} & world.player.status.buffs.keys()
        assert len(kept) == (1 if talents else 3)
    assert turns[True, "might"] == 3 * turns[False, "might"]
    assert turns[True, "stoneskin"] == 3 * turns[False, "stoneskin"]
    assert turns[True, "haste"] == 2 * turns[False, "haste"]
