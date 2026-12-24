"""
Classes or Structs:
    None

Purpose:
    This module tests how backstabs and critical hits combine.
    A crit used to double a tripled blow, so a lucky rogue killed the first floor in one hit each.
    Ordinary crits must stay as strong as before.

Description:
    The same seeded blow is struck twice, once with no crit chance and once with a certain crit.
    Derived stats are replaced on the StatsSystem so only the crit differs between the two.
    Swings go through CombatSystem and arrows through a RangedHitResolver built on the same rules.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from aog.ecs.projectile import Projectile
from aog.systems.ranged.ammo_effects import AmmoEffects
from aog.systems.ranged.ranged_hit_resolver import RangedHitResolver


def blow(kit, monkeypatch, crit: int, aware: bool, arrow: bool) -> int:
    world = kit.world(5, "rogue", "orc")
    kit.clear_monsters(world)
    target = kit.spawn(world, "goblin")
    target.health.hp = 1000
    if aware:
        target.awareness.notice(world.player.position.point)
    stats = replace(kit.rules.stats.derive(world.player), crit=crit, phys_min=20, elemental=0)
    monkeypatch.setattr(kit.rules.stats, "derive", lambda player: stats)
    if arrow:
        combat, death = kit.rules.combat, kit.rules.combat._death
        effects = AmmoEffects(combat, kit.rules.afflictions)
        resolver = RangedHitResolver(kit.content, combat, kit.rules.stats, death, effects)
        point = target.position.point
        shot = Projectile(1, world.player.eid, "arrow", point, (point,), 1, power=20)
        resolver.strike(world, shot, target, [])
    else:
        kit.rules.combat.player_attack(world, world.player, target, [])
    monkeypatch.undo()
    return 1000 - target.health.hp


@pytest.mark.parametrize("arrow", [False, True])
def test_a_crit_adds_a_quarter_to_a_backstab(kit, monkeypatch, arrow):
    plain = blow(kit, monkeypatch, 0, aware=False, arrow=arrow)
    assert blow(kit, monkeypatch, 100, aware=False, arrow=arrow) == plain * 125 // 100


@pytest.mark.parametrize("arrow", [False, True])
def test_other_crits_keep_their_full_strength(kit, monkeypatch, arrow):
    plain = blow(kit, monkeypatch, 0, aware=True, arrow=arrow)
    assert blow(kit, monkeypatch, 100, aware=True, arrow=arrow) == plain * 250 // 100
