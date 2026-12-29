"""
Classes or Structs:
    None

Purpose:
    This module tests the reminder to rewind after a heavy hit.
    It must come when a rewind would help, and stay away when none is possible.
    A reminder that shows too often would soon be ignored.

Description:
    A command that wounds the hero stands in for a monster, so every blow has an exact size.
    A real GameSession judges each turn, as it does during play.
    Blood magic is imitated by a wound that the hero caused.
"""

from __future__ import annotations

import random

import pytest

from aog.commands.wait_command import WaitCommand
from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.settings.game_settings import GameSettings
from aog.states.playing.game_session import GameSession
from aog.systems.wound_rules import WoundRules


class PainfulWait(WaitCommand):
    def __init__(self, amount: int, own: bool = False) -> None:
        super().__init__()
        self._amount, self._own = amount, own

    def _apply(self, world, rules, events):
        player = world.player
        player.health.hp -= self._amount
        WoundRules.note(world, player, self._amount, player if self._own else None, "Test")
        return super()._apply(world, rules, events)


@pytest.fixture
def session(kit):
    rng = random.Random(1)
    timeline = kit.timeline(7)
    kit.clear_monsters(timeline.world)
    timeline.world.player.health.hp = kit.rules.stats.max_hp(timeline.world.player)
    return GameSession(
        timeline, EventBus(), EffectsLayer(rng), ImpactTracker(rng), GameSettings()
    )


def quarter(session):
    return -(-session.rules.stats.max_hp(session.world.player) // 4)


def test_a_heavy_hit_suggests_a_rewind_until_the_next_turn(session):
    session.act(PainfulWait(quarter(session) - 1))
    assert not session.nudges_rewind
    session.act(PainfulWait(quarter(session)))
    assert session.nudges_rewind
    session.act(WaitCommand())
    assert not session.nudges_rewind


def test_rewinding_answers_the_reminder(session):
    session.act(PainfulWait(quarter(session)))
    assert session.rewind() and not session.nudges_rewind


def test_no_reminder_without_sands_or_when_switched_off(session):
    session.act(PainfulWait(quarter(session)))
    session.settings.rewind_nudge = False
    assert not session.nudges_rewind
    session.settings.rewind_nudge = True
    session.timeline.sand = 0
    assert not session.nudges_rewind


def test_health_given_away_is_no_reason_to_rewind(session):
    session.act(PainfulWait(quarter(session), own=True))
    assert not session.nudges_rewind
