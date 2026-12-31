"""
Classes or Structs:
    None

Purpose:
    These tests check what each melee weapon does on top of its damage.
    A habit must work with a plain weapon, get stronger at +3 and stay out of abilities.
    They also pin down the edges, such as walls, heavy enemies and second weapons.

Description:
    Every test stands a hero on an open field and attacks through real commands.
    Enemies have a lot of health and no Defense unless the test is about them.
    Damage is compared between two runs with the same seed, so dice rolls cancel out.
"""

from __future__ import annotations

import pytest

from aog.systems.habits.constants import BATTERED, FIST_STEP, RIPOSTE, VAULTING
from aog.systems.habits.guard_habits import GuardHabits
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules


@pytest.fixture(autouse=True)
def steady_dice(monkeypatch):
    monkeypatch.setattr(OutgoingDamageRules, "is_crit", staticmethod(lambda *_: False))


def field(kit, weapon: str, klass: str = "warrior", **worn: str):
    world = kit.open_field(kit.world(3, klass))
    slots = world.player.equipment.slots
    slots.pop("hand1", None), slots.pop("hand2", None)
    if weapon:
        slots["hand1"] = weapon
    slots.update(worn)
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int = 1, dy: int = 0, hp: int = 5000, key: str = "orc", defense: int = 0):
    x, y = world.player.position.point
    monster = kit.place(world, key, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.combat.base_defense = defense
    monster.awareness.notice((x, y))
    monster.status.buffs["frozen"] = 99
    world.visible[:] = True
    return monster


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def blow(kit, weapon: str, klass: str = "warrior", aware: bool = True, **worn: str) -> int:
    world = field(kit, weapon, klass, **worn)
    target = foe(kit, world)
    target.awareness.aware = aware
    kit.perform(world, "move", 1, 0)
    return lost(target)


@pytest.mark.parametrize("klass, usual, better", [("warrior", 1.0, 1.5), ("rogue", 3.0, 3.5)])
def test_a_dagger_punishes_enemies_that_look_away(kit, klass, usual, better):
    aware = blow(kit, "elven_dagger", klass)
    unaware = blow(kit, "elven_dagger", klass, aware=False)
    assert unaware == pytest.approx(aware * better, rel=0.08)
    sword = blow(kit, "elven_sword", klass), blow(kit, "elven_sword", klass, aware=False)
    assert sword[1] == pytest.approx(sword[0] * usual, rel=0.05)


def test_plus_three_improves_the_dagger(kit):
    aware, unaware = (blow(kit, "elven_dagger+3", aware=a) for a in (True, False))
    assert unaware == pytest.approx(aware * 1.75, rel=0.08)


def test_a_sword_answers_a_dodge_with_a_free_hit_once_per_turn(kit, monkeypatch):
    monkeypatch.setattr(IncomingHitRules, "avoid", staticmethod(lambda *_: "missed"))
    for weapon, free in (("steel_sword", True), ("steel_mace", False)):
        world = field(kit, weapon)
        target = foe(kit, world)
        kit.rules.combat.monster_attack(world, target, world.player, [])
        assert (RIPOSTE in world.player.status.buffs) == free
        time = world.time
        kit.perform(world, "move", 1, 0)
        assert (world.time == time) == free
        kit.rules.combat.monster_attack(world, target, world.player, [])
        # No time has passed after a free hit, so there is no second one.
        assert RIPOSTE not in world.player.status.buffs


def test_the_free_hit_is_lost_without_the_sword(kit):
    world = field(kit, "steel_sword")
    mods = kit.rules.modifiers.of(world.player)
    GuardHabits.avoided(world, world.player, mods, blocked=False)
    world.player.equipment.slots["hand1"] = "steel_mace"
    foe(kit, world)
    time = world.time
    kit.perform(world, "move", 1, 0)
    assert world.time > time


@pytest.mark.parametrize("weapon, share", [("elven_axe", 0.3), ("elven_axe+3", 0.45)])
def test_an_axe_hits_enemies_beside_the_target(kit, weapon, share):
    world = field(kit, weapon)
    target, beside, away = foe(kit, world), foe(kit, world, 1, 1), foe(kit, world, -1, 0)
    kit.perform(world, "move", 1, 0)
    assert lost(beside) == pytest.approx(lost(target) * share, abs=2)
    assert lost(away) == 0


@pytest.mark.parametrize("weapon, steps", [("steel_mace", (15, 30, 45, 60, 60)),
                                           ("steel_mace+3", (25, 50, 75, 75, 75))])
def test_a_mace_breaks_defense_and_the_enemy_recovers(kit, weapon, steps):
    world = field(kit, weapon)
    target = foe(kit, world, defense=100)
    for broken in steps:
        kit.perform(world, "move", 1, 0)
        assert kit.rules.stats.defense(target) == 100 - broken
    kit.perform(world, "wait")
    assert kit.rules.stats.defense(target) < 100
    kit.perform(world, "wait")
    kit.perform(world, "wait")
    assert BATTERED not in target.status.buffs and kit.rules.stats.defense(target) == 100


def test_a_spear_reaches_a_tile_away_and_through(kit):
    world = field(kit, "elven_spear")
    far = foe(kit, world, 2)
    start = world.player.position.point
    kit.perform(world, "move", 1, 0)
    assert lost(far) > 0 and world.player.position.point == start
    near, had = foe(kit, world, 1), lost(far)
    kit.perform(world, "move", 1, 0)
    assert lost(far) - had == pytest.approx(lost(near) * 0.6, abs=2)


def test_a_spear_does_not_strike_through_walls_or_at_things_unseen(kit):
    world = field(kit, "elven_spear")
    far = foe(kit, world, 2)
    x, y = world.player.position.point
    world.game_map.walkable[x + 1, y] = False
    kit.perform(world, "move", 1, 0)
    world.game_map.walkable[x + 1, y] = True
    world.visible[:] = False
    assert kit.rules.habits.in_reach(world, world.player, (1, 0)) is None
    assert lost(far) == 0


@pytest.mark.parametrize("weapon, share", [("elven_greatsword", 0.25), ("elven_greatsword+3", 0.4)])
def test_a_greatsword_meets_an_enemy_that_steps_closer(kit, weapon, share):
    whole = blow(kit, weapon)
    world = field(kit, weapon)
    first, second = foe(kit, world, 2, 0), foe(kit, world, -2, 0)
    for monster in (first, second):
        monster.status.buffs.clear()
    for _ in range(2):
        kit.perform(world, "wait")
    met = [m for m in (first, second) if lost(m)]
    assert len(met) == 1  # Only one enemy each turn.
    assert lost(met[0]) == pytest.approx(whole * share, rel=0.12)


def test_a_greatsword_does_nothing_when_the_hero_steps_closer(kit):
    world = field(kit, "elven_greatsword")
    target = foe(kit, world, 2)
    kit.perform(world, "move", 1, 0)
    assert lost(target) == 0


def test_a_greatsword_does_nothing_to_an_enemy_that_follows_a_retreat(kit):
    world = field(kit, "elven_greatsword")
    chaser = foe(kit, world)
    chaser.status.buffs.clear()
    chaser.energy.energy = 110  # Enough to move after every step of the hero.
    for _ in range(6):
        kit.perform(world, "move", -1, 0)
        assert chaser.position.distance_to(world.player.position) == 1  # It kept up.
    assert lost(chaser) == 0


def test_a_slow_follower_is_not_met_either(kit):
    world = field(kit, "elven_greatsword")
    chaser = foe(kit, world)
    kit.perform(world, "move", -1, 0)
    kit.perform(world, "move", -1, 0)
    chaser.status.buffs.clear()
    for _ in range(4):
        kit.perform(world, "wait")
    assert chaser.position.distance_to(world.player.position) == 1
    assert lost(chaser) == 0


def test_a_retreat_still_meets_other_enemies(kit):
    world = field(kit, "elven_greatsword")
    foe(kit, world)
    fresh = foe(kit, world, -3)
    fresh.status.buffs.clear()
    kit.perform(world, "move", -1, 0)
    kit.perform(world, "wait")
    assert lost(fresh) > 0


def test_an_enemy_that_leaves_by_itself_is_met_again(kit):
    world = field(kit, "elven_greatsword")
    target = foe(kit, world)
    x, y = target.position.point
    target.position.move_to(x + 1, y)
    target.status.buffs.clear()
    for _ in range(2):
        kit.perform(world, "wait")
    assert lost(target) > 0


@pytest.mark.parametrize("weapon, felled", [("elven_greataxe", 2), ("elven_greataxe+3", 3)])
def test_a_greataxe_carries_a_kill_on(kit, weapon, felled):
    world = field(kit, weapon)
    # They stand apart, so the wide swing alone never reaches them.
    row = [foe(kit, world, *at, hp=1) for at in ((1, 0), (-1, 1), (-1, -1), (0, -1))]
    kit.perform(world, "move", 1, 0)
    beside = 1  # The one at (0, -1) stands next to the target.
    assert sum(not m.alive for m in row) in (felled, felled + beside)


@pytest.mark.parametrize("weapon, tiles", [("steel_warhammer", 1), ("steel_warhammer+3", 2)])
def test_a_warhammer_pushes(kit, weapon, tiles):
    world = field(kit, weapon)
    target = foe(kit, world)
    start = target.position.point
    kit.perform(world, "move", 1, 0)
    assert target.position.point == (start[0] + tiles, start[1])


@pytest.mark.parametrize("weapon, share", [("elven_warhammer", 0.15), ("elven_warhammer+3", 0.25)])
def test_a_warhammer_hurts_whoever_it_crashes_together(kit, weapon, share):
    whole = blow(kit, weapon)
    world = field(kit, weapon)
    target, behind = foe(kit, world), foe(kit, world, 2)
    energy = target.energy.energy
    kit.perform(world, "move", 1, 0)
    assert lost(behind) == pytest.approx(whole * share, abs=1)
    assert lost(target) == pytest.approx(whole * (1 + share), abs=1)
    assert target.energy.energy >= min(energy, 0)  # It is hurt, but loses no turn.
    world = field(kit, weapon)
    target = foe(kit, world)
    world.game_map.walkable[target.position.x + 1, target.position.y] = False
    kit.perform(world, "move", 1, 0)
    assert lost(target) == pytest.approx(whole * (1 + share), abs=1)


def test_heavy_enemies_stand_firm(kit):
    world = field(kit, "steel_warhammer")
    ogre = foe(kit, world, key="ogre")
    start = ogre.position.point
    kit.rules.habits.strike(world, world.player, ogre, [])
    assert ogre.position.point == start and "slowed" in ogre.status.buffs


def test_only_the_stronger_weapon_brings_its_habit(kit):
    world = field(kit, "elven_sword", hand2="rusty_dagger")
    mods = kit.rules.modifiers.of(world.player)
    assert mods.has("riposte") and not mods.has("stab")
    world.player.is_echo = True
    assert not kit.rules.modifiers.of(world.player).has("riposte")


def test_abilities_have_no_habits(kit):
    world = field(kit, "elven_warhammer")
    target = foe(kit, world)
    start = target.position.point
    kit.rules.combat.player_attack(world, world.player, target, [])
    assert target.position.point == start


def test_monk_fists_follow_their_gloves(kit):
    plain = blow(kit, "", "monk", gloves="elven_wraps")
    world = field(kit, "", "monk", gloves="elven_wraps")
    foe(kit, world)
    kit.perform(world, "move", 1, 0)
    assert FIST_STEP not in world.player.status.buffs
    kit.perform(world, "move", 1, 0)
    assert FIST_STEP in world.player.status.buffs
    time = world.time
    kit.perform(world, "move", -1, 0)
    assert world.time == time and plain > 0

    slow = kit.rules.stats.derive(field(kit, "", "monk", gloves="elven_gauntlets").player)
    quick = kit.rules.stats.derive(field(kit, "", "monk").player)
    assert (slow.attack_time, quick.attack_time) == (110, 80)

    world = field(kit, "", "monk", gloves="elven_gloves")
    world.player.progression.stats["str"] = 60
    held, free = foe(kit, world), foe(kit, world, 0, 1)
    free.status.buffs.clear()
    for target in (held, free) * 150:
        kit.rules.habits.strike(world, world.player, target, [])
    assert lost(held) == pytest.approx(lost(free) * 1.4, rel=0.12)


def test_gauntlets_change_nothing_for_other_classes(kit):
    bare, worn = (
        kit.rules.stats.derive(field(kit, "steel_sword", gloves=g).player)
        for g in ("hardened_gloves", "steel_gauntlets")
    )
    assert (bare.phys_min, bare.attack_time) == (worn.phys_min, worn.attack_time)


def test_vaulting_frees_the_step_after_a_long_thrust(kit):
    world = field(kit, "steel_spear@awakened3.vaulting")
    foe(kit, world, 2)
    kit.perform(world, "move", 1, 0)
    assert VAULTING in world.player.status.buffs
