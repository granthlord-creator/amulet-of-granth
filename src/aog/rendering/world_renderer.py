"""
Classes or Structs:
    WorldRenderer: Draws one floor of the dungeon with everything standing on it.

Purpose:
    This module is the entry point for drawing the game world each frame.
    It layers the map, stains, items, ground zones, entities, projectiles and fog clouds.
    The fog of war and the effect overlay are drawn by separate calls so overlays can go between.

Description:
    WorldRenderer composes smaller renderers, a Composite of drawing steps.
    The static map surface is rebuilt by MapSurfaceBuilder only when the floor object changes.
    It runs on the main thread and only reads the world.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.ecs.world import World
from aog.effects.effects_layer import EffectsLayer
from aog.rendering.awareness_marker_renderer import AwarenessMarkerRenderer
from aog.rendering.effects_renderer import EffectsRenderer
from aog.rendering.entity_renderer import EntityRenderer
from aog.rendering.floor_item_renderer import FloorItemRenderer
from aog.rendering.fog_cloud_renderer import FogCloudRenderer
from aog.rendering.fog_of_war_renderer import FogOfWarRenderer
from aog.rendering.map_surface_builder import MapSurfaceBuilder
from aog.rendering.projectile_renderer import ProjectileRenderer
from aog.rendering.threat_renderer import ThreatRenderer
from aog.rendering.visual_tracker import VisualTracker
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
    ) -> None:
        self._maps = maps
        self._items = items
        self._entities = entities
        self._clouds = FogCloudRenderer()
        self._fog = FogOfWarRenderer()
        self._zones = ZoneRenderer()
        self._projectiles = ProjectileRenderer()
        self._threats = ThreatRenderer(stats)
        self._awareness = AwarenessMarkerRenderer()
        self.effects = effects
        self._map_id: int | None = None
        self._map_surface: pygame.Surface | None = None

    def map_surface(self, world: World) -> pygame.Surface:
        if id(world.game_map) != self._map_id or self._map_surface is None:
            self._map_surface = self._maps.build(world.game_map)
            self._map_id = id(world.game_map)
            self._fog.invalidate()
        return self._map_surface

    def draw_world(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        visuals: VisualTracker,
        effects: EffectsLayer,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        screen.blit(self.map_surface(world), offset)
        self.effects.draw_decals(screen, effects, offset)
        self._items.draw(screen, world, explored, offset, clock)
        self._zones.draw(screen, world, offset, clock)
        self._threats.draw(screen, world, offset, clock)
        self._entities.draw(screen, world, visuals, offset, clock)
        self._awareness.draw(screen, world, visuals, offset)
        self._projectiles.draw(screen, world, offset, clock)
        self._clouds.draw(screen, world, offset, clock)

    def draw_fog(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        revision: int,
        offset: tuple[int, int],
    ) -> None:
        key = (revision, id(world))
        screen.blit(self._fog.surface(key, world.visible, explored), offset)

    def draw_effects(
        self, screen: pygame.Surface, effects: EffectsLayer, offset: tuple[int, int]
    ) -> None:
        self.effects.draw_overlay(screen, effects, offset)
