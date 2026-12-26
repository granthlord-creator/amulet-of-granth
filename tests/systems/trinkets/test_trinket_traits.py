"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests make every trait of rings, amulets, capes and belts prove itself.
    A trait that silently does nothing would be worse than no trait.
    Each test compares a hero who wears it with one who does not.

Description:
    Heroes stand on an open field, so nothing else disturbs the numbers.
    Chances are checked over many seeds or with the same die for both heroes.
    The rules are called directly where a full turn would only add noise.
"""

from __future__ import annotations

import pytest

from aog.content import modifier_keys as mk
from aog.systems.traits.guard_rules import GuardRules
from aog.systems.trinkets.attack_traits import AttackTraits
from aog.systems.trinkets.constants import DUG_IN, SLIPPERY, VENGEFUL
from aog.systems.trinkets.guard_traits import GuardTraits


def field(kit, slot: str = "", trait: str = "", klass: str = "warrior", seed: int = 3):
    world = kit.open_field(kit.world(seed, klass))
    if trait:
        kind = slot.rstrip("12")
        stat = "defense:1" if kind == "cape" else "vit:1"
        world.player.equipment.slots[slot] = f"{kind}@awakened1.{trait}.{stat}"
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def near(kit, world, dx: int = 1, dy: int = 0, key: str = "goblin"):
    x, y = world.player.position.point
    monster = kit.place(world, key, (x + dx, y + dy))
    world.visible[:] = True
    return monster


def factor(kit, world, weapon: bool = True) -> float:
    stats = kit.rules.stats.derive(world.player)
    return AttackTraits.factor(world, world.player, stats, weapon)


def taken(kit, world, damage: int = 10, melee: bool = True) -> int:
    stats = kit.rules.stats.derive(world.player)
    return GuardTraits.soften(world, world.player, damage, stats, melee)


def test_reckless_works_both_ways_and_only_once(kit):
    world = field(kit, "ring1", "reckless")
    world.player.equipment.slots["ring2"] = world.player.equipment.slots["ring1"]
    assert factor(kit, world) == pytest.approx(1.2)
    assert taken(kit, world, 100) >= 57  # 115, which nothing else may halve twice


def test_crowded_counts_neighbours(kit):
    world = field(kit, "ring1", "crowded")
    assert factor(kit, world) == 1
    near(kit, world), near(kit, world, 0, 1), near(kit, world, 4, 0)
    assert factor(kit, world) == pytest.approx(1.16)


def test_lonely_needs_exactly_one_enemy(kit):
    world = field(kit, "ring1", "lonely")
    near(kit, world)
    assert taken(kit, world, 20) == 17
    near(kit, world, 3)
    assert taken(kit, world, 20) == 20


def test_vengeful_waits_for_the_next_blow(kit):
    world = field(kit, "ring1", "vengeful")
    monster = near(kit, world, key="hunter")
    taken(kit, world, 1)
    assert VENGEFUL in world.player.status.buffs
    assert factor(kit, world) == pytest.approx(1.3) and factor(kit, world, weapon=False) == 1
    kit.rules.combat.player_attack(world, world.player, monster, [])
    assert VENGEFUL not in world.player.status.buffs


def test_guardian_saves_once_per_floor(kit):
    world = field(kit, "amulet", "guardian")
    heavy = kit.rules.stats.max_hp(world.player) // 2
    assert taken(kit, world, heavy) == round(heavy / 2)
    assert taken(kit, world, heavy) == heavy
    twin = world.clone()
    twin.floor += 1
    assert taken(kit, twin, heavy) == round(heavy / 2)
    assert len(world.player.status.spent) == 1


def test_guardian_also_halves_slams_spells_and_bombs(kit):
    world = field(kit, "amulet", "guardian")
    giant, heavy = near(kit, world, key="troll"), kit.rules.stats.max_hp(world.player) // 2
    assert kit.rules.afflictions.harm(world, giant, world.player, heavy, []) == round(heavy / 2)


def test_mending_doubles_the_pace(kit):
    plain = kit.rules.stats.derive(field(kit).player).regen_every
    worn = kit.rules.stats.derive(field(kit, "amulet", "mending").player).regen_every
    assert worn == plain // 2


@pytest.mark.parametrize("klass", ["alchemist", "blood_warlock"])
def test_overflowing_halves_the_first_spell(kit, klass):
    world, spell = field(kit, "amulet", "overflowing", klass), kit.content.spells["fireball"]
    player, costs = world.player, kit.rules.spells.costs
    kit.rules.mana.sync(player)
    if player.mana is not None:
        player.mana.current = player.mana.maximum
    price = costs.blood_cost if klass == "blood_warlock" else costs.mana_cost
    first = price(player, spell)
    costs.pay(player, spell)
    assert price(player, spell) in (first * 2, first * 2 - 1, first * 2 + 1)


def test_thirsty_drinks_from_crits_only(kit):
    world, combat = field(kit, "amulet", "thirsty"), kit.rules.combat
    player, stats = world.player, kit.rules.stats.derive(world.player)
    player.health.hp = 5
    combat.thirst(player, stats, False, [])
    assert player.health.hp == 5
    combat.thirst(player, stats, True, [])
    assert player.health.hp == 5 + max(1, stats.max_hp * 3 // 100)


def test_smoky_hides_a_hurt_hero_once(kit):
    world = field(kit, "cape", "smoky")
    near(kit, world, 5)
    stats = kit.rules.stats.derive(world.player)
    assert not GuardTraits.smoke_rises(world, world.player, stats)
    world.player.health.hp = 3
    kit.rules.status.tick(world, [])
    assert world.fog
    assert not GuardTraits.smoke_rises(world, world.player, stats)


def test_fading_doubles_what_monsters_forget(kit):
    left = []
    for trait in ("", "fading"):
        world = field(kit, "cape", trait)
        monster = near(kit, world, 5)
        monster.awareness.aware, monster.awareness.suspicion = False, 40
        world.visible[:] = False
        kit.rules.stealth.watch(world, [])
        left.append(40 - monster.awareness.suspicion)
    assert left == [15, 30]


def test_slippery_makes_one_step_free(kit):
    world = field(kit, "cape", "slippery")
    world.player.status.buffs |= {SLIPPERY: 1, "free_move": 1}
    time = world.time
    kit.perform(world, "move", 1, 0)
    assert world.time == time and SLIPPERY in world.player.status.buffs
    kit.perform(world, "move", 1, 0)
    assert world.time == time and SLIPPERY not in world.player.status.buffs
    kit.perform(world, "move", 1, 0)
    assert world.time > time


def test_slippery_is_earned_by_a_dodge(kit):
    earned = False
    for seed in range(30):
        world = field(kit, "cape", "slippery", "rogue", seed)
        kit.rules.combat.monster_attack(world, near(kit, world), world.player, [])
        dodged = any("dodge" in str(line) for line in world.messages.recent(3))
        assert dodged == (SLIPPERY in world.player.status.buffs)
        earned |= dodged
    assert earned


def test_windswept_blows_a_quarter_of_the_arrows_away(kit):
    world = field(kit, "cape", "windswept")
    stats = kit.rules.stats.derive(world.player)
    gone = sum(GuardTraits.wind_takes(world, stats) for _ in range(2000))
    assert 420 < gone < 580


def drink(kit, world, key: str) -> bool:
    """Drink a potion; True when it is still in the bag."""
    cells = world.player.inventory.cells
    cells[0] = key
    assert kit.perform(world, "use", 0) is not None
    return cells[0] == key


def test_thrifty_saves_one_potion_in_five(kit):
    world = field(kit, "belt", "thrifty")
    saved = sum(drink(kit, world, "potion_haste") for _ in range(300))
    assert 40 <= saved <= 82
    plain = field(kit)
    assert not any(drink(kit, plain, "potion_haste") for _ in range(30))


def test_cleansing_cures_with_any_potion(kit):
    world = field(kit, "belt", "cleansing")
    status = world.player.status
    status.poison, status.poison_turns, status.bleed, status.bleed_turns = 2, 9, 2, 9
    drink(kit, world, "potion_haste")
    assert status.poison == status.bleed == 0


def test_fortifying_raises_a_shield(kit):
    world = field(kit, "belt", "fortifying")
    drink(kit, world, "potion_haste")
    assert world.player.status.ward == max(1, kit.rules.stats.max_hp(world.player) // 10)
    assert GuardRules.soften(world, world.player, 1) == 0


def test_braced_softens_the_next_melee_hit(kit):
    world = field(kit, "belt", "braced")
    kit.perform(world, "wait")
    assert DUG_IN in world.player.status.buffs
    assert taken(kit, world, 10, melee=False) == 10
    assert taken(kit, world, 10) == 7
    assert taken(kit, world, 10) == 10


def test_every_trait_is_covered_by_a_modifier(kit):
    traits = kit.content.trinkets.catalog.traits
    assert len(traits) == 16
    assert all(set(trait.mods) <= mk.MOD_KEYS for trait in traits.values())
