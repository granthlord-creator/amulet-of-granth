"""
Classes or Structs:
    None

Purpose:
    These tests protect the promises that the lighting makes to the player.
    Light must never reveal a secret, hide an enemy in sight or change from one visit to the next.
    Torches must hang where a torch can hang.

Description:
    Real floors from the shared GameKit are furnished and lit on plain surfaces.
    Brightness is read back from single pixels of an evenly coloured picture.
    Hidden, lurking and unseen things are checked to give off no light at all.
"""

from __future__ import annotations

import random

import numpy as np
import pygame
import pytest

from aog.ecs.projectile import Projectile
from aog.effects.effects_layer import EffectsLayer
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH, TILE
from aog.rendering.lighting import (
    FixtureKind,
    FixturePlacer,
    LightCollector,
    LightMapRenderer,
    LightMood,
    LightSource,
    SightVeil,
)
from aog.rendering.lighting.constants import NEUTRAL, TORCH_SPACING
from aog.rendering.lighting.light_sprite_book import LightSpriteBook
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker
from aog.world.tile_type import TileType

PAINT = (100, 100, 100)


def lit_picture(visible, explored, ambient=(NEUTRAL,) * 3, lights=(), transparent=None):
    """An evenly painted screen after the lighting pass, with the map at the top left."""
    screen, veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)), SightVeil()
    screen.fill(PAINT)
    veil.update(1, visible, explored, 0.0)
    transparent = np.ones(visible.shape, dtype=bool) if transparent is None else transparent
    LightMapRenderer(LightSpriteBook()).apply(
        screen, ambient, transparent, (), lights, veil, (0, 0)
    )
    return screen


def level(screen, x, y):
    return screen.get_at((x * TILE + TILE // 2, y * TILE + TILE // 2))[0]


def moving_lights(world, content, effects=None):
    visuals = VisualTracker()
    visuals.sync(world, snap=True)
    effects = effects or EffectsLayer(random.Random(1))
    mood = LightMood.for_floor(content, world.floor)
    args = (world, visuals, ProjectileTracker(), effects, mood, 0.0, True)
    return list(LightCollector.moving(*args))


@pytest.mark.parametrize("seed", range(6))
def test_torches_hang_on_walls_with_dark_between_them(kit, seed):
    game_map = kit.world(seed).game_map
    fixtures = FixturePlacer.place(game_map, 1.0)
    assert fixtures == FixturePlacer.place(game_map, 1.0)
    torches = [(f.x, f.y) for f in fixtures if f.kind is FixtureKind.TORCH]
    assert torches
    for i, (x, y) in enumerate(torches):
        assert game_map.tiles[x, y] == TileType.WALL and game_map.walkable[x, y + 1]
        for a, b in torches[:i]:
            assert max(abs(x - a), abs(y - b)) >= TORCH_SPACING
    assert len(FixturePlacer.place(game_map, 0.0)) == len(fixtures) - len(torches)


def test_floors_grow_darker_and_lose_torches(kit):
    first = LightMood.for_floor(kit.content, 1)
    last = LightMood.for_floor(kit.content, kit.content.last_floor)
    assert (first.depth, last.depth) == (0.0, 1.0)
    assert sum(last.ambient) < sum(first.ambient) and last.torches < first.torches


def test_even_the_darkest_corner_stays_readable(kit):
    for biome in kit.content.biomes:
        for ambient in (biome.light.ambient, biome.light.ambient_deep):
            assert sum(ambient) / 3 >= NEUTRAL * 0.4, biome.key


def test_neutral_light_keeps_the_picture_and_the_unseen_stays_black():
    visible, explored = np.zeros((20, 20), dtype=bool), np.zeros((20, 20), dtype=bool)
    visible[2:8, 2:8] = explored[2:14, 2:8] = True
    screen = lit_picture(visible, explored)
    assert abs(level(screen, 4, 4) - PAINT[0]) <= 2
    assert 20 < level(screen, 11, 4) < 50
    pixels = pygame.surfarray.array3d(screen)
    unseen = pixels[14 * TILE : 20 * TILE, : 20 * TILE]
    assert unseen.max() == 0
    assert pixels[: 20 * TILE, 8 * TILE : 20 * TILE].max() == 0


def test_newly_seen_tiles_fade_in_but_a_new_floor_does_not():
    dark, seen = np.zeros((9, 9), dtype=bool), np.ones((9, 9), dtype=bool)
    veil = SightVeil()
    veil.update(1, dark, dark, 0.0)
    veil.update(1, seen, seen, 1 / 60)
    early = veil.levels(0, 0, (72, 72))[36, 36]
    for _ in range(60):
        veil.update(1, seen, seen, 1 / 60)
    assert early < 0.2 and veil.levels(0, 0, (72, 72))[36, 36] > 0.95
    veil.update(2, dark, dark, 1 / 60)
    assert veil.levels(0, 0, (72, 72))[36, 36] == 0


def test_piled_up_fire_light_stays_warm():
    """Red used to clip first, which turned a bright fire green."""
    everything = np.ones((20, 20), dtype=bool)
    fire = [LightSource(160, 160, 5, (140, 66, 22)) for _ in range(4)]
    red, green, blue = lit_picture(everything, everything, lights=fire).get_at((160, 160))[:3]
    assert red > green * 1.3 > blue


def test_walls_throw_shadows():
    open_floor = np.ones((21, 21), dtype=bool)
    walled = open_floor.copy()
    walled[12, :] = False
    book = LightSpriteBook()
    free = book.shadowed(open_floor, (10, 10), 5, (100, 100, 100), 1.0)
    book.clear()
    blocked = book.shadowed(walled, (10, 10), 5, (100, 100, 100), 1.0)
    behind = ((5 + 4) * 8 + 4, 5 * 8 + 4)
    assert free.get_at(behind)[0] > 0 and blocked.get_at(behind)[0] == 0


def test_hidden_things_give_no_light_away(kit):
    world = kit.open_field(kit.world(2))
    world.floor_items.clear()
    x, y = world.player.position.point
    alone = len(moving_lights(world, kit.content))
    snake = kit.place(world, "deathadder", (x + 2, y))
    snake.awareness.lurking = True
    snake.status.dots["burn"] = [3, 3]
    far = kit.place(world, "cultist", (x + 15, y))
    far.status.dots["burn"] = [3, 3]
    world.floor_items[(x + 15, y + 1)] = "potion_healing"
    path = ((x + 15, y),)
    world.projectiles.append(Projectile(1, far.eid, "spell", (x + 16, y), path, 4, index=0))
    effects = EffectsLayer(random.Random(1))
    effects.flash((x + 15) * TILE, y * TILE, (90, 90, 90))
    assert len(moving_lights(world, kit.content, effects)) == alone
    snake.awareness.lurking = False
    assert len(moving_lights(world, kit.content, effects)) == alone + 1


def test_only_magical_missiles_shine(kit):
    world = kit.open_field(kit.world(2))
    world.floor_items.clear()
    x, y = world.player.position.point
    dark = len(moving_lights(world, kit.content))
    for pid, spell, extra in ((1, "", 0), (2, "goblin_arrow", 0), (3, "fire_arrow", 1)):
        data = {"spell": spell} if spell else {}
        shot = Projectile(pid, 1, "x", (x, y), ((x + 1, y),), 4, style="arrow", index=0, data=data)
        world.projectiles = [shot]
        assert len(moving_lights(world, kit.content)) == dark + extra, spell


def test_biome_light_comes_from_the_data_file(kit):
    assert [b.light.drift for b in kit.content.biomes] == ["ash", "spore", "snow"]
    assert all(isinstance(b.light.torch, tuple) for b in kit.content.biomes)
