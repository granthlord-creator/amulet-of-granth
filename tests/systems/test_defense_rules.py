"""
Classes or Structs:
    None

Purpose:
    This module tests the shared Defense formula and how it protects heroes and monsters.
    Armour must soften every physical hit without ever cancelling one.
    Arrows must meet Defense and shields, which they ignored before.

Description:
    The formula is checked with the numbers written in the item design document.
    Real blows are compared by striking the same hero with different armour.
    Arrows go through SpellHarm, the same way a Goblin Archer's shot does.
"""

from __future__ import annotations

import pytest

from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.traits.incoming_hit_rules import IncomingHitRules


@pytest.mark.parametrize(
    ("defense", "blocked"), [(0, 0), (10, 17), (25, 33), (50, 50), (100, 67), (150, 75), (900, 75)]
)
def test_formula_matches_the_design(defense, blocked):
    assert round(DefenseRules.blocked(defense)) == blocked


def test_defense_below_zero_hurts_more_and_hits_never_vanish():
    assert DefenseRules.hit(10, -9) > 10
    assert DefenseRules.hit(1, 900) == 1
    assert DefenseRules.summary(-9) == "15% more physical damage"
    assert DefenseRules.summary(50) == "50% less physical damage"


def test_elemental_blows_are_split_in_halves(kit):
    player = kit.world(1).player
    player.equipment.slots["armor"] = "iron_plate"
    stats = kit.rules.stats.derive(player)
    plain = IncomingHitRules.blow(100, "", stats)
    assert plain == DefenseRules.hit(100, stats.defense)
    assert IncomingHitRules.blow(100, "fire", stats) == round(50 + plain / 2)


def shoot(kit, shield: bool, armour: str) -> list[int]:
    """Health lost to each of many arrows of 20 power."""
    world = kit.open_field(kit.world(3, "warrior"))
    player = world.player
    player.equipment.slots.clear()
    player.equipment.slots["armor"] = armour
    if shield:
        player.equipment.slots["hand2"] = "rusty_buckler"
    archer = kit.place(world, "goblin_archer", (player.position.x + 3, player.position.y))
    combat = kit.rules.combat
    stats = kit.rules.stats
    afflictions = AfflictionSystem(combat._death, stats)
    harm = SpellHarm(combat, afflictions, stats, kit.rules.fov)
    here = player.position.point
    arrow = kit.content.spells["goblin_arrow"]
    ctx = SpellContext(world, archer, arrow, 100, [], archer.position.point, here)
    lost = []
    for _ in range(200):
        player.health.hp = 1000
        harm.damage(ctx, player, 20)
        lost.append(1000 - player.health.hp)
    return lost


def test_defense_softens_arrows(kit):
    assert set(shoot(kit, False, "iron_plate")) == {DefenseRules.hit(20, 15)}


def test_shields_stop_some_arrows(kit):
    lost = shoot(kit, True, "iron_plate")
    assert 0 in lost and max(lost) > 0
