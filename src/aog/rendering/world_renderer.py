"""
Classes or Structs:
    WorldRenderer: Draws one floor of the dungeon with everything standing on it.

Purpose:
    This module is the entry point for drawing the game world each frame.
    It layers the map, stains, items, ground zones and entities and then lights them.
    Health bars, warnings, flames and missiles come after the light, so they are always clear.

Description:
    WorldRenderer composes smaller renderers, a Composite of drawing steps.
    The static map surface is rebuilt by MapSurfaceBuilder only when the floor object changes.
    Without lighting the classic FogOfWarRenderer hides what is unseen instead of the light map.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.effects.vfx.constants import GROUND, OVER
from aog.effects.vfx.effect_book import EffectBook
from aog.rendering.afterimage_renderer import AfterimageRenderer
from aog.rendering.ailments import AilmentRenderer
from aog.rendering.altar_renderer import AltarRenderer, SignPainter
from aog.rendering.awareness_marker_renderer import AwarenessMarkerRenderer
from aog.rendering.brazier_renderer import BrazierRenderer
from aog.rendering.champion_glow_renderer import ChampionGlowRenderer
from aog.rendering.coffin_renderer import CoffinRenderer
from aog.rendering.court_renderer import CourtRenderer
from aog.rendering.danger_mark_renderer import DangerMarkRenderer
from aog.rendering.effects_renderer import EffectsRenderer
from aog.rendering.element_mark_renderer import ElementMarkRenderer
from aog.rendering.entity_renderer import EntityRenderer
from aog.rendering.floor_item_renderer import FloorItemRenderer
from aog.rendering.fog_cloud_renderer import FogCloudRenderer
from aog.rendering.fog_of_war_renderer import FogOfWarRenderer
from aog.rendering.lighting import (
    FixtureRenderer,
    LightCollector,
    LightMapRenderer,
    SightVeil,
)
from aog.rendering.lighting.candle_snuffer import CandleSnuffer
from aog.rendering.lighting.light_sprite_book import LightSpriteBook
from aog.rendering.map_surface_builder import MapSurfaceBuilder
from aog.rendering.projectile_renderer import ProjectileRenderer
from aog.rendering.redcap_renderer import RedcapRenderer
from aog.rendering.remains_renderer import RemainsRenderer
from aog.rendering.scene import Scene
from aog.rendering.shield_renderer import ShieldRenderer
from aog.rendering.shop_renderer import ShopRenderer
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.temple_renderer import TempleRenderer
from aog.rendering.threat_renderer import ThreatRenderer
from aog.rendering.vfx import (
    AuraRenderer,
    FallenRenderer,
    FrameBook,
    StageRenderer,
    WallClipper,
    ZoneArtRenderer,
)
from aog.rendering.web_renderer import WebRenderer
from aog.rendering.zone_renderer import ZoneRenderer
from aog.systems.stats_system import StatsSystem


class WorldRenderer:
    def __init__(
        self,
        maps: MapSurfaceBuilder,
        items: FloorItemRenderer,
        entities: EntityRenderer,
        effects: EffectsRenderer,
        stats: StatsSystem,
        atlas: SpriteAtlas,
        signs: SignPainter | None = None,
    ) -> None:
        self._maps = maps
        self._items = items
        self._entities = entities
        self._champions = ChampionGlowRenderer(entities)
        self._afterimages = AfterimageRenderer(entities)
        self._marks = DangerMarkRenderer()
        self._clouds = FogCloudRenderer()
        self._fog = FogOfWarRenderer()
        self._cover = FogOfWarRenderer(remembered_alpha=0)
        self._zones, self._webs = ZoneRenderer(), WebRenderer()
        frames, walls = FrameBook(), WallClipper(atlas.tiles)
        self._stage = StageRenderer(frames, walls, atlas)
        self._zone_art = ZoneArtRenderer(frames, walls)
        self._auras = AuraRenderer(frames, walls)
        self._fallen = FallenRenderer(atlas)
        self._projectiles = ProjectileRenderer(frames, EffectBook.shared())
        self._threats = ThreatRenderer(stats)
        self._awareness = AwarenessMarkerRenderer()
        self._ailments = AilmentRenderer()
        self._elements = ElementMarkRenderer()
        self._sprites = LightSpriteBook()
        self._atlas = atlas
        self._light = LightMapRenderer(self._sprites)
        self._fixtures = FixtureRenderer(self._sprites)
        self._veil = SightVeil()
        self._court = CourtRenderer()
        self._altars = AltarRenderer(signs)
        self._temple = TempleRenderer(signs)
        self._shops = ShopRenderer(signs)
        self._snuffer = CandleSnuffer()
        self.effects = effects
        self._clock = 0.0
        self._map_id: int | None = None
        self._map_surface: pygame.Surface | None = None

    def map_surface(self, world: World) -> pygame.Surface:
        if id(world.game_map.ground) != self._map_id or self._map_surface is None:
            self._map_surface = self._maps.build(world.game_map)
            self._map_id = id(world.game_map.ground)
            self._fog.invalidate()
            self._cover.invalidate()
            self._sprites.clear()
        return self._map_surface

    def draw_world(
        self, screen: pygame.Surface, scene: Scene, offset: tuple[int, int], clock: float
    ) -> None:
        world, visuals = scene.world, scene.visuals
        picture = self.map_surface(world)
        fixtures = self._snuffer.burning(scene.fixtures, world.won, clock)
        self._snuffer.darken(picture, scene.fixtures, fixtures)
        screen.blit(picture, offset)
        if scene.lighting.lit:
            self._fixtures.sconces(
                screen, scene.fixtures, scene.explored, scene.mood.torch, offset
            )
        RemainsRenderer.draw(screen, world, self._atlas, offset)
        stage = scene.stage
        self._items.draw(screen, world, scene.explored, offset, clock, stage.airborne)
        drawn = {z.zid for z in world.zones if self._zone_art.has_art(stage, z)}
        drawn |= self._webs.draw(screen, world, offset)
        self._zones.draw(screen, world, offset, clock, scene.lighting.lit, drawn)
        self._zone_art.draw(screen, world, stage, visuals, offset, clock, GROUND)
        self._stage.draw_ground(screen, stage, world, offset)
        BrazierRenderer.draw(
            screen, world, scene.explored, offset, clock, scene.lighting.flickers
        )
        CoffinRenderer.draw(screen, world, scene.explored, self._atlas.props, offset)
        self._altars.draw(screen, world, scene.explored, self._atlas.props, offset)
        self._temple.draw(screen, world, scene.explored, offset, clock)
        self._shops.draw(screen, world, scene.explored, self._atlas.props, offset)
        RedcapRenderer.draw(screen, world, scene.explored, self._atlas.props, offset, clock)
        self._court.draw_coffins(screen, world, scene.explored, self._atlas.props, offset)
        self._threats.draw(screen, world, offset, clock)
        self._auras.draw(screen, world, stage, visuals, offset, clock, GROUND)
        self._fallen.draw(screen, stage, offset)
        self._afterimages.draw(screen, world, stage.afterimages, offset)
        self._entities.draw(screen, world, visuals, offset, clock)
        self._clouds.draw(screen, world, offset, clock)
        dt, self._clock = max(0.0, clock - self._clock), clock
        if scene.lighting.lit:
            self._veil.update(self._map_id or 0, world.visible, scene.explored, dt)
            self._draw_light(screen, scene, offset, clock)
        self._zone_art.draw(screen, world, stage, visuals, offset, clock, OVER)
        self._auras.draw(screen, world, stage, visuals, offset, clock, OVER)
        self._marks.draw(screen, world, offset, clock)
        self._court.draw_barrier(screen, world, visuals, offset, clock)
        self._champions.draw(screen, world, visuals, offset, clock)
        self._ailments.draw(screen, world, visuals, offset, clock)
        self._entities.draw_bars(screen, world, visuals, offset, clock)
        ShieldRenderer.draw(screen, world, visuals, offset)
        self._awareness.draw(screen, world, visuals, offset)
        self._elements.draw(screen, world, visuals, offset, clock)
        on_strings = visuals.on_strings(world)
        self._projectiles.draw(screen, world, scene.shots, offset, clock, on_strings)

    def _draw_light(
        self, screen: pygame.Surface, scene: Scene, offset: tuple[int, int], clock: float
    ) -> None:
        moving, mood = scene.lighting.flickers, scene.mood
        fixtures = self._snuffer.burning(scene.fixtures, scene.world.won, clock)
        lights = list(
            LightCollector.moving(
                scene.world, scene.visuals, scene.shots, scene.effects, mood, clock, moving
            )
        )
        self._light.apply(
            screen,
            mood.ambient,
            scene.world.game_map.transparent,
            LightCollector.fixed(fixtures, mood, offset, clock, moving),
            lights,
            self._veil,
            offset,
        )
        self._fixtures.flames(
            screen, scene.world, fixtures, mood.torch, offset, clock, moving
        )
        self._fixtures.halos(screen, lights, offset)

    def draw_fog(
        self, screen: pygame.Surface, scene: Scene, offset: tuple[int, int], overlays: bool
    ) -> None:
        """The light map already hides the unseen; only overlays drawn since need covering."""
        if scene.lighting.lit and not overlays:
            return
        fog = self._cover if scene.lighting.lit else self._fog
        key = (scene.revision, id(scene.world))
        screen.blit(fog.surface(key, scene.world.visible, scene.explored), offset)

    def draw_effects(
        self, screen: pygame.Surface, scene: Scene, offset: tuple[int, int]
    ) -> None:
        self._stage.draw_over(screen, scene.stage, scene.world, offset)
        self.effects.draw_overlay(
            screen, scene.effects, scene.world, offset, scene.lighting.lit
        )
