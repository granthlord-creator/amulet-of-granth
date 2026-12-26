"""
Classes or Structs:
    None: Tests for archers and casters that are caught up close.

Purpose:
    These tests protect the reward for reaching an enemy that fights from afar.
    The first action must be free for the hero, every single time.
    Melee monsters must stay as dangerous as before.

Description:
    Monsters act through the real MonsterBrain on open ground.
    Dodging and blocking are left to chance, so blows are counted as swings.
    The runs are seeded and therefore always the same.
"""

from __future__ import annotations

import pytest

from aog.ai.behaviours.constants import MAX_RETREATS
from aog.ai.close_quarters import CloseQuarters
from aog.ai.monster_brain import MonsterBrain
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.monster_tolled_event import MonsterTolledEvent

RANGED = ("goblin_archer", "skeleton_archer", "bog_witch", "goblin_bomber", "goblin_shaman")
RANGED += ("bone_priest", "frost_shaman", "pyromancer", "storm_caller")


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7))
    world.player.health.hp = world.player.health.base_max_hp = 5000
    return world


def put(kit, world, kind, tired=True):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + 1, py))
    monster.awareness.notice((px, py))
    if tired:
        monster.monster.brain.retreats = MAX_RETREATS
    return monster


def swings(kit, world, monster):
    events, rules = [], kit.rules
    MonsterBrain(
        rules.combat, rules.spells, rules.zones, rules.monsters, rules.projectiles
    ).act(world, monster, events)
    blows = (AttackHitEvent, AttackMissedEvent)
    return [e for e in events if isinstance(e, blows)]


@pytest.mark.parametrize("kind", RANGED)
def test_it_loses_an_action_and_then_strikes_every_second_time(kit, field, kind):
    monster = put(kit, field, kind)
    assert [len(swings(kit, field, monster)) for _ in range(6)] == [0, 1, 0, 1, 0, 1]


def test_catching_it_again_costs_it_another_action(kit, field):
    archer = put(kit, field, "skeleton_archer", tired=False)
    for _ in range(MAX_RETREATS):
        assert not swings(kit, field, archer)
        before = archer.position.point
        assert not swings(kit, field, archer) and archer.position.point != before
        field.player.position.move_to(archer.position.x - 1, archer.position.y)
    assert not swings(kit, field, archer)
    assert len(swings(kit, field, archer)) == 1


def test_a_blow_up_close_has_half_its_strength(kit, field):
    archer = put(kit, field, "skeleton_archer")
    base = archer.combat.base_attack
    hits = [e for _ in range(80) for e in swings(kit, field, archer)]
    plain = [e.damage for e in hits if isinstance(e, AttackHitEvent) and not e.crit]
    assert plain and max(plain) <= (base + 2) // 2


def test_a_raised_bell_waits_when_the_priest_is_reached(kit, field):
    priest = put(kit, field, "bone_priest")
    priest.monster.brain.ringing = True
    rules, events = kit.rules, []
    brain = MonsterBrain(
        rules.combat, rules.spells, rules.zones, rules.monsters, rules.projectiles
    )
    brain.act(field, priest, events)
    assert not any(isinstance(e, MonsterTolledEvent) for e in events)
    brain.act(field, priest, events)
    assert any(isinstance(e, MonsterTolledEvent) for e in events)


@pytest.mark.parametrize("kind", ["goblin", "skeleton", "orc_chainman", "orc_drummer"])
def test_melee_monsters_are_not_clumsy(kit, field, kind):
    monster = put(kit, field, kind)
    assert not CloseQuarters.clumsy(field, monster)
    assert len(swings(kit, field, monster)) == 1
