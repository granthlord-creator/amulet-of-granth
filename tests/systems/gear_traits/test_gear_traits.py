"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests make every trait of weapons, shields and armour prove itself.
    A trait that silently does nothing would be worse than no trait.
    Most tests compare a hero who wears it with one who does not.

Description:
    Heroes stand on an open field, so nothing else disturbs the numbers.
    Enemies get plenty of health when they have to survive what is measured.
    Rules are called directly where a full turn would only add noise.
"""

from __future__ import annotations

import pytest

from aog.systems.gear_traits.armour_traits import ArmourTraits
from aog.systems.gear_traits.blow_traits import BlowTraits
from aog.systems.gear_traits.constants import SPRINGING, STEADY_AIM
from aog.systems.traits.incoming_hit_rules import IncomingHitRules

WORN = {
    "hand1": "steel_sword",
    "bow": "yew_shortbow",
    "hand2": "steel_buckler",
    "armor": "steel_chainmail",
    "helmet": "steel_helm",
    "gloves": "steel_gauntlets",
    "boots": "steel_greaves",
}


def field(kit, slot: str = "", trait: str = "", klass: str = "warrior", seed: int = 3):
    world = kit.open_field(kit.world(seed, klass))
    slots = world.player.equipment.slots
    if slot == "bow":
        slots.pop("hand1", None), slots.pop("hand2", None)
        slots["ammo"] = "arrows*20"
    if slot:
        suffix = f"@awakened3.{trait}" if trait else ""
        slots["hand1" if slot == "bow" else slot] = WORN[slot] + suffix
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int = 1, dy: int = 0, hp: int = 500, key: str = "orc"):
    x, y = world.player.position.point
    monster = kit.place(world, key, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.awareness.notice((x, y))
    world.visible[:] = True
    return monster


def stats(kit, world):
    return kit.rules.stats.derive(world.player)


def test_eager_and_merciless_pick_their_moment(kit):
    eager, cruel = field(kit, "hand1", "eager"), field(kit, "hand1", "merciless")
    target = foe(kit, eager, hp=90)
    assert BlowTraits.factor(target, stats(kit, eager)) == pytest.approx(1.4)
    assert BlowTraits.factor(target, stats(kit, cruel)) == 1
    target.health.hp = 29
    assert BlowTraits.factor(target, stats(kit, eager)) == 1
    assert BlowTraits.factor(target, stats(kit, cruel)) == pytest.approx(1.4)


def test_hungry_heals_and_springing_frees_a_step(kit):
    world = field(kit, "hand1", "hungry")
    world.player.equipment.slots["boots"] = "steel_greaves@awakened3.springing"
    player = world.player
    player.health.hp = 5
    kit.rules.combat._death._kills.reward(player, [])
    assert player.health.hp == 5 + max(1, stats(kit, world).max_hp * 5 // 100)
    player.status.buffs.clear()
    kit.rules.combat._death.kill(world, foe(kit, world), [])
    assert SPRINGING in player.status.buffs
    time = world.time
    kit.perform(world, "move", -1, 0)
    assert world.time == time and SPRINGING not in player.status.buffs


def test_silent_hides_only_after_an_unseen_kill(kit):
    for aware in (True, False):
        world = field(kit)
        world.player.equipment.slots["hand1"] = "steel_dagger@awakened3.silent"
        target = foe(kit, world, hp=1)
        target.awareness.aware = aware
        kit.rules.combat.player_attack(world, world.player, target, [])
        assert ("hidden" in world.player.status.buffs) != aware


def shoot(kit, world, target, times: int = 1) -> None:
    for _ in range(times):
        assert kit.perform(world, "fire", *target.position.point) is not None
        for _ in range(4):
            kit.perform(world, "wait")


@pytest.mark.parametrize("trait", ["", "piercing"])
def test_piercing_hits_exactly_one_more(kit, trait):
    world = field(kit, "bow", trait, "rogue")
    row = [foe(kit, world, dx) for dx in (3, 4, 5)]
    for monster in row:
        monster.status.buffs["frozen"] = 99
    shoot(kit, world, row[0])
    hurt = [monster.health.hp < 500 for monster in row]
    assert hurt == [True, bool(trait), False]


def test_returning_arrows_always_land_on_the_floor(kit):
    world = field(kit, "bow", "returning", "rogue")
    target = foe(kit, world, 3)
    target.status.buffs["frozen"] = 99
    shoot(kit, world, target, 6)
    stacks, lying = kit.rules.ranged.stacks, world.floor_items.values()
    found = sum(stacks.count(key) for key in lying if "arrow" in key)
    assert found == 6


def test_steady_rewards_standing_still(kit):
    world = field(kit, "bow", "steady", "rogue")
    ranged, player = kit.rules.ranged, world.player
    moving = ranged.shot_power(player, ranged.loadout(player))
    kit.perform(world, "wait")
    assert STEADY_AIM in player.status.buffs
    assert ranged.shot_power(player, ranged.loadout(player)) == int(moving * 1.3)
    kit.perform(world, "move", 1, 0)
    assert STEADY_AIM not in player.status.buffs


def test_a_block_can_stun_and_heal(kit, monkeypatch):
    monkeypatch.setattr(IncomingHitRules, "avoid", staticmethod(lambda *_: None))
    monkeypatch.setattr(IncomingHitRules, "blocks", staticmethod(lambda *_: True))
    for trait in ("", "answering", "rallying"):
        world = field(kit, "hand2", trait)
        monster, world.player.health.hp = foe(kit, world), 5
        before = monster.energy.energy
        kit.rules.combat.monster_attack(world, monster, world.player, [])
        assert (monster.energy.energy < before) == (trait == "answering")
        assert (world.player.health.hp > 5) == (trait == "rallying")


def test_mirrored_sends_arrows_back(kit):
    for trait in ("", "mirrored"):
        world = field(kit, "hand2", trait)
        archer = foe(kit, world, 4, key="skeleton_archer")
        kit.rules.combat.shield.block_arrow(world, archer, world.player, 12, [])
        assert (archer.health.hp < 500) == bool(trait)


def test_thorned_and_stubborn_armour(kit):
    plain, thorned = field(kit, "armor"), field(kit, "armor", "thorned")
    assert stats(kit, thorned).thorns == stats(kit, plain).thorns + 4
    world = field(kit, "armor", "stubborn")
    healthy = stats(kit, world).defense
    world.player.health.hp = 3
    assert stats(kit, world).defense == healthy + healthy // 2
    sources = kit.rules.breakdown.breakdown(world, "defense")
    assert sum(source.amount for source in sources.sources) == healthy + healthy // 2


def test_watchful_halves_only_the_first_hit_of_a_stranger(kit):
    world = field(kit, "helmet", "watchful")
    player, mods = world.player, stats(kit, world).mods
    stranger, known = foe(kit, world), foe(kit, world, 2)
    world.visible[:] = False
    world.visible[known.position.point] = True
    ArmourTraits.look_around(world, player, mods)
    assert ArmourTraits.wary(world, player, known, 20, mods) == 20
    assert ArmourTraits.wary(world, player, stranger, 20, mods) == 10
    assert ArmourTraits.wary(world, player, stranger, 20, mods) == 20


def test_clear_headed_and_sure_footed(kit):
    plain, clear = field(kit), field(kit, "helmet", "clear_headed")
    firm = field(kit, "boots", "sure_footed")
    for world in (plain, clear, firm):
        kit.rules.afflictions.apply_condition(world.player, "frozen", 5, [])
    turns = [w.player.status.buffs["sloth"] for w in (plain, clear, firm)]
    assert turns == [5, 3, 5]
    firm.player.status.buffs.clear()
    kit.rules.afflictions.apply_condition(firm.player, "rooted", 5, [])
    assert "sloth" not in firm.player.status.buffs


def test_thoughtful_casters_only_pay_when_it_works(kit):
    for trait in ("", "thoughtful"):
        failed = 0
        for seed in range(12):
            world = field(kit, "helmet", trait, seed=seed)
            player, target = world.player, foe(kit, world, 3)
            player.spellbook.learn("spark")
            player.progression.stats["int"] = 3
            kit.rules.mana.sync(player)
            if player.mana is None or player.mana.current < 5:
                player.mana.maximum = player.mana.current = 30
            before = player.mana.current
            kit.rules.spells.cast(world, player, "spark", target.position.point, [])
            if any("fizzles" in str(line) for line in world.messages.recent(2)):
                failed += 1
                assert (player.mana.current == before) == bool(trait)
        assert failed


def test_quick_hands_change_weapons_for_free(kit):
    for trait in ("", "quick_handed"):
        world = field(kit, "gloves", trait)
        index, time = kit.put(world, "steel_mace"), world.time
        assert kit.perform(world, "equip", index, "hand1") is not None
        assert (world.time == time) == bool(trait)


def test_crushing_never_stuns_twice_in_a_row(kit):
    world = field(kit, "gloves", "crushing")
    target, stunned = foe(kit, world), []
    for crit in (True, True, True, False):
        before = target.energy.energy
        BlowTraits.crush(kit.rules.stats, target, stats(kit, world), crit, [])
        stunned.append(target.energy.energy < before)
    assert stunned == [True, False, True, False]


def test_every_fourth_hit_lands_twice(kit):
    world = field(kit, "gloves", "flurrying")
    target, hits = foe(kit, world), []
    for _ in range(8):
        events = []
        kit.rules.combat.player_attack(world, world.player, target, events)
        hits.append(sum(type(event).__name__ == "AttackHitEvent" for event in events))
    assert hits == [1, 1, 1, 2, 1, 1, 1, 2]


def test_soft_boots_halve_suspicion(kit):
    plain, soft = field(kit, "boots"), field(kit, "boots", "soft")
    gains = [kit.rules.stealth.suspicion_gain(w, foe(kit, w, 4)) for w in (plain, soft)]
    assert abs(gains[0] / 2 - gains[1]) <= 1


def test_the_element_scroll_wants_a_plain_melee_weapon(kit):
    for weapon, works in (
        ("steel_sword", True),
        ("steel_sword+2", True),
        ("steel_sword~fire", False),
        ("steel_sword@awakened3.eager", False),
        ("yew_shortbow", False),
    ):
        world = field(kit)
        world.player.equipment.slots["hand1"] = weapon
        world.player.equipment.slots.pop("hand2", None)
        world.identification.learn("scroll_enchantment")
        index = kit.put(world, "scroll_enchantment")
        assert (kit.perform(world, "use", index) is not None) == works
        assert (world.player.inventory.cells[index] is None) == works
        assert ("~" in world.player.equipment.slots["hand1"]) == (works or "~" in weapon)


@pytest.mark.parametrize("key", ["steel_sword", "steel_axe", "steel_greatsword", "steel_greataxe"])
def test_only_axes_hit_enemies_beside_the_target(kit, key):
    world = field(kit)
    slots = world.player.equipment.slots
    slots.clear()
    slots["hand1"] = key
    x, y = world.player.position.point
    spots = ((x + 1, y), (x + 1, y + 1), (x, y - 1), (x - 1, y))
    foes = [kit.place(world, "orc", spot) for spot in spots]
    for monster in foes:
        monster.health.hp = monster.health.base_max_hp = 500
        monster.awareness.notice((x, y))
        monster.energy.energy = -9999
    kit.perform(world, "move", 1, 0)
    main, near, _, behind = (500 - m.health.hp for m in foes)
    assert main > 0 and behind == 0
    assert 0 < near < main if "axe" in key else near == 0


def test_an_awakened_axe_still_swings_wide(kit):
    for base in ("axe", "greataxe"):
        item = kit.content.item(f"steel_{base}@awakened3.hungry")
        assert item.habit["wide_swing"] and item.mods["hungry"]
