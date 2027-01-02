"""
Classes or Structs:
    None

Purpose:
    These tests check that what happens in a fight is also seen on the figures.
    Blows, abilities and deaths must start the right motion.
    With the setting switched off, everything must look and land as it did before.

Description:
    The FeedbackRig plays real turns with all observers attached.
    It reads the Performance of the figures instead of looking at pixels.
    The rules are never touched, which the comparison of two worlds proves.
"""

from __future__ import annotations

import pytest

from aog.effects.ability_motions import ABILITY_MOTIONS
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.rendering.puppets import Motion
from aog.timeline.world_fingerprint import WorldFingerprint
from tests.effects.feedback_rig import FeedbackRig


@pytest.fixture
def rig(kit):
    return FeedbackRig(kit)


def act_of(rig, eid):
    return rig.session.visuals.get(eid).act


def test_a_blow_swings_first_and_lands_a_moment_later(rig):
    foe, hero = rig.foe(-1, 0), rig.world.player.eid
    rig.bus.publish(AttackHitEvent(hero, foe.eid, 5, False, 0))
    assert act_of(rig, hero).motion is Motion.STRIKE and act_of(rig, hero).facing == -1
    assert not rig.session.effects.texts
    rig.run(0.1)
    assert rig.session.effects.texts and act_of(rig, foe.eid).motion is Motion.HURT
    assert act_of(rig, foe.eid).facing == 1


def test_a_miss_is_a_swing_too(rig):
    foe = rig.foe(1, 0)
    rig.bus.publish(AttackMissedEvent(foe.eid, rig.world.player.eid))
    assert act_of(rig, foe.eid).motion is Motion.STRIKE and act_of(rig, foe.eid).facing == -1


def test_switched_off_nothing_waits_and_nobody_swings(rig):
    foe, hero = rig.foe(1, 0), rig.world.player.eid
    rig.session.settings.moving_figures = False
    rig.run(0.05)
    rig.bus.publish(AttackHitEvent(hero, foe.eid, 5, False, 0))
    assert rig.session.effects.texts and act_of(rig, hero).motion is Motion.STAND
    rig.bus.publish(EntityDiedEvent(foe.eid))
    assert rig.stage.fallen[0].act is None


def test_the_dead_fall_over_before_they_fade(rig):
    foe = rig.foe(1, 0, "goblin")
    rig.bus.publish(EntityDiedEvent(foe.eid))
    figure = rig.stage.fallen[0]
    rig.run(0.2)
    assert figure.act.motion is Motion.FALL and not figure.done
    rig.run(1.0)
    assert not rig.stage.fallen


def test_a_fallen_hero_stays_in_sight(rig):
    hero = rig.world.player
    hero.alive = False
    rig.session.sync()
    rig.bus.publish(EntityDiedEvent(hero.eid))
    assert rig.session.visuals.hero_falling(rig.world)
    rig.run(1.0)
    assert not rig.session.visuals.hero_falling(rig.world)
    assert act_of(rig, hero.eid).motion is Motion.FALL
    hero.alive = True
    rig.session.sync()
    assert act_of(rig, hero.eid).motion is Motion.STAND


def test_cleave_spins_and_its_blows_dont_replace_that(rig):
    rig.foe(1, 0)
    rig.foe(-1, 0)
    rig.world.player.equipment.slots.pop("hand2")
    assert rig.act("ability", "cleave")
    assert act_of(rig, rig.world.player.eid).motion is Motion.SPIN


@pytest.fixture
def warlord(kit, monkeypatch):
    """A hero who knows every ability."""
    abilities = kit.rules.abilities
    monkeypatch.setattr(abilities, "for_player", lambda player: abilities.keys)
    return FeedbackRig(kit)


def test_the_thrown_weapon_itself_flies_and_lands(warlord):
    rig = warlord
    foe, hero = rig.foe(3, 0), rig.world.player
    hero.equipment.slots["hand1"] = "rusty_sword"
    hero.equipment.spare = {"hand1": "rusty_greataxe"}
    assert rig.act("ability", "weapon_throw", *foe.position.point)
    flight = next(iter(rig.stage.flights.values()))
    assert flight.item == "rusty_sword" and rig.stage.airborne == {flight.spot}
    assert rig.world.floor_items[flight.spot] == "rusty_sword"
    rig.run(1.0)
    assert not rig.stage.airborne


def test_all_moves_belong_to_abilities_that_exist(kit):
    assert all(kit.rules.abilities.get(key) is not None for key in ABILITY_MOTIONS)


def test_the_picture_never_changes_the_rules(kit):
    worlds = []
    for lively in (True, False):
        rig = FeedbackRig(kit)
        rig.session.settings.moving_figures = lively
        rig.foe(1, 0)
        for _ in range(8):
            rig.act("move", 1, 0)
            rig.run(0.1)
        worlds.append(WorldFingerprint.of(rig.world))
    assert worlds[0] == worlds[1]
