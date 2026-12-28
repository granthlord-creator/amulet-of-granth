"""
Classes or Structs:
    None (tests that every class Echo must pass).

Purpose:
    These tests hold the promises that all class Echoes make to the rest of the game.
    A peek must show the true future, a save must keep a working Echo, and a rewind must undo it.
    No upgrade may break any of that, so all of them are switched on in turn.

Description:
    A small fight is played with a fixed seed until the Echo is active, for each class.
    Worlds are compared by their fingerprint, which covers the Echo and the floor.
    The upgrades of a class are tried one column at a time, as a player would pick them.
"""

from __future__ import annotations

import pytest

from aog.persistence.world_codec import WorldCodec
from aog.timeline.checkpoint import Checkpoint
from aog.timeline.world_fingerprint import WorldFingerprint
from systems.echo.echo_field import field, foe

CLASSES = (
    "warrior",
    "rogue",
    "berserker",
    "paladin",
    "ranger",
    "monk",
    "alchemist",
    "blood_warlock",
    "elementalist",
)


def talents(kit, class_key, column):
    steps = [step for step in kit.content.path(class_key).steps if step.echo]
    assert [step.level for step in steps] == [8, 18]
    return [step.options[column].key for step in steps]


def fight(kit, class_key, column=None):
    """A fight in which three turns were just rewound."""
    chosen = [] if column is None else talents(kit, class_key, column)
    if class_key == "elementalist":
        chosen = ["element_fire", "element_frost", *chosen]
    tl = field(kit, class_key, *chosen)
    for dx, dy in ((1, 0), (3, 2), (-4, 1)):
        foe(kit, tl, dx, dy, hp=40, still=False)
    tl.sand = 9
    for turn in (("move", 1, 0), ("wait",), ("move", 1, 0)):
        kit.step(tl, *turn)
    tl.rewind(3)
    return tl


@pytest.mark.parametrize("column", [None, 0, 1])
@pytest.mark.parametrize("class_key", CLASSES)
def test_every_echo_replays_exactly_after_a_save(kit, class_key, column):
    tl = fight(kit, class_key, column)
    kit.step(tl, "wait")
    assert tl.world.echo is not None and tl.world.echo.kind == class_key
    twin = tl.world.clone()
    saved = WorldCodec.decode(WorldCodec.encode(Checkpoint(0, tl.world.clone())), kit.content).world
    for world in (twin, saved):
        assert WorldFingerprint.of(world) == WorldFingerprint.of(tl.world)
    for _ in range(9):
        for world in (tl.world, twin, saved):
            kit.perform(world, "wait")
        truth = WorldFingerprint.of(tl.world)
        assert WorldFingerprint.of(twin) == truth == WorldFingerprint.of(saved)


@pytest.mark.parametrize("class_key", CLASSES)
def test_a_rewind_takes_the_echo_back_too(kit, class_key):
    tl = fight(kit, class_key)
    before = WorldFingerprint.of(tl.world)
    for _ in range(3):
        kit.step(tl, "wait")
    tl.sand = 9
    tl.rewind(3)
    assert WorldFingerprint.of(tl.world) == before


@pytest.mark.parametrize("class_key", CLASSES)
def test_an_order_or_a_refused_action_does_not_release_the_echo(kit, class_key):
    tl = fight(kit, class_key)
    before = WorldFingerprint.of(tl.world)
    assert kit.step(tl, "ability", "nonsense") is None
    assert WorldFingerprint.of(tl.world) == before
    assert tl.world.echo is None and tl.echo_turns == 3


@pytest.mark.parametrize("class_key", CLASSES)
def test_a_new_rewind_replaces_the_old_echo_cleanly(kit, class_key):
    tl = fight(kit, class_key, 1)
    kit.step(tl, "wait")
    kit.step(tl, "wait")
    tl.sand = 9
    tl.rewind(1)
    kit.step(tl, "wait")
    for _ in range(12):
        kit.step(tl, "wait")
    assert not tl.world.echo.active
    assert not any(zone.effect_key == "light_bridge" for zone in tl.world.zones)
    assert not any("doomed" in m.status.buffs for m in tl.world.monsters())
