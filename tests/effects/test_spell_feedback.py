"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the pictures of the spells.
    Every spell a hero can learn must have a drawing that starts when it is cast.
    Numbers must wait for the missile, and hidden magic must stay hidden.

Description:
    FeedbackRig plays real commands, so the events come from the real rules.
    The tests look at the EffectStage and never at pixels.
    Spells that only monsters use are checked by their drawings alone.
"""

from __future__ import annotations

import pytest

from aog.effects.vfx.constants import VICTIM
from aog.effects.vfx.effect_book import EffectBook
from aog.effects.vfx.effect_link import BOLT
from aog.events.spell_released_event import SpellReleasedEvent
from effects.feedback_rig import FeedbackRig


def test_every_spell_has_a_drawing(kit):
    book = EffectBook.shared()
    assert [key for key in kit.content.spells if book.get(key) is None] == []


@pytest.mark.parametrize("spell", ["tremor", "frost_nova", "inferno", "hemorrhage", "stone_ward"])
def test_instant_spells_play_when_released(kit, spell):
    rig = FeedbackRig(kit)
    rig.foe(2, 0)
    aim = 0 if kit.content.spells[spell].is_self_cast else 2
    rig.cast(spell, aim)
    assert spell in rig.shown()
    assert rig.session.effects.flashes


def test_a_nova_marks_each_of_its_victims(kit):
    rig = FeedbackRig(kit)
    foes = {rig.foe(1, 1).eid, rig.foe(-1, 0).eid}
    rig.cast("frost_nova")
    marked = {t.anchor.eid for t in rig.stage.tracks if t.track.anchor == VICTIM}
    assert foes <= marked


def test_chain_lightning_jumps_from_foe_to_foe(kit):
    rig = FeedbackRig(kit)
    first, second = rig.foe(2, 0), rig.foe(4, 0)
    rig.cast("chain_lightning", 2)
    ways = {(p.source.eid, p.goal.eid) for p in rig.stage.links if p.link.kind == BOLT}
    assert (rig.world.player.eid, first.eid) in ways
    assert (first.eid, second.eid) in ways


def test_numbers_wait_for_the_missile(kit):
    rig = FeedbackRig(kit)
    rig.foe(4, 0)
    rig.cast("firebolt", 4)
    texts = rig.session.effects.texts
    assert rig.stage.flights and not texts
    rig.run(0.5)
    assert texts or rig.session.effects.texts
    assert not rig.stage.flights


def test_wind_step_blows_at_both_ends(kit):
    rig = FeedbackRig(kit)
    start = rig.world.player.position.point
    rig.cast("wind_step", 3)
    spots = {t.anchor.tile for t in rig.stage.tracks if t.track.key == "wind_step"}
    assert spots == {start, (start[0] + 3, start[1])}


def test_unseen_magic_stays_unseen(kit):
    rig = FeedbackRig(kit)
    foe = rig.foe(3, 0)
    rig.world.visible[:] = False
    x, y = foe.position.point
    rig.bus.publish(SpellReleasedEvent(foe.eid, "cyclone", (x, y), ((x, y),)))
    assert not rig.stage.tracks and not rig.session.effects.flashes
