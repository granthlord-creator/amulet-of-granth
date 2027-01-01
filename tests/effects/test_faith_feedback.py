"""
Classes or Structs:
    None

Purpose:
    These tests check that every god has pictures for its powers and its moods.
    A power without an effect looks like a button that does nothing.
    The drawings are read from the same book as in the game.

Description:
    The book is loaded once, and every sheet has to open and fit its record.
    The moods are sent through a real EventBus.
    Nothing is drawn on a screen.
"""

from __future__ import annotations

import pygame
import pytest

from aog.components.faith_component import FaithComponent
from aog.effects.divine_art import (
    DIVINE_AURAS,
    DIVINE_POWERS,
    GODS,
    GRACE,
    LENT_ART,
    SELF_GIVEN,
)
from aog.effects.vfx.constants import AURA
from aog.events.favour_changed_event import FavourChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.rendering.vfx.frame_book import EFFECTS_DIR
from tests.effects.feedback_rig import FeedbackRig


@pytest.fixture
def rig(kit):
    rig = FeedbackRig(kit)
    rig.session.world.hero.faith = FaithComponent("hush", 40)
    return rig


def shown(rig) -> set[str]:
    return {playing.track.key for playing in rig.session.stage.tracks}


def test_every_power_and_mood_of_a_god_is_drawn(rig):
    book = rig.session.stage.book
    lent = {power.ability for god in rig.kit.content.gods.values() for power in god.powers}
    assert lent == DIVINE_POWERS and set(rig.kit.content.gods) == set(GODS)
    moods = {f"{mood}{god}" for god in GODS for mood in (GRACE, "scolded_", "wrath_")}
    for key in lent | moods | {"redcap"}:
        sheet = book.get(key)
        assert sheet is not None and sheet.tracks, key
        for track in sheet.tracks:
            picture = pygame.image.load(EFFECTS_DIR / track.key / f"{track.name}.png")
            columns = picture.get_width() // track.size[0]
            assert columns * (picture.get_height() // track.size[1]) >= track.frames
            assert track.key == key, "every god deserves its own drawing"


def test_lasting_blessings_have_an_aura(rig):
    for buff in DIVINE_AURAS:
        sheet = rig.session.stage.book.get(LENT_ART.get(buff, buff))
        assert sheet is not None and sheet.of(AURA)


def test_anger_and_love_are_shown(rig):
    rig.bus.publish(StatusAppliedEvent(0, "wrath_hush", 0))
    assert shown(rig) == {"wrath_hush"}
    rig.bus.publish(FavourChangedEvent("ulla", 10))
    assert "grace_ulla" not in shown(rig)
    for _ in range(60):
        rig.session.stage.update(1 / 30)
    assert "grace_ulla" in shown(rig)


def test_a_small_like_has_no_pillar_of_light(rig):
    rig.bus.publish(FavourChangedEvent("hush", 1))
    assert not shown(rig)


def test_last_gifts_and_relics_are_celebrated(rig):
    for gift in sorted(SELF_GIVEN):
        rig.bus.publish(StatusAppliedEvent(0, gift, 0))
        assert gift in shown(rig)
    rig.bus.publish(StatusAppliedEvent(0, "relic", 0))
    assert "grace_hush" in shown(rig)
