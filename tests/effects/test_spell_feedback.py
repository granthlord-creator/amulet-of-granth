"""
Classes or Structs:
    None

Purpose:
    These tests make sure that no instant spell is invisible.
    Every school must throw its own particles on the tiles the spell reaches.
    Casters out of sight must not give themselves away.

Description:
    SpellFeedback listens on a real EventBus with a small stand-in for the session.
    Every instant spell in the game is released once on an open field.
    Spells that leave a zone are drawn by the zone and are left out.
"""

from __future__ import annotations

import random
from types import SimpleNamespace

from aog.core.event_bus import EventBus
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.spell_feedback import SpellFeedback
from aog.events.spell_released_event import SpellReleasedEvent


def release(kit, world, spell, center, tiles):
    rng, bus = random.Random(1), EventBus()
    context = SimpleNamespace(
        source=SimpleNamespace(world=world),
        effects=EffectsLayer(rng),
        impact=ImpactTracker(rng),
        styles=ElementStyleBook(kit.content),
    )
    feedback = SpellFeedback(bus, context)
    bus.publish(SpellReleasedEvent(1, spell, center, tiles))
    assert feedback.subscriptions
    return context.effects


def test_every_instant_spell_shows_all_of_its_schools(kit):
    world = kit.open_field(kit.world(2))
    x, y = world.player.position.point
    square = tuple((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
    book = ElementStyleBook(kit.content)
    for spell in kit.content.spells.values():
        if spell.is_projectile or spell.ground:
            continue
        effects = release(kit, world, spell.key, (x, y), square)
        used = {id(p.style) for p in effects.particles.active}
        assert used == {id(style) for style in book.of(spell.color)}, spell.key
        assert effects.flashes


def test_unseen_magic_stays_unseen(kit):
    world = kit.open_field(kit.world(2))
    x, y = world.player.position.point
    effects = release(kit, world, "cyclone", (x + 15, y), ((x + 15, y),))
    assert not effects.particles.active and not effects.flashes


def test_casting_announces_the_area(kit):
    world = kit.open_field(kit.world(3, "blood_warlock"))
    world.player.spellbook.learn("tremor")
    world.player.progression.stats["int"] = 30
    world.player.mana.maximum = world.player.mana.current = 999
    for _ in range(20):
        world.cooldowns["tremor"] = 0
        world.player.mana.current = world.player.mana.maximum
        events = kit.perform(world, "cast", "tremor", *world.player.position.point) or []
        found = [e for e in events if isinstance(e, SpellReleasedEvent)]
        if found:
            assert found[0].center == world.player.position.point and len(found[0].tiles) >= 9
            return
    raise AssertionError("tremor was never released")
