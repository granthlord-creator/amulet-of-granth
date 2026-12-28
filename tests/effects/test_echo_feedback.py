"""
Classes or Structs:
    None (tests for the looks of the class Echoes).

Purpose:
    These tests make sure that every class has golden sand mixed with its own colors.
    A new class without a palette would silently look like all the others.
    The effects must also end by themselves and never slow the game down.

Description:
    FeedbackRig plays real turns with all effects connected.
    The particles are counted by their style, which tells sand and class matter apart.
    The copies of the Monk are followed until they have faded.
"""

from __future__ import annotations

import pytest
from effects.feedback_rig import FeedbackRig

from aog.effects.echo_palette import GRAIN, PALETTES, SAND_GOLD
from aog.events.echo_burst_event import EchoBurstEvent
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.shadow_struck_event import ShadowStruckEvent

CLASSES = sorted(PALETTES)


def styles(rig):
    return [p.style for p in rig.session.effects.particles.active]


def test_every_class_has_a_palette_of_its_own(kit):
    playable = {key for key in kit.content.classes if kit.content.path(key).steps}
    assert playable <= set(PALETTES)
    assert len({look.color for look in PALETTES.values()} | {SAND_GOLD}) == len(PALETTES) + 1


@pytest.mark.parametrize("class_key", CLASSES)
def test_an_echo_appears_in_gold_and_in_the_matter_of_its_class(kit, class_key):
    rig = FeedbackRig(kit, class_key)
    rig.foe(3, 0)
    rig.act("move", 1, 0)
    assert rig.session.rewind()
    rig.session.effects.clear()
    rig.act("wait")
    rig.act("wait")
    seen = styles(rig)
    assert GRAIN in seen and PALETTES[class_key].matter in seen
    rig.run(4.0)
    assert not styles(rig)


@pytest.mark.parametrize("class_key", CLASSES)
def test_every_great_moment_is_specked_with_gold(kit, class_key):
    rig = FeedbackRig(kit, class_key)
    x, y = rig.world.player.position.point
    if class_key in ("alchemist", "blood_warlock"):
        rig.bus.publish(EchoBurstEvent(x + 2, y, 2, (200, 40, 40), class_key))
    else:
        rig.bus.publish(EchoDeedEvent(class_key, (x + 2, y), (x, y)))
    assert styles(rig).count(GRAIN) >= 12


def test_the_copies_of_a_monk_fade_one_after_another(kit):
    rig = FeedbackRig(kit, "monk")
    foe = rig.foe(3, 0)
    x, y = foe.position.point
    for dx in (-1, 0, 1):
        rig.bus.publish(ShadowStruckEvent(x + dx, y - 1, foe.eid))
    ages = [image.age for image in rig.stage.afterimages]
    assert ages == sorted(ages, reverse=True) and len(set(ages)) == 3
    rig.run(2.0)
    assert not rig.stage.afterimages
