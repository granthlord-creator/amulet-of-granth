"""
Classes or Structs:
    LightCollector: Gathers every light that shines on the current frame.

Purpose:
    This module answers the question of what is glowing right now.
    The hero's lamp, spells in flight, magical ground, burning creatures and flashes all count.
    Things the hero cannot see never shine, so light gives no secrets away.

Description:
    LightCollector reads the World, the visual trackers and the EffectsLayer and changes nothing.
    Fixed lights are returned apart from moving ones, because their shadows can be remembered.
    Without flicker every strength is steady and flashes are left out.
"""

from __future__ import annotations

import math
from collections.abc import Iterator

from aog.core.types import Color
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.effects.color_math import dimmed
from aog.effects.effects_layer import EffectsLayer
from aog.effects.projectile_glow import shines
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.lighting.constants import (
    BURNING_LIGHT,
    BURNING_REACH,
    CAMPFIRE_LIGHT,
    CAMPFIRE_REACH,
    CANDLE_FLICKER,
    CANDLE_LIGHT,
    CANDLE_REACH,
    CHAMPION_LIGHT,
    CHAMPION_RANGE,
    CHAMPION_REACH,
    CRYSTAL_LIGHT,
    CRYSTAL_REACH,
    ECHO_LIGHT,
    ECHO_REACH,
    EMBER_FLICKER,
    EMBER_LIGHT,
    EMBER_REACH,
    HERO_FLICKER,
    HERO_REACH,
    ITEM_LIGHT,
    ITEM_REACH,
    PROJECTILE_REACH,
    STAIRS_DOWN_LIGHT,
    STAIRS_REACH,
    STAIRS_UP_LIGHT,
    TORCH_FLICKER,
    TORCH_REACH,
)
from aog.rendering.lighting.flicker import flicker
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.rendering.lighting.light_map_renderer import FixedLight, LightMapRenderer
from aog.rendering.lighting.light_mood import LightMood
from aog.rendering.lighting.light_source import LightSource
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.crafts.constants import PLAIN_ZONES

SPELL_SHARE = 0.32
ZONE_SHARE = 0.18
CHAMPION_PULSE = 2.4
BRAZIER_REACH = 4.0
PORTAL_REACH, PORTAL_LIGHT = 4.5, (44, 46, 54)
FIXTURES: dict[FixtureKind, tuple[int, Color, float]] = {
    FixtureKind.EMBERS: (EMBER_REACH, EMBER_LIGHT, EMBER_FLICKER),
    FixtureKind.STAIRS_DOWN: (STAIRS_REACH, STAIRS_DOWN_LIGHT, 0.0),
    FixtureKind.STAIRS_UP: (STAIRS_REACH, STAIRS_UP_LIGHT, 0.0),
    FixtureKind.CRYSTAL: (CRYSTAL_REACH, CRYSTAL_LIGHT, 0.0),
    FixtureKind.CANDLES: (CANDLE_REACH, CANDLE_LIGHT, CANDLE_FLICKER),
    FixtureKind.CAMPFIRE: (CAMPFIRE_REACH, CAMPFIRE_LIGHT, TORCH_FLICKER),
}


class LightCollector:
    @staticmethod
    def fixed(
        fixtures: tuple[LightFixture, ...],
        mood: LightMood,
        offset: tuple[int, int],
        clock: float,
        moving: bool,
    ) -> list[FixedLight]:
        lights: list[FixedLight] = []
        for fixture in fixtures:
            if fixture.kind is FixtureKind.TORCH:
                reach, color, amount = TORCH_REACH, mood.torch, TORCH_FLICKER
            elif fixture.kind is FixtureKind.WINDOW:
                reach, color, amount = TORCH_REACH, mood.torch, 0.0
            else:
                reach, color, amount = FIXTURES[fixture.kind]
            if LightMapRenderer.in_view(fixture.lit_from, reach, offset):
                strength = flicker(clock, fixture.phase, amount if moving else 0.0)
                lights.append((fixture.lit_from, reach, color, strength))
        return lights

    @classmethod
    def moving(
        cls,
        world: World,
        visuals: VisualTracker,
        shots: ProjectileTracker,
        effects: EffectsLayer,
        mood: LightMood,
        clock: float,
        moving: bool,
    ) -> Iterator[LightSource]:
        yield from cls._creatures(world, visuals, mood, clock, moving)
        for projectile in world.projectiles:
            if cls._seen(world, *projectile.point) and shines(projectile, world.content):
                x, y = shots.position(projectile)
                color = dimmed(projectile.color, SPELL_SHARE)
                yield LightSource(x, y, PROJECTILE_REACH, color, glow=0.8)
        for zone in world.zones:
            tiles = [tile for tile in zone.tiles if cls._seen(world, *tile)]
            if tiles and zone.effect_key not in PLAIN_ZONES:
                x, y = Camera.tile_center(
                    sum(t[0] for t in tiles) / len(tiles), sum(t[1] for t in tiles) / len(tiles)
                )
                reach = 1.6 + math.sqrt(len(tiles))
                yield LightSource(
                    x,
                    y,
                    round(reach * 2) / 2,
                    dimmed(zone.color, ZONE_SHARE),
                    flicker(clock, zone.zid, 0.08 if moving else 0.0),
                )
        for x, y in world.braziers:
            if cls._seen(world, x, y):
                strength = flicker(clock, x + y, TORCH_FLICKER if moving else 0.0)
                spot = Camera.tile_center(x, y)
                yield LightSource(*spot, BRAZIER_REACH, mood.torch, strength, 0.8)
        for x, y in world.portals:
            if cls._seen(world, x, y) and not world.in_temple:
                strength = flicker(clock, 0.0, 0.08 if moving else 0.0)
                spot = Camera.tile_center(x, y)
                yield LightSource(*spot, PORTAL_REACH, PORTAL_LIGHT, strength, 0.3)
        for x, y in world.floor_items:
            if cls._seen(world, x, y):
                yield LightSource(*Camera.tile_center(x, y), ITEM_REACH, ITEM_LIGHT)
        if moving:
            for flash in effects.flashes:
                if cls._seen(world, int(flash.x // TILE), int(flash.y // TILE)):
                    yield LightSource(
                        flash.x, flash.y, flash.reach, flash.color, flash.strength, 0.0
                    )

    @classmethod
    def _creatures(
        cls,
        world: World,
        visuals: VisualTracker,
        mood: LightMood,
        clock: float,
        moving: bool,
    ) -> Iterator[LightSource]:
        for eid, visual in visuals.visuals.items():
            entity = world.entity(eid)
            x, y = Camera.tile_center(visual.px, visual.py)
            if entity.monster is not None and entity.monster.champion is not None:
                yield from cls._champion(world, entity, x, y, clock, moving)
            if entity.is_player and not entity.is_echo:
                strength = flicker(clock, 0.0, HERO_FLICKER if moving else 0.0)
                yield LightSource(x, y, HERO_REACH, mood.hero, strength)
            elif not cls._seen(world, *entity.position.point):
                continue
            elif entity.is_echo:
                yield LightSource(x, y, ECHO_REACH, ECHO_LIGHT)
            if "burn" in entity.status.dots:
                strength = flicker(clock, eid, 0.2 if moving else 0.0)
                yield LightSource(x, y, BURNING_REACH, BURNING_LIGHT, strength, 0.5)

    @classmethod
    def _champion(
        cls, world: World, entity: Entity, x: float, y: float, clock: float, moving: bool
    ) -> Iterator[LightSource]:
        """Blue light that also spills around corners before its Champion can be seen."""
        if entity.position.distance_to(world.hero.position) > CHAMPION_RANGE:
            return
        strength = 0.88 + 0.12 * math.sin(clock * CHAMPION_PULSE) if moving else 1.0
        glow = 0.6 if cls._seen(world, *entity.position.point) else 0.0
        yield LightSource(x, y, CHAMPION_REACH, CHAMPION_LIGHT, strength, glow)

    @staticmethod
    def _seen(world: World, x: int, y: int) -> bool:
        return world.game_map.in_bounds(x, y) and bool(world.visible[x, y])
