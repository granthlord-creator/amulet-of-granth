"""
Classes or Structs:
    None

Purpose:
    These tests protect the look of each school of magic and the air of the dungeon.
    Fire must rise and rock must fall, and every spell must find its own particles.
    The ambient emitter may never touch the world or draw attention to unseen tiles.

Description:
    Particles are stepped by hand, so no window is needed.
    The emitter runs for several seconds on a real floor from the shared GameKit.
    Positions of everything it spawned are compared with the visible tiles.
"""

from __future__ import annotations

import random

import pytest

from aog.ecs.ground_zone import GroundZone
from aog.effects.ambient_emitter import MAX_PARTICLES, AmbientEmitter
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.particle import Particle
from aog.effects.particle_styles import CHIP, EMBER, SCHOOL_STYLES
from aog.persistence.timeline_serializer import TimelineSerializer
from aog.rendering.constants import TILE
from aog.rendering.lighting import FixturePlacer, LightMood
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker

WHITE = (255, 255, 255)


def test_embers_rise_and_rock_falls():
    heights = {}
    for style in (EMBER, CHIP):
        particle = Particle()
        particle.reset(0, 0, 0, 0, 1.0, WHITE, 3, style.gravity, style)
        for _ in range(20):
            particle.step(1 / 60)
        heights[style] = particle.y
    assert heights[EMBER] < 0 < heights[CHIP]


def test_fire_cools_from_white_to_dark_red():
    young, old = EMBER.color_at(0.0, WHITE), EMBER.color_at(1.0, WHITE)
    assert sum(young) > 600 and sum(old) < 200 and old[0] > old[2]


def test_every_spell_finds_the_particles_of_its_schools(kit):
    book = ElementStyleBook(kit.content)
    for spell in kit.content.spells.values():
        expected = tuple(SCHOOL_STYLES[school] for school in spell.schools)
        assert book.of(spell.color) == expected, spell.key
    assert book.of((1, 2, 3)) == ()


def test_flashes_fade_and_are_cleared():
    effects = EffectsLayer(random.Random(1))
    effects.flash(0, 0, WHITE, life=0.3)
    effects.update(0.1)
    assert 0 < effects.flashes[0].strength < 1
    effects.update(0.3)
    assert effects.flashes == []


@pytest.mark.parametrize("floor", [1, 10])
def test_the_air_only_moves_in_sight_and_leaves_the_world_alone(kit, floor):
    timeline = kit.timeline(5)
    world = timeline.world
    if floor > 1:
        kit.rules.floors.enter(world, floor)
        kit.rules.fov.update(world)
    x, y = world.player.position.point
    tiles = tuple((x + dx, y) for dx in range(-14, 15))
    world.zones.append(GroundZone(1, 1, "x", tiles, 9, color=(255, 120, 40)))
    before = TimelineSerializer(kit.rules).to_record(timeline)
    effects, visuals, shots = EffectsLayer(random.Random(1)), VisualTracker(), ProjectileTracker()
    visuals.sync(world, snap=True)
    emitter = AmbientEmitter(effects, ElementStyleBook(kit.content))
    mood = LightMood.for_floor(kit.content, floor)
    fixtures = FixturePlacer.place(world.game_map, mood.torches)
    for frame in range(240):
        emitter.update(1 / 60, world, visuals, shots, fixtures, mood)
        assert len(effects.particles.active) < MAX_PARTICLES + 60
        for p in effects.particles.active:
            # Puffs may start up to half a tile beside the thing that made them.
            near = [
                (int((p.x + a) // TILE), int((p.y + b) // TILE))
                for a in (-16, 0, 16)
                for b in (-16, 0, 16, 26)
            ]
            assert any(world.game_map.in_bounds(*t) and world.visible[t] for t in near)
        if frame % 40 == 39:
            effects.particles.clear()
    assert TimelineSerializer(kit.rules).to_record(timeline) == before
