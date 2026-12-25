"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the timing of the EffectStage.
    Parts must start when they should, end on their own and follow their creatures.
    The list of stains must never grow without limit.

Description:
    The stage runs here with the real EffectBook and an empty VisualTracker.
    Time passes in fixed steps, so the results never depend on the machine.
    No display is needed, because nothing is drawn.
"""

from __future__ import annotations

import pytest

from aog.effects.vfx import Anchor, EffectBook, EffectStage
from aog.effects.vfx.constants import STAIN_LIMIT, VICTIM
from aog.rendering.entity_visual import EntityVisual
from aog.rendering.visual_tracker import VisualTracker

RED = (200, 30, 30)


@pytest.fixture
def stage() -> EffectStage:
    return EffectStage(EffectBook.shared(), VisualTracker())


def test_every_effect_ends(stage):
    for key in stage.book.keys:
        spot = Anchor(100, 100)
        stage.play(key, spot, spot)
        stage.strike(key, spot, {})
    for _ in range(200):
        stage.update(0.05)
    assert not stage.tracks and not stage.links


def test_later_victims_of_a_chain_start_later(stage):
    for order in range(3):
        stage.strike("chain_lightning", Anchor(order * 32, 0), {}, order)
    clocks = [t.clock for t in stage.tracks if t.track.anchor == VICTIM]
    assert clocks == sorted(clocks, reverse=True) and len(set(clocks)) == 3


def test_parts_follow_their_creature(stage):
    stage._visuals.visuals[7] = EntityVisual(2.0, 3.0)
    stage.play("aegis", Anchor(0, 0, 7))
    stage.update(0.01)
    assert {(t.anchor.x, t.anchor.y) for t in stage.tracks} == {(80.0, 112.0)}


def test_waiting_actions_run_once_and_stop_with_the_show(stage):
    done: list[str] = []
    stage.later(0.1, lambda: done.append("late"))
    stage.later(0, lambda: done.append("now"))
    assert done == ["now"]
    stage.update(0.2)
    stage.update(0.2)
    assert done == ["now", "late"]
    stage.later(0.1, lambda: done.append("never"))
    stage.stop()
    stage.update(0.2)
    assert "never" not in done


def test_the_floor_forgets_old_blood(stage):
    for i in range(STAIN_LIMIT + 20):
        stage.bleed("gore_death_0", Anchor(i, 0), RED, i, False)
        for _ in range(20):
            stage.update(0.1)
    assert len(stage.stains) == STAIN_LIMIT
    assert stage.stains[-1].owner == STAIN_LIMIT + 19


def test_late_blood_belongs_to_the_turn_of_the_blow(stage):
    stage.turn = 4
    stage.later(0.1, lambda: stage.bleed("gore_death_0", Anchor(0, 0), RED, 1, False))
    stage.turn = 5
    for _ in range(20):
        stage.update(0.1)
    assert stage.turn == 5 and {stain.turn for stain in stage.stains} == {4}
    stage.wash()
    assert stage.stains
    stage.turn = 3
    stage.wash()
    assert not stage.stains


def test_unknown_effects_are_ignored(stage):
    assert not stage.play("nothing", Anchor(0, 0))
    stage.strike("nothing", Anchor(0, 0), {})
    stage.fly(1, "nothing", (0, 0), (9, 9), 1)
    assert not stage.tracks and not stage.flights
