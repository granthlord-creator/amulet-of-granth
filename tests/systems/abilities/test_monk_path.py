"""
Classes or Structs:
    None. This module contains tests for the Monk from level 1 to level 20.

Purpose:
    These tests pin down how a Monk turns enemies into weapons against each other.
    They also cover the answers to a single heavy enemy: many hits, ruined armour and a streak.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts a Monk with the wanted talents into an open field.
    Enemies get plenty of health and no energy, unless the test needs them to act.
    Attacks on the hero are resolved directly, so no dice decide whether they come at all.
"""

from __future__ import annotations

import pytest

from aog.systems.crafts.foe_strength import FoeStrength
from aog.systems.crafts.pressure_rules import PressureRules
from aog.systems.crafts.tiger_style import TigerStyle


def monk(kit, *talents: str, seed: int = 7):
    world = kit.open_field(kit.world(seed, "monk"))
    world.player.progression.talents.extend(talents)
    world.player.progression.stats["vit"] = 200
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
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


def swing(kit, world, monster) -> None:
    kit.rules.combat.monster_attack(world, monster, world.player, [])


def use(kit, world, key: str, tile=None) -> None:
    kit.rules.abilities.get(key).activate(world, world.player, [], tile)


def test_empty_step_swaps_places_with_anyone_in_range(kit):
    world = monk(kit, "empty_step")
    x, y = world.player.position.point
    troll = foe(kit, world, 3, kind="troll")
    foe(kit, world, 0, 4)
    assert kit.perform(world, "ability", "empty_step", x, y + 4) is None
    assert kit.perform(world, "ability", "empty_step", x + 3, y) is not None
    assert world.player.position.point == (x + 3, y)
    assert troll.position.point == (x, y)
    assert world.player.craft.stand_in == -1  # the turn is over


def test_the_next_attack_hits_whoever_took_your_place(kit):
    world = monk(kit, "empty_step")
    archer, orc = foe(kit, world, 2, kind="goblin_archer"), foe(kit, world, 3)
    full = world.player.health.hp
    use(kit, world, "empty_step", archer.position.point)
    swing(kit, world, orc)
    assert lost(archer) > 0 and not lost(orc) and world.player.health.hp == full
    assert world.player.craft.stand_in == -1  # only once
    use(kit, world, "empty_step", archer.position.point)
    before = lost(archer)
    assert kit.rules.combat.flow.turn_arrow(world, orc, world.player, 20, [])
    assert lost(archer) > before
    use(kit, world, "empty_step", orc.position.point)
    swing(kit, world, orc)
    assert lost(orc) > 0  # it even hits itself


def test_a_boss_that_took_your_place_only_misses(kit):
    world = monk(kit, "empty_step")
    king = foe(kit, world, 1, kind="grumhold")
    full = world.player.health.hp
    use(kit, world, "empty_step", king.position.point)
    swing(kit, world, king)
    assert not lost(king) and world.player.health.hp == full


def test_hundred_palms_hits_four_times_but_extras_count_once(kit, monkeypatch):
    world = monk(kit, "hundred_palms")
    orc = foe(kit, world, 1)
    calls = []
    strike = type(kit.rules.combat)._strike

    def spy(self, *args):
        calls.append((args[4], args[6]))
        strike(self, *args)

    monkeypatch.setattr(type(kit.rules.combat), "_strike", spy)
    assert kit.perform(world, "ability", "hundred_palms", *orc.position.point) is not None
    assert calls == [(0.6, False), (0.6, True), (0.6, True), (0.6, True)]
    assert lost(orc) >= 4


@pytest.mark.parametrize("talents, hurt", [((), False), (("rolling_stone",), True)])
def test_rolling_stone_knocks_down_everyone_in_the_path(kit, talents, hurt):
    world = monk(kit, *talents)
    x, y = world.player.position.point
    thrown, one, two = (foe(kit, world, dx) for dx in (1, 2, 3))
    aside, energy = foe(kit, world, 2, 2), one.energy.energy
    look = kit.rules.abilities.preview(world, world.player, "throw", (x + 4, y))
    assert (one.position.point in look.area) == hurt
    use(kit, world, "throw", (x + 4, y))
    assert thrown.position.point == (x + 4, y) and lost(thrown)
    assert bool(lost(one)) == bool(lost(two)) == hurt
    assert (one.energy.energy < energy) == hurt and not lost(aside)


@pytest.mark.parametrize("talents, turned", [((), 1), (("still_water",), 2)])
def test_still_water_turns_back_two_attacks_a_turn(kit, talents, turned):
    world = monk(kit, *talents)
    orc, other = foe(kit, world, 1), foe(kit, world, -1)
    use(kit, world, "flowing_water")
    flow, results = kit.rules.combat.flow, []
    for _ in range(3):
        results.append(flow.turn_blow(world, orc, world.player, []))
    assert results.count(True) == turned and results[0]
    world.ticks += 1
    assert flow.turn_blow(world, orc, world.player, [])
    assert lost(other)


def test_a_pressured_enemy_fights_its_nearest_ally(kit):
    world = monk(kit, "pressure_point")
    turned, ally = foe(kit, world, 1), foe(kit, world, 4)
    full = world.player.health.hp
    use(kit, world, "pressure_point", turned.position.point)
    assert PressureRules.ally(world, turned) is ally
    turned.energy.energy = 0
    for _ in range(4):
        kit.perform(world, "wait")
    assert "pressured" not in turned.status.buffs
    assert turned.position.distance_to(ally.position) == 1
    assert world.player.health.hp == full
    turned.status.buffs["pressured"] = 3
    turned.energy.energy = 0
    kit.perform(world, "wait")
    kit.perform(world, "wait")
    assert lost(ally) and not lost(turned)


def test_bosses_and_loners_only_hit_half_as_hard(kit):
    world = monk(kit, "pressure_point")
    king = foe(kit, world, 1, kind="grumhold")
    orc = foe(kit, world, -1)
    for monster in (king, orc):
        use(kit, world, "pressure_point", monster.position.point)
        assert FoeStrength.soften(monster, 40) == 20
    assert PressureRules.ally(world, king) is None
    assert PressureRules.ally(world, orc) is king
    king.alive = False
    assert PressureRules.ally(world, orc) is None


def test_stone_breaker_ruins_armour_and_arms(kit):
    world = monk(kit, "stone_breaker")
    king = foe(kit, world, 1, kind="grumhold")
    defense = kit.rules.stats.defense(king)
    use(kit, world, "stone_breaker", king.position.point)
    assert lost(king)
    assert kit.rules.stats.defense(king) == defense // 2
    assert FoeStrength.soften(king, 40) == 30
    assert king.status.buffs["sundered"] == king.status.buffs["numbed"] == 5
    before = world.player.health.hp
    kit.rules.afflictions.harm(world, king, world.player, 40, [])
    assert before - world.player.health.hp <= 30


def test_a_dodge_gives_one_free_hit_a_turn(kit, monkeypatch):
    world = monk(kit, "crane_style")
    orc = foe(kit, world, 1)
    avoid = "aog.systems.traits.incoming_hit_rules.IncomingHitRules.avoid"
    monkeypatch.setattr(avoid, staticmethod(lambda *_: "You dodge."))
    swing(kit, world, orc)
    assert "crane_step" in world.player.status.buffs
    now = world.time
    kit.perform(world, "move", 1, 0)
    assert world.time == now and lost(orc)
    swing(kit, world, orc)
    assert "crane_step" not in world.player.status.buffs  # only once a turn
    kit.perform(world, "wait")
    kit.perform(world, "wait")
    swing(kit, world, orc)
    kit.perform(world, "wait")
    assert "crane_step" in world.player.status.buffs  # it waits until it is used
    now, start = world.time, world.player.position.point
    kit.perform(world, "move", -1, 0)
    assert world.time == now and world.player.position.point != start


def test_tiger_style_grows_on_one_enemy_and_forgets(kit):
    world = monk(kit, "tiger_style")
    orc, other = foe(kit, world, 1), foe(kit, world, -1)
    player, mods = world.player, kit.rules.modifiers.of(world.player)
    seen = []
    for _ in range(7):
        seen.append(TigerStyle.factor(world, player, orc, mods))
        kit.perform(world, "move", 1, 0)
    assert seen == pytest.approx([1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.5])
    assert TigerStyle.factor(world, player, other, mods) == 1
    kit.perform(world, "move", -1, 0)
    assert TigerStyle.pct(world, player, mods) == 10
    world.ticks += 3
    assert TigerStyle.pct(world, player, mods) == 0
