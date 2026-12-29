"""
Classes or Structs:
    None

Purpose:
    This module tests the animated clock and hourglasses of the interface.
    They must always end up showing the real turn and the real number of Sands.
    An animation that stops early would tell the player something false.

Description:
    Widgets are advanced with a fake clock in small steps, like frames of the game.
    The clock must run backwards after a rewind instead of jumping.
    Spent glasses must run empty and refilled ones must be full again.
"""

from __future__ import annotations

from aog.rendering.font_book import FontBook
from aog.ui.sand_gauge import SandGauge
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import SAND
from aog.ui.turn_clock import TurnClock


def test_clock_hand_moves_back_after_a_rewind():
    watch = TurnClock(UiTheme.build(FontBook()))
    watch.advance(8, 0.0)
    seen = [watch.advance(5, frame / 60) for frame in range(1, 90)]
    assert seen == sorted(seen, reverse=True) and seen[0] > 5
    assert abs(seen[-1] - 5) < 0.01


def test_sand_gauge_settles_on_the_real_count():
    gauge = SandGauge(UiTheme.build(FontBook()), SAND, 112)
    gauge.advance(3, 3, 0.0)
    assert gauge.fills == [1.0, 1.0, 1.0]
    for frame in range(1, 60):
        gauge.advance(1, 3, frame / 60)
    assert gauge.fills == [1.0, 0.0, 0.0]
    gauge.advance(4, 4, 1.1)
    assert gauge.fills == [1.0] * 4
