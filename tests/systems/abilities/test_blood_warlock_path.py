"""
Classes or Structs:
    None. This module holds test functions for the level choices of the Blood Warlock.

Purpose:
    These tests check every choice a Blood Warlock can make up to level 20.
    They look at curses, debt, shields, shared wounds and frightened enemies.
    The two starting abilities have their own tests.

Description:
    Each test puts a few tough enemies on an open field.
    Rules are called directly where a whole turn would only add noise.
    The enemies have so much health that nothing dies by accident.
"""

from __future__ import annotations

from aog.systems.crafts.blood_price import BloodPrice
from aog.systems.crafts.curse_rules import CurseRules


def warlock(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "blood_warlock"))
    player = world.player
    player.progression.talents.extend(talents)
    player.progression.stats["vit"] = 200
    player.health.hp = kit.rules.stats.max_hp(player)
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


def curse(kit, world, *monsters) -> None:
    power = kit.rules.stats.ability_damage(world.player, 1)
    for monster in monsters:
        CurseRules.lay(monster, power, 5, [])


def test_crimson_veil_costs_blood_that_is_owed(kit):
    world = warlock(kit, "crimson_veil")
    player, full = world.player, world.player.health.hp
    assert kit.perform(world, "ability", "crimson_veil") is not None
    paid = full - player.health.hp
    assert paid == player.craft.debt == round(full * 0.1)
    assert player.status.ward == full // 4


def test_vein_rip_needs_a_curse_and_pays_back(kit):
    world = warlock(kit, "vein_rip")
    player, orc = world.player, foe(kit, world, 4)
    assert kit.perform(world, "ability", "vein_rip", *orc.position.point) is None
    curse(kit, world, orc)
    player.health.hp -= 50
    player.craft.debt, player.craft.debt_turns = 6, 10
    before = player.health.hp
    use(kit, world, "vein_rip", orc.position.point)
    assert lost(orc) > 0
    assert 0 < player.health.hp - before == 6 - player.craft.debt


def test_paid_back_blood_never_goes_over_full_health(kit):
    world = warlock(kit, "vein_rip")
    player, orc = world.player, foe(kit, world, 4)
    curse(kit, world, orc)
    player.craft.debt = 6
    full = player.health.hp
    use(kit, world, "vein_rip", orc.position.point)
    assert player.health.hp == full and player.craft.debt == 6


def test_shared_curse_takes_a_neighbour_but_never_a_fourth(kit):
    world = warlock(kit, "shared_curse")
    group = [foe(kit, world, 3 + i) for i in range(4)]
    use(kit, world, "blood_curse", group[0].position.point)
    assert CurseRules.cursed(world) == group[:2]
    use(kit, world, "blood_curse", group[2].position.point)
    assert CurseRules.cursed(world) == group[:3]


def test_heavy_curse_bleeds_three_times_as_much_when_alone(kit):
    pain = {}
    for talents in ((), ("heavy_curse",)):
        for count in (1, 2):
            world = warlock(kit, *talents)
            group = [foe(kit, world, 3 + i) for i in range(count)]
            curse(kit, world, *group)
            kit.rules.afflictions.tick_dots(world, group[0], [])
            pain[bool(talents), count] = lost(group[0])
    assert pain[True, 1] == 3 * pain[False, 1]
    assert pain[True, 2] == pain[False, 2] == pain[False, 1]


def test_blood_terror_makes_the_cursed_run(kit):
    world = warlock(kit, "blood_terror")
    player = world.player
    near, calm = foe(kit, world, 1, energy=0), foe(kit, world, -4)
    curse(kit, world, near)
    use(kit, world, "blood_terror")
    assert "fear" in near.status.buffs and "fear" not in calm.status.buffs
    kit.perform(world, "wait")
    kit.perform(world, "wait")
    assert near.position.distance_to(player.position) > 1


def test_a_cornered_enemy_cowers(kit):
    world = warlock(kit, "blood_terror")
    player, orc = world.player, foe(kit, world, 1, energy=0)
    curse(kit, world, orc)
    x, y = orc.position.point
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx, dy) != (0, 0) and (x + dx, y + dy) != player.position.point:
                foe(kit, world, 1 + dx, dy) if world.blocker_at(x + dx, y + dy) is None else None
    use(kit, world, "blood_terror")
    before = player.health.hp
    kit.perform(world, "wait")
    assert player.health.hp >= before


def test_a_boss_ignores_blood_terror(kit):
    world = warlock(kit, "blood_terror")
    boss = foe(kit, world, 3)
    boss.monster.boss = True
    curse(kit, world, boss)
    assert kit.perform(world, "ability", "blood_terror") is None


def test_share_wounds_moves_half_of_a_blow(kit):
    world = warlock(kit, "share_wounds")
    player = world.player
    orc, far = foe(kit, world, 1), foe(kit, world, 5)
    assert kit.rules.abilities.unavailable(world, player, "share_wounds") is not None
    curse(kit, world, orc, far)
    use(kit, world, "share_wounds")
    orc.combat.base_attack = 60
    full = player.health.hp
    while player.health.hp == full:
        kit.rules.combat.monster_attack(world, orc, player, [])
    taken, passed = full - player.health.hp, lost(orc) + lost(far)
    assert passed > 0 and 0 <= taken - passed <= 1
    assert abs(lost(orc) - lost(far)) <= 1


def test_inheritance_moves_the_rest_of_a_curse(kit):
    for talents in ((), ("inheritance",)):
        world = warlock(kit, *talents)
        dying, near, far = foe(kit, world, 2), foe(kit, world, 4), foe(kit, world, -5)
        curse(kit, world, dying)
        dying.status.dots["blood_curse"][1] = 3
        kit.rules.combat._death.kill(world, dying, [])
        assert CurseRules.cursed(world) == ([near] if talents else [])
        assert "blood_curse" not in far.status.dots
    assert near.status.dots["blood_curse"][1] == 3


def test_blood_harvest_leaves_no_heir(kit):
    world = warlock(kit, "inheritance")
    dying, near = foe(kit, world, 2), foe(kit, world, 4)
    dying.health.hp = 1
    curse(kit, world, dying)
    use(kit, world, "blood_harvest")
    assert not dying.alive and not CurseRules.cursed(world) and not lost(near)


def test_harvest_counts_at_most_half_a_life_of_debt(kit):
    world = warlock(kit)
    player, abilities = world.player, kit.rules.abilities
    harvest = abilities.get("blood_harvest")
    most = kit.rules.stats.max_hp(player) // 2
    player.craft.debt = most
    facts = abilities.facts(world, player, harvest)
    player.craft.debt = most * 2
    assert abilities.facts(world, player, harvest) == facts


def test_blood_price_grows_with_the_debt(kit):
    world = warlock(kit, "blood_price")
    player, stats = world.player, kit.rules.stats
    max_hp = stats.max_hp(player)
    assert BloodPrice.pct(player, stats) == 0
    player.craft.debt = max_hp // 10
    assert 18 <= BloodPrice.pct(player, stats) <= 20
    player.craft.debt = max_hp
    assert BloodPrice.raised(player, stats, 100) == 150
