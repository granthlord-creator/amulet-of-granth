"""
Classes or Structs:
    None

Purpose:
    This module tests which power answers to which number key.
    Learning a spell must never move an ability to another key.
    The button on the screen and the key on the keyboard must always agree.

Description:
    HotbarPowers is asked directly for the rows and for single keys.
    The layout is compared with it for every button.
    A real playing screen then receives key presses with and without Shift.
"""

from __future__ import annotations

import random

import pygame
import pytest

from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.impact_tracker import ImpactTracker
from aog.input.key_mapper import KeyMapper
from aog.settings.game_settings import GameSettings
from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.modes.field_mode import FieldMode
from aog.states.playing.modes.targeting_mode import TargetingMode
from aog.states.playing.player_controller import PlayerController
from aog.ui.hotbar_layout import HotbarLayout
from aog.ui.hotbar_powers import HotbarPowers


@pytest.fixture
def controller(kit):
    pygame.init()
    rng = random.Random(1)
    session = GameSession(
        kit.timeline(3, "paladin"), EventBus(), EffectsLayer(rng), ImpactTracker(rng),
        GameSettings(),
    )
    kit.open_field(session.world)
    pilot = AutoPilot(session, AutoExploreStrategy())
    return PlayerController(session, pilot, AutoAttackStrategy())


def down(key: int, mod: int = 0) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod)


def test_spells_never_move_the_abilities():
    before = HotbarPowers(("a", "b"))
    after = HotbarPowers(("a", "b"), ("x", "y", "z"))
    for powers in (before, after):
        assert powers.at(0, False) == "a" and powers.at(1, False) == "b"
        assert powers.at(2, False) is None and powers.at(-1, False) is None
    assert before.at(0, True) is None and after.at(2, True) == "z"


def test_the_setting_swaps_the_rows_only_with_spells():
    powers = HotbarPowers(("a", "b"), ("x",), spells_first=True)
    assert powers.at(0, False) == "x" and powers.at(1, True) == "b"
    assert HotbarPowers(("a", "b"), (), spells_first=True).at(1, False) == "b"


@pytest.mark.parametrize("spells_first", [False, True])
def test_every_button_shows_the_key_that_uses_it(spells_first):
    powers = HotbarPowers(tuple("abc"), tuple("vwxyz"), spells_first)
    for slot in HotbarLayout.slots(powers):
        if not slot.tool:
            number = int(slot.key.removeprefix("slot_")) - 1
            assert powers.at(number, slot.shifted) == slot.slot_id
    lowest = max(slot.rect.y for slot in HotbarLayout.slots(powers))
    front = {slot.slot_id for slot in HotbarLayout.slots(powers) if slot.rect.y == lowest}
    assert front == set(powers.front)


def test_shift_and_a_number_cast_the_spell(controller):
    controller.world.player.spellbook.learn("firebolt")
    settings = controller.session.settings
    field = FieldMode(controller, KeyMapper(settings.keys), lambda pos: None, lambda: None)
    aim = controller.aim
    mode = TargetingMode(aim, None, lambda pos: False, controller.use_number, settings.keys)

    field.handle_event(down(pygame.K_3))
    assert controller.targeting is None and controller.world.turn == 0
    field.handle_event(down(pygame.K_1, pygame.KMOD_LSHIFT))
    assert controller.targeting.key == "firebolt"
    mode.handle_event(down(pygame.K_1))
    assert controller.targeting is None and controller.world.turn == 1, "Holy Ground was used"
    settings.spells_first = True
    field.handle_event(down(pygame.K_1))
    assert controller.targeting.key == "firebolt"
