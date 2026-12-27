"""
Classes or Structs:
    None

Purpose:
    These tests check staves, wands and orbs, and the traits of magic gear.
    A staff must reward waiting, a wand mixing spells and an orb finishing enemies.
    Costs and strength are compared with the same hero holding a plain item.

Description:
    Heroes stand on an open field and cast through the real cast command.
    Spell failure is switched off, because it would hide the numbers under test.
    Focus is read through the stats, which is what spells and abilities use.
"""

from __future__ import annotations

import pytest

from aog.systems.habits.focus_habit import FocusHabit
from aog.systems.habits.spell_habits import SpellHabits
from aog.systems.spells.spell_failure import SpellFailure

BOLTS = ("frost_bolt", "blood_lance")


@pytest.fixture(autouse=True)
def steady_hands(monkeypatch):
    monkeypatch.setattr(SpellFailure, "chance", lambda *_: 0)


def field(kit, weapon: str, klass: str = "elementalist", **worn: str):
    world = kit.open_field(kit.world(3, klass))
    slots = world.player.equipment.slots
    slots.pop("hand1", None), slots.pop("hand2", None)
    slots["hand1"] = weapon
    slots.update(worn)
    for spell in BOLTS:
        world.player.spellbook.learn(spell)
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    kit.rules.spells.costs.mana.sync(world.player)
    world.player.mana.current = kit.rules.stats.max_mana(world.player)
    return world


def foe(kit, world, dx: int = 3, hp: int = 5000):
    x, y = world.player.position.point
    monster = kit.place(world, "orc", (x + dx, y))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.combat.base_defense = 0
    monster.awareness.notice((x, y))
    monster.status.buffs["frozen"] = 99
    world.visible[:] = True
    return monster


def cost(kit, world, spell: str = "frost_bolt") -> int:
    return kit.rules.spells.costs.mana_cost(world.player, kit.content.spells[spell])


def cast(kit, world, target, spell: str = "frost_bolt") -> None:
    world.cooldowns.pop(spell, None)
    assert kit.perform(world, "cast", spell, *target.position.point) is not None
    while world.projectiles:
        kit.perform(world, "wait")


def focus(kit, world) -> int:
    return FocusHabit.pct(world.player, kit.rules.modifiers.of(world.player))


@pytest.mark.parametrize("staff, steps", [("yew_staff", (0, 30, 30, 30)),
                                          ("yew_staff+3", (0, 45, 45, 45)),
                                          ("yew_staff@awakened3.unmoving", (0, 30, 45, 60)),
                                          ("yew_wand", (0, 0, 0, 0))])
def test_a_staff_gathers_focus_while_its_hero_stands_still(kit, staff, steps):
    world = field(kit, staff)
    before = kit.rules.stats.ability_pct(world.player)
    for pct in steps:
        assert focus(kit, world) == pct
        kit.perform(world, "wait")
    grown = kit.rules.stats.ability_pct(world.player)
    assert grown == before * (100 + steps[-1]) // 100
    kit.perform(world, "move", 0, 1)
    assert focus(kit, world) == 0


def test_magic_uses_up_focus_once(kit):
    world = field(kit, "yew_staff")
    target = foe(kit, world)
    kit.perform(world, "wait")
    cast(kit, world, target)
    # Waiting for the missile to land may already gather the next Focus.
    kit.perform(world, "move", 0, 1)
    kit.perform(world, "wait")
    assert focus(kit, world) == 30
    kit.perform(world, "cast", "blood_lance", *target.position.point)
    assert focus(kit, world) == 0


def test_a_wand_makes_a_different_spell_cheaper(kit):
    world = field(kit, "yew_wand")
    target, plain = foe(kit, world), cost(kit, world)
    cast(kit, world, target)
    assert cost(kit, world) == plain
    cast(kit, world, target, "blood_lance")
    assert cost(kit, world) == pytest.approx(plain * 0.7, abs=1)
    world.player.equipment.slots["hand1"] = "yew_wand+3"
    assert cost(kit, world) == pytest.approx(plain * 0.55, abs=1)
    world.player.equipment.slots["hand1"] = "yew_wand@awakened3.fickle"
    assert cost(kit, world) == pytest.approx(plain * 0.4, abs=1)
    world.player.status.last_spell = "frost_bolt"
    assert cost(kit, world) == pytest.approx(plain * 1.5, abs=1)


@pytest.mark.parametrize("weapon, share", [("yew_wand@awakened3.resonant", 0.5),
                                           ("yew_staff@awakened3.resonant", 0.25)])
def test_every_third_spell_is_cheap_with_a_resonant_item(kit, weapon, share):
    world = field(kit, weapon)
    target, plain, costs = foe(kit, world), cost(kit, world), []
    for _ in range(6):
        costs.append(cost(kit, world))
        world.player.mana.current = kit.rules.stats.max_mana(world.player)
        cast(kit, world, target)
    cheap = pytest.approx(plain * share, abs=1)
    assert costs[:2] == costs[3:5] == [plain, plain]
    assert costs[2] == cheap and costs[5] == cheap


@pytest.mark.parametrize("orb, share", [("yew_orb", 0.5), ("yew_orb+3", 0.75)])
def test_an_orb_pays_for_a_spell_that_kills(kit, orb, share):
    world = field(kit, "steel_dagger", hand2=orb)
    player, mods = world.player, kit.rules.modifiers.of(world.player)
    mana = kit.rules.spells.costs.mana
    player.mana.current = 1
    SpellHabits.paid(player, "frost_bolt", 10, 0)
    for _ in range(2):  # The second kill of the same cast gives nothing.
        SpellHabits.killed(world, player, mods, mana, "frost_bolt", 50, [])
    assert player.mana.current == 1 + round(10 * share)


def test_a_killing_spell_is_noticed_in_play(kit):
    world = field(kit, "steel_dagger", hand2="yew_orb@awakened3.restless")
    world.cooldowns["blood_lance"] = 9
    cast(kit, world, foe(kit, world, hp=1))
    assert world.cooldowns["blood_lance"] <= 6
    assert "mana:frost_bolt" not in world.player.status.stamps


def test_blood_comes_back_as_health(kit):
    world = field(kit, "yew_wand", "blood_warlock", hand2="yew_orb")
    player, mods = world.player, kit.rules.modifiers.of(world.player)
    player.health.hp -= 12
    had = player.health.hp
    SpellHabits.paid(player, "blood_lance", 0, 10)
    top = kit.rules.stats.max_hp(player)
    SpellHabits.killed(world, player, mods, kit.rules.spells.costs.mana, "blood_lance", top, [])
    assert player.health.hp >= had and player.health.hp <= had + 5


def test_a_fussy_item_loves_one_school(kit):
    world = field(kit, "yew_staff@awakened3.fussy.frost:25")
    harm = kit.rules.spells.get("frost_bolt")._harm
    spells = kit.content.spells
    assert harm.taste(world.player, spells["frost_bolt"]) == 125
    assert harm.taste(world.player, spells["blood_lance"]) == 75
    name = kit.content.item(world.player.equipment.slots["hand1"])
    assert name.trait.startswith("Frost spells") and name.difficult


def test_kindled_and_studious_mix_blade_and_magic(kit):
    world = field(kit, "elven_sword", hand2="yew_orb@awakened3.kindled",
                  amulet="amulet@awakened3.studious.int:1")
    target = foe(kit, world, 1)
    plain = cost(kit, world)
    kit.perform(world, "move", 1, 0)
    first = 5000 - target.health.hp
    assert cost(kit, world) == pytest.approx(plain * 0.7, abs=1)
    cast(kit, world, target)
    assert cost(kit, world) == plain and "kindled" in target.status.buffs
    had = target.health.hp
    kit.perform(world, "move", 1, 0)
    assert had - target.health.hp > first * 1.15
    assert "kindled" not in target.status.buffs


def test_enchanting_magic_gear_raises_spell_power(kit):
    powers = [
        kit.rules.stats.derive(field(kit, "yew_wand", hand2=orb).player)
        for orb in ("yew_orb", "yew_orb+2")
    ]
    assert powers[1].spell_power - powers[0].spell_power == 4
    assert powers[1].defense == powers[0].defense


def test_casters_start_with_their_tools(kit):
    for klass, tool in (("elementalist", "cracked_staff"), ("blood_warlock", "cracked_wand")):
        assert kit.world(1, klass).player.equipment.slots["hand1"] == tool
