"""
Classes or Structs:
    None. This module contains tests for the Berserker from level 1 to level 20.

Purpose:
    These tests pin down Fury with its cap and everything the class learns on the way.
    Healing must not calm Old Wounds at once, and no kill may keep a Rampage going forever.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts a Berserker with the wanted talents into an open field.
    Enemies get plenty of health, unless the test needs them to die.
    The hero gets even more health where only the share that is missing matters.
"""

from __future__ import annotations

import pytest

from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.crafts.fury import FuryRules


def berserker(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "berserker"))
    world.player.progression.talents.extend(talents)
    world.player.progression.stats["vit"] = 200
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", hp: int = 5000):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.awareness.notice((x, y))
    monster.energy.energy = -100000
    return monster


def wound(kit, world, left: int) -> None:
    """Leave the hero with this percentage of health."""
    world.player.health.hp = kit.rules.stats.max_hp(world.player) * left // 100


def fury(kit, world) -> int:
    return FuryRules.pct(world, world.player, kit.rules.stats.derive(world.player))


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def test_fury_doubles_in_a_rampage_and_has_a_cap(kit):
    world = berserker(kit)
    assert fury(kit, world) == 0
    wound(kit, world, 50)
    assert fury(kit, world) == 50
    world.player.status.buffs["rampage"] = 5
    assert fury(kit, world) == 100
    world.player.health.hp = 1
    assert fury(kit, world) == 180


def test_rampage_recharges_only_after_it_ends(kit):
    world = berserker(kit)
    kit.perform(world, "ability", "rampage")
    full = world.cooldowns["rampage"]
    while "rampage" in world.player.status.buffs:
        assert world.cooldowns["rampage"] == full
        kit.perform(world, "wait")
    kit.perform(world, "wait")
    assert world.cooldowns["rampage"] in (full - 1, full - 2)


def test_leap_goes_over_enemies_and_hits_around_the_landing(kit):
    world = berserker(kit, "leap")
    player = world.player
    x, y = player.position.point
    front, back, far = foe(kit, world, 1), foe(kit, world, 4), foe(kit, world, 6)
    assert kit.perform(world, "ability", "leap", x + 4, y) is None  # taken
    assert kit.perform(world, "ability", "leap", x + 5, y) is None  # too far
    player.status.buffs["rooted"] = 2
    assert kit.perform(world, "ability", "leap", x + 3, y) is None
    del player.status.buffs["rooted"]
    assert kit.perform(world, "ability", "leap", x + 3, y) is not None
    assert player.position.point == (x + 3, y)
    assert lost(back) and not lost(front) and not lost(far)


def test_leap_does_not_pass_walls(kit):
    world = berserker(kit, "leap")
    x, y = world.player.position.point
    world.game_map.transparent[x + 1, y] = world.game_map.walkable[x + 1, y] = False
    world.visible[x + 3, y] = True
    look = kit.rules.abilities.preview(world, world.player, "leap", (x + 3, y))
    assert look.reason == "A wall is in the way"


def test_leap_aims_at_the_biggest_group(kit):
    world = berserker(kit, "leap")
    foe(kit, world, -2)
    group = [foe(kit, world, 3, dy) for dy in (-1, 0, 1)]
    tile = kit.rules.abilities.auto_tile(world, world.player, "leap")
    assert kit.perform(world, "ability", "leap", *tile) is not None
    assert all(lost(m) for m in group)


def test_skullsplitter_ignores_defense(kit):
    world = berserker(kit, "skullsplitter")
    target = foe(kit, world, 1)
    target.combat.base_defense = 1000
    stats = kit.rules.stats.derive(world.player)
    assert kit.perform(world, "ability", "skullsplitter", *target.position.point) is not None
    assert lost(target) >= int(stats.phys_min * 1.75)


def test_red_mist_stops_at_fifteen_turns(kit):
    world = berserker(kit, "red_mist")
    player = world.player
    kit.rules.combat.feed_rampage(player)
    assert "rampage" not in player.status.buffs
    player.status.buffs["rampage"] = 10
    for _ in range(9):
        kit.rules.combat.feed_rampage(player)
    assert player.status.buffs["rampage"] == 15 and player.status.buffs["free_move"] == 1
    while "rampage" in player.status.buffs:
        kit.perform(world, "wait")
    assert player.craft.mist == 0


def test_come_and_die_breaks_armour_while_the_call_lasts(kit):
    for talents in ((), ("come_and_die",)):
        world = berserker(kit, *talents)
        target = foe(kit, world, 3)
        armour = kit.rules.stats.defense(target)
        kit.perform(world, "ability", "blood_call")
        assert kit.rules.stats.defense(target) == (armour // 2 if talents else armour)
        while "goaded" in target.status.buffs:
            kit.perform(world, "wait")
        assert kit.rules.stats.defense(target) == armour


def test_rend_keeps_the_fury_of_the_blow(kit):
    world = berserker(kit, "rend")
    player = world.player
    calm, angry = foe(kit, world, 1), foe(kit, world, -1)
    ability = kit.rules.abilities.get("rend")
    ability.activate(world, player, [], calm.position.point)
    wound(kit, world, 20)
    ability.activate(world, player, [], angry.position.point)
    wound(kit, world, 100)
    weak, strong = calm.status.dots["rend"][0], angry.status.dots["rend"][0]
    assert strong == pytest.approx(weak * 1.8, abs=1)
    before = lost(angry)
    for _ in range(8):
        kit.perform(world, "wait")
    assert lost(angry) - before == 6 * strong and "rend" not in angry.status.dots


def test_a_kill_by_rend_feeds_the_rampage(kit):
    world = berserker(kit)
    target = foe(kit, world, 1, hp=1)
    world.player.status.buffs["rampage"] = 5
    AfflictionSystem.apply_dot(target, "rend", 5, 3, [])
    kit.perform(world, "wait")
    assert not target.alive and "free_move" in world.player.status.buffs


def test_shrug_off_frees_and_protects(kit):
    world = berserker(kit, "shrug_off")
    player, status = world.player, world.player.status
    status.buffs |= {"sloth": 9, "rooted": 3}
    status.poison, status.poison_turns = 3, 5
    status.dots |= {"venom": [2, 4], "burn": [1, 9]}
    assert kit.perform(world, "ability", "shrug_off") is not None
    kit.perform(world, "use", kit.put(world, "potion_poison"))
    afflictions = AfflictionSystem(None, kit.rules.stats)
    afflictions.apply_condition(player, "frozen", 3, [])
    AfflictionSystem.apply_dot(player, "venom", 3, 3, [])
    assert not {"sloth", "rooted"} & set(status.buffs) and not status.poison_turns
    assert set(status.dots) == {"burn"}
    while "shrug_off" in status.buffs:
        kit.perform(world, "wait")
    afflictions.apply_condition(player, "slowed", 3, [])
    assert "sloth" in status.buffs


def test_old_wounds_keep_burning_after_healing(kit):
    for talents, expected in (((), 0), (("old_wounds",), 60)):
        world = berserker(kit, *talents)
        kit.perform(world, "wait")
        wound(kit, world, 40)
        kit.perform(world, "wait")
        wound(kit, world, 100)
        assert fury(kit, world) == pytest.approx(expected, abs=1)
        for _ in range(11):
            kit.perform(world, "wait")
        assert fury(kit, world) == 0


def test_grudge_needs_exactly_one_enemy(kit):
    world = berserker(kit, "grudge")
    wound(kit, world, 50)
    assert fury(kit, world) == 50
    foe(kit, world, 1)
    foe(kit, world, 3)
    assert fury(kit, world) == 75
    foe(kit, world, -1)
    assert fury(kit, world) == 50
