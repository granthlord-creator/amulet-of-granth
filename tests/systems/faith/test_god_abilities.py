"""
Classes or Structs:
    None

Purpose:
    This module tests Duel and Silence, the first gifts of Hroth and Sister Hush.
    A duel must keep everybody else out in both directions, and end on time.
    Silence must stop voices and spells without stopping arrows or blows.

Description:
    Heroes with enough Favour stand on an open field from the GameKit.
    Monsters are placed on exact tiles, already aware of the hero.
    Abilities are used through real command records.
"""

from __future__ import annotations

import pytest

from aog.components.faith_component import NOBODY
from aog.content.constants import SLEEPING
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.monster_called_event import MonsterCalledEvent
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.noise_system import NoiseSystem
from aog.ui.closed_place import ClosedPlace
from tests.systems.faith.test_faith import field, slay, victim


def ring_of_orcs(kit):
    world = field(kit, "hroth", 30)
    orcs = [victim(kit, world, *place) for place in ((1, 0), (-1, 0), (0, 1))]
    for orc in orcs:
        orc.health.hp = 500
    world.hero.health.hp = 10_000
    return world, orcs


def test_only_the_opponent_fights(kit):
    world, (rival, *others) = ring_of_orcs(kit)
    assert kit.perform(world, "ability", "duel", *rival.position.point) is not None
    assert [DuelRules.watches(world, orc) for orc in (rival, *others)] == [False, True, True]
    attackers = set()
    while "duel" in world.hero.status.buffs:
        events = kit.perform(world, "wait")
        if "duel" in world.hero.status.buffs:
            blows = [e for e in events if isinstance(e, (AttackHitEvent, AttackMissedEvent))]
            attackers |= {e.attacker for e in blows}
    assert attackers == {rival.eid}
    assert world.hero.faith.duel == NOBODY


def test_the_audience_cannot_be_hit(kit):
    world, (rival, other, _) = ring_of_orcs(kit)
    kit.perform(world, "ability", "duel", *rival.position.point)
    assert kit.perform(world, "move", -1, 0) is None
    assert kit.rules.combat.spell_hit(world, world.hero, other, 50, []) == 0
    assert other.health.hp == 500
    assert kit.rules.combat.spell_hit(world, world.hero, rival, 50, []) > 0


def test_a_duel_ends_with_its_opponent(kit):
    world, (rival, other, _) = ring_of_orcs(kit)
    kit.perform(world, "ability", "duel", *rival.position.point)
    slay(kit, world, rival)
    kit.perform(world, "wait")
    assert "duel" not in world.hero.status.buffs and not DuelRules.watches(world, other)


def test_a_boss_never_stands_aside(kit):
    world, (rival, *_) = ring_of_orcs(kit)
    boss = victim(kit, world, 3, 3, kind="grumhold")
    boss.monster.boss = True
    assert kit.perform(world, "ability", "duel", *rival.position.point) is None
    assert kit.perform(world, "ability", "duel", *boss.position.point) is not None


def silent_field(kit, klass: str = "warrior"):
    world = field(kit, "hush", 30, klass)
    x, y = world.player.position.point
    assert kit.perform(world, "ability", "silence", x + 5, y) is not None
    return world


def test_silence_stops_calls_but_not_outside(kit):
    for dx, calls in ((5, False), (8, True)):
        world = silent_field(kit)
        victim(kit, world, dx, kind="dog").health.hp = 50
        victim(kit, world, dx, 1, aware=False).monster.pastime.kind = SLEEPING
        world.hero.status.buffs["hidden"] = 9
        dog = world.monsters()[0]
        events = []
        for _ in range(3):
            kit.rules.time._ai.act(world, dog, events)
            world.time += 100
            dog.position.move_to(world.player.position.x + dx, world.player.position.y)
        assert any(isinstance(e, MonsterCalledEvent) for e in events) is calls


@pytest.mark.parametrize(("kind", "shoots"), [("pyromancer", False), ("goblin_archer", True)])
def test_silence_stops_spells_but_not_arrows(kit, kind, shoots):
    world = silent_field(kit)
    caster = victim(kit, world, 5, kind=kind)
    tries = [kit.rules.spells.try_cast(world, caster, []) for _ in range(40)]
    assert any(tries) is shoots


def test_the_hero_cannot_cast_in_silence(kit):
    world = silent_field(kit, "elementalist")
    x, y = world.player.position.point
    world.hero.spellbook.known.append("firebolt")
    world.hero.spellbook.memorized.append("firebolt")
    target = victim(kit, world, 3, 3).position.point
    here = kit.rules.spells.unavailable(world, world.hero, "firebolt", target)
    world.player.position.move_to(x + 5, y)
    assert here != "Not in the Silence"
    muted = kit.rules.spells.unavailable(world, world.hero, "firebolt", target)
    assert muted == "Not in the Silence"


def test_noise_in_silence_wakes_nobody_and_silence_runs_out(kit):
    world = silent_field(kit)
    sleeper = victim(kit, world, 6, aware=False)
    sleeper.monster.pastime.kind = SLEEPING
    x, y = world.player.position.point
    NoiseSystem.ring(world, (x + 5, y), [])
    assert not sleeper.awareness.aware
    for _ in range(5):
        kit.perform(world, "wait")
    assert not world.zones
    sleeper.awareness.forget()
    sleeper.monster.pastime.kind = SLEEPING
    NoiseSystem.ring(world, (x + 5, y), [])
    assert sleeper.awareness.aware


def test_a_gift_keeps_its_place_after_the_closed_slots(kit):
    world = field(kit, "hroth", 30)
    bar = ClosedPlace.bar(kit.rules, world.hero)
    assert bar[-1] == "duel" and len(set(bar)) == len(bar)
