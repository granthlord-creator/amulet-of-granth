"""
Classes or Structs:
    None (pytest test functions for how a new status is shown).

Purpose:
    This module keeps status words such as FROZEN from coming back over the creatures.
    Each status throws particles instead, and a shock makes lightning crawl on the body.
    Damage numbers stay, without a second number beside them.

Description:
    The FeedbackRig plays real events through the real observers.
    Floating texts and particles are read from the effects layer.
    Every status in the game's tables is published once.
"""

from __future__ import annotations

import pytest
from feedback_rig import FeedbackRig

from aog.effects.status_looks import STATUS_LOOKS, STATUS_WORDS
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import BUFFS, MONSTER_BUFFS

QUIET = sorted((set(STATUS_LOOKS) | set(BUFFS) | set(MONSTER_BUFFS)) - set(STATUS_WORDS))


def orc_beside(rig):
    x, y = rig.world.player.position.point
    orc = rig.kit.place(rig.world, "orc", (x + 1, y))
    rig.session.sync(snap=True)
    return orc


@pytest.fixture(scope="module")
def scene(kit):
    rig = FeedbackRig(kit)
    return rig, orc_beside(rig)


@pytest.mark.parametrize("status", QUIET)
def test_no_status_floats_a_word(scene, status):
    rig, orc = scene
    rig.session.effects.clear()
    rig.bus.publish(StatusAppliedEvent(orc.eid, status, 3))
    assert not rig.session.effects.texts
    assert rig.session.effects.particles.active


def test_events_without_a_picture_keep_their_words(scene):
    rig, orc = scene
    for status, (words, _) in STATUS_WORDS.items():
        rig.session.effects.clear()
        rig.bus.publish(StatusAppliedEvent(orc.eid, status, 0))
        assert [text.text for text in rig.session.effects.texts] == [words]


def test_a_shock_crawls_over_the_body(scene):
    rig, orc = scene
    visual = rig.session.visuals.get(orc.eid)
    visual.shock = 0.0
    rig.bus.publish(StatusAppliedEvent(orc.eid, "shocked", 1))
    assert visual.shock > 0
    visual.rest(5.0)
    assert visual.shock == 0


def test_a_hit_shows_one_number(scene):
    rig, orc = scene
    rig.session.effects.clear()
    hero = rig.world.player.eid
    rig.bus.publish(AttackHitEvent(hero, orc.eid, 9, False, 4))
    rig.run(0.1)
    assert [text.text for text in rig.session.effects.texts] == ["9"]
